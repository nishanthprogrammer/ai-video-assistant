import json
import os

import whisper

from app.config import WHISPER_MODEL

_model = None


def _get_model():
    global _model
    if _model is None:
        _model = whisper.load_model(WHISPER_MODEL)
    return _model


def transcribe_audio(audio_path: str, output_dir: str | None = None) -> list[dict]:
    result = _get_model().transcribe(audio_path, task="transcribe")
    segments = [
        {"start": seg["start"], "end": seg["end"], "text": seg["text"].strip()}
        for seg in result["segments"]
        if seg["text"].strip()
    ]

    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        transcript_path = os.path.join(output_dir, "transcript.json")
        with open(transcript_path, "w", encoding="utf-8") as f:
            json.dump({"segments": segments, "text": result["text"]}, f, indent=2)

    return segments
