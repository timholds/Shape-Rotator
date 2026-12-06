from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from spaces_storage import SpacesStorage

from pydantic import BaseModel
import uuid
from pathlib import Path
import asyncio
from typing import Optional
from enum import Enum
import time
from agent import MODEL, make_video, render, to_jsonable
from collect_data import DataCollector
import logging
import shutil

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TaskStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class AnimationRequest(BaseModel):
    prompt: str
    options: Optional[dict] = {
        "quality": "low",
        "resolution": "720p"
    }

class GenerationStatus(BaseModel):
    task_id: str
    status: TaskStatus
    code: Optional[str] = None
    video_url: Optional[str] = None
    code_url: Optional[str] = None 
    error: Optional[str] = None


class FeedbackRequest(BaseModel):
    task_id: str
    is_positive: bool
    remove: bool = False

app = FastAPI(title="Manim Animation Generator",
             description="API for generating mathematical animations using Manim",
             version="1.0.0")

# Set up static file serving for local videos
MEDIA_DIR = Path("./media")
MEDIA_DIR.mkdir(exist_ok=True)
(MEDIA_DIR / "videos").mkdir(exist_ok=True)
app.mount("/videos", StaticFiles(directory=str(MEDIA_DIR / "videos")), name="videos")
spaces_client = SpacesStorage()

async def generate_animation(task_id: str, prompt: str, options: dict):
    """Background task: run the render/fix/review loop, upload the result, log the conversation."""
    task = generation_tasks[task_id]
    task["status"] = TaskStatus.PROCESSING
    workdir = TEMP_DIR / task_id
    start = time.time()
    msgs = []
    try:
        best, msgs = await asyncio.to_thread(make_video, prompt, workdir)
        if best is None:
            raise RuntimeError("No attempt rendered successfully")
        task["code"] = best.code
        if options.get("quality") != "low":  # the loop renders at low quality; re-render the winner
            best = await asyncio.to_thread(render, best.code, workdir / "final", "h")
            if not best.ok:
                raise RuntimeError(f"High-quality render failed:\n{best.log}")
        task["code_url"] = await spaces_client.upload_code(best.code, task_id)
        task["video_url"] = await spaces_client.upload_video(best.video, task_id)
        if not task["video_url"]:
            raise RuntimeError("Failed to upload video to storage")
        task["status"] = TaskStatus.COMPLETED
    except Exception as e:
        logger.exception(f"Generation failed for task {task_id}")
        task.update(status=TaskStatus.FAILED, error=str(e))
    finally:
        data_collector.log_attempt(task_id, prompt, MODEL, to_jsonable(msgs), task, time.time() - start)
        shutil.rmtree(workdir, ignore_errors=True)
async def cleanup_old_videos():
    """Remove videos older than 24 hours from storage bucket"""
    try:
        # List objects in bucket
        old_videos = await spaces_client.list_objects(
            prefix="videos/",
            older_than=datetime.now() - timedelta(hours=24)
        )
        for video in old_videos:
            await spaces_client.delete_object(video.key)
    except Exception as e:
        logger.error(f"Cleanup failed: {e}")
# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://theshaperotator.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directory for collecting training data and feedback
TRAINING_DIR = Path("./training_data")
TRAINING_DIR.mkdir(exist_ok=True)

# Temporary directory for video generation
TEMP_DIR = Path("./temp")
TEMP_DIR.mkdir(exist_ok=True)

data_collector = DataCollector(TRAINING_DIR)

# In-memory task storage
generation_tasks: dict[str, dict] = {}

@app.post("/generate", response_model=GenerationStatus)
async def create_animation(request: AnimationRequest, background_tasks: BackgroundTasks):
    """Create a new animation generation task."""
    task_id = str(uuid.uuid4())
    
    try:
        generation_tasks[task_id] = {
            "status": TaskStatus.PENDING,
            "code": None
        }
        
        background_tasks.add_task(
            generate_animation, 
            task_id, 
            request.prompt,
            request.options
        )
        
        return GenerationStatus(
            task_id=task_id,
            status=TaskStatus.PENDING
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/status/{task_id}", response_model=GenerationStatus)
async def get_status(task_id: str):
    """Get the status of an animation generation task."""
    if task_id not in generation_tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task_data = generation_tasks[task_id]
    return GenerationStatus(
        task_id=task_id,
        status=task_data["status"],
        code=task_data.get("code"),
        video_url=task_data.get("video_url"),
        code_url=task_data.get("code_url"),  # Include the code URL in the response
        error=task_data.get("error"),
    )

@app.get("/videos/{task_id}")
async def get_video(task_id: str):
    """Retrieve a generated video file."""
    # Check if task exists
    if task_id not in generation_tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task_data = generation_tasks[task_id]
    video_url = task_data.get("video_url")
    
    if not video_url:
        raise HTTPException(status_code=404, detail="Video not found")
    
    # If it's a full URL (starts with http), it's stored in Spaces
    if video_url.startswith("http"):
        return RedirectResponse(url=video_url)
    
    # Otherwise, it's a local path
    local_path = MEDIA_DIR / video_url.lstrip("/")
    if not local_path.exists():
        raise HTTPException(status_code=404, detail="Video file not found")
    
    return FileResponse(local_path)

@app.post("/feedback")
async def submit_feedback(feedback: FeedbackRequest):
    """Submit user feedback for a generated animation."""
    print("Received feedback request:", feedback.dict())  # Debug incoming request
    try:
        await data_collector.update_feedback(
            task_id=feedback.task_id,
            is_positive=feedback.is_positive,
            remove=feedback.remove
        )
        return {"status": "success",
                "message": "Feedback removed" if feedback.remove else "Feedback recorded",
                "feedback_type": "removed" if feedback.remove else ("positive" if feedback.is_positive else "negative")
        }
    except ValueError as e:
        print(f"ValueError in feedback submission: {str(e)}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"Unexpected processing feedback submission: {str(e)}")
        # import traceback
        # print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))
    
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)