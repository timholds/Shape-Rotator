from datetime import datetime
import json
from pathlib import Path


class DataCollector:
    """Appends one JSONL record per generation: the full model conversation plus the outcome."""

    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.data_dir.mkdir(exist_ok=True)

    def log_attempt(self, id: str, prompt: str, model: str, conversation: list[dict],
                    task_data: dict, elapsed: float) -> None:
        attempt = {
            "id": id,
            "timestamp": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
            "model": model,
            "user_query": prompt,
            "conversation": conversation,  # every draft, render error, and revision
            "final_code": task_data.get("code"),
            "status": task_data["status"],
            "error": task_data.get("error"),
            "elapsed_s": round(elapsed, 1),
            "user_feedback": None,
            "feedback_timestamp": None,
        }
        filename = self.data_dir / f"generation_attempts_{datetime.utcnow():%Y%m}.jsonl"
        with open(filename, "a") as f:
            f.write(json.dumps(attempt) + "\n")

    async def update_feedback(self, task_id: str, is_positive: bool, remove: bool = False) -> None:
        """Update an existing attempt with user feedback"""
        current_month_file = self.data_dir / f"generation_attempts_{datetime.utcnow():%Y%m}.jsonl"
        
        if not current_month_file.exists():
            raise ValueError(f"No generation file found for ID {task_id}")
                
        attempts = []
        found = False
        
        # Read all attempts
        with open(current_month_file, "r") as f:
            for line in f:
                attempt = json.loads(line)
                
                # If this is the attempt we want to update, add feedback
                if attempt.get('id') == task_id:
                    if remove:
                        attempt['user_feedback'] = None
                        attempt['feedback_timestamp'] = None
                    else:
                        attempt['user_feedback'] = is_positive
                        attempt['feedback_timestamp'] = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
                    found = True
                    
                attempts.append(attempt)
        
        if not found:
            raise ValueError(f"Generation {task_id} not found")
        
        # Write back all attempts
        with open(current_month_file, "w") as f:
            for attempt in attempts:
                f.write(json.dumps(attempt) + "\n")
