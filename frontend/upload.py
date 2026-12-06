from pathlib import Path

import cv2
import streamlit as st

from config import MAX_UPLOAD_MB, UPLOAD_DIR


def upload_widget():
    uploaded = st.file_uploader(
        "Upload JPG, PNG, MP4 or AVI",
        type=["jpg", "jpeg", "png", "mp4", "avi"],
        accept_multiple_files=False,
    )
    if not uploaded:
        return None
    size_mb = uploaded.size / (1024 * 1024)
    if size_mb > MAX_UPLOAD_MB:
        st.error(f"File exceeds the {MAX_UPLOAD_MB} MB upload limit.")
        return None
    target = UPLOAD_DIR / uploaded.name
    target.write_bytes(uploaded.getbuffer())
    st.success(f"Uploaded {uploaded.name} ({size_mb:.1f} MB)")
    return target
