import os
import uuid

from fastapi import UploadFile


async def save_video_file(file: UploadFile, video_id: str | None = None) -> tuple[str, str]:
    video_id = video_id or str(uuid.uuid4())
    video_dir = os.path.join("data", video_id)
    os.makedirs(video_dir, exist_ok=True)

    file_path = os.path.join(video_dir, "video.mp4")
    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    return video_id, file_path
