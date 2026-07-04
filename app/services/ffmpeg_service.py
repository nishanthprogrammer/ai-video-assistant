import os
import subprocess


def convert_to_mp3(video_path: str) -> str:
    folder = os.path.dirname(video_path)
    os.makedirs(folder, exist_ok=True)
    audio_path = os.path.join(folder, "audio.mp3")

    command = [
        "ffmpeg",
        "-y",
        "-i",
        video_path,
        "-vn",
        "-acodec",
        "mp3",
        audio_path,
    ]

    result = subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode("utf-8", errors="replace"))

    return audio_path
