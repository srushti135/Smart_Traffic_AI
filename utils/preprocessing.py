from pathlib import Path

import cv2

from config import ALLOWED_IMAGE_EXTENSIONS, ALLOWED_VIDEO_EXTENSIONS


def validate_media(filename: str, max_mb: int) -> tuple[bool, str]:
    path = Path(filename)
    if path.suffix.lower() not in ALLOWED_IMAGE_EXTENSIONS | ALLOWED_VIDEO_EXTENSIONS:
        return False, "Unsupported file type"
    return True, "Valid media file"


def first_video_frame(video_path: str):
    cap = cv2.VideoCapture(str(video_path))
    ok, frame = cap.read()
    cap.release()
    if not ok:
        raise ValueError("Could not read the video.")
    return frame
