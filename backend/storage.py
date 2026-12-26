"""Where finished videos and their code go.

With STORAGE_BUCKET set, files go to any S3-compatible bucket (Cloudflare R2, AWS S3, DO Spaces)
and are served from STORAGE_PUBLIC_URL. Without it, files stay on local disk under media/ and are
served by the backend's /files mount, so the app runs with no cloud account at all.

Videos and code use separate prefixes (videos/, code/) so a bucket lifecycle rule can expire
videos (e.g. after 30 days) while keeping code. Retention belongs there, not in this process.
"""
import asyncio
import logging
import os
import shutil
from pathlib import Path

logger = logging.getLogger(__name__)


class Storage:
    def __init__(self, media_dir: Path):
        self.bucket = os.getenv("STORAGE_BUCKET")
        self.local_dir = media_dir
        if not self.bucket:
            self.local_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"STORAGE_BUCKET not set; storing videos locally in {self.local_dir}")
            return
        public_url = os.getenv("STORAGE_PUBLIC_URL")
        if not public_url:
            raise ValueError("STORAGE_PUBLIC_URL is required when STORAGE_BUCKET is set "
                             "(the base URL the bucket's objects are publicly served from)")
        self.public_url = public_url.rstrip("/")
        import boto3  # only needed in bucket mode
        self.client = boto3.client(
            "s3",
            endpoint_url=os.getenv("STORAGE_ENDPOINT"),  # unset for AWS S3
            region_name=os.getenv("STORAGE_REGION", "auto"),  # "auto" is what R2 expects
            aws_access_key_id=os.getenv("STORAGE_ACCESS_KEY_ID"),
            aws_secret_access_key=os.getenv("STORAGE_SECRET_ACCESS_KEY"),
        )
        self.client.head_bucket(Bucket=self.bucket)  # fail at startup, not on the first user's video
        logger.info(f"Storing videos in bucket {self.bucket}")

    async def _put(self, src: Path, key: str, content_type: str) -> str:
        if not self.bucket:
            dest = self.local_dir / key
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)
            return f"/files/{key}"  # relative: the frontend prefixes the API base URL
        # No ACL argument: R2 does not support object ACLs, so public access is a bucket setting.
        await asyncio.to_thread(
            self.client.upload_file, str(src), self.bucket, key,
            ExtraArgs={"ContentType": content_type, "CacheControl": "public, max-age=31536000"},
        )
        return f"{self.public_url}/{key}"

    async def upload_video(self, video: Path, task_id: str) -> str:
        return await self._put(video, f"videos/{task_id}.mp4", "video/mp4")

    async def upload_code(self, code: str, workdir: Path, task_id: str) -> str:
        src = workdir / "final_code.py"
        src.write_text(code)
        return await self._put(src, f"code/{task_id}.py", "text/plain; charset=utf-8")
