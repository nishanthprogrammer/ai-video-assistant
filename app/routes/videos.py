import logging

from fastapi import APIRouter, BackgroundTasks, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.models.schemas import UploadResponse, VideoStatusResponse
from app.services.pipeline_service import process_video
from app.services.storage_service import read_status, video_file_path, write_status
from app.utils.file_handler import save_video_file

router = APIRouter()
logger = logging.getLogger(__name__)


def _process_video_background(video_id: str) -> None:
    try:
        process_video(video_id)
    except Exception:
        logger.exception("Background processing failed for video %s", video_id)


@router.post("/upload", response_model=UploadResponse)
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
):
    if not file.content_type or not file.content_type.startswith("video/"):
        raise HTTPException(status_code=400, detail="File must be a video")

    video_id, _ = await save_video_file(file)
    write_status(video_id, "processing")
    background_tasks.add_task(_process_video_background, video_id)

    return UploadResponse(video_id=video_id, status="processing")


@router.get("/{video_id}/status", response_model=VideoStatusResponse)
def get_video_status(video_id: str):
    import os

    path = video_file_path(video_id)
    if not os.path.exists(path) and not os.path.exists(
        os.path.join(os.path.dirname(path), "status.json")
    ):
        raise HTTPException(status_code=404, detail="Video not found")

    status = read_status(video_id)

    return VideoStatusResponse(
        video_id=video_id,
        status=status.get("status", "processing"),
        chunk_count=status.get("chunk_count"),
        error=status.get("error"),
    )


@router.get("/{video_id}/stream")
def stream_video(video_id: str):
    path = video_file_path(video_id)
    if not path:
        raise HTTPException(status_code=404, detail="Video not found")

    import os

    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Video not found")

    return FileResponse(path, media_type="video/mp4", filename="video.mp4")
