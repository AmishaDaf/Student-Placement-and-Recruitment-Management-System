import os
import uuid
from pathlib import Path

from flask import current_app

MAX_RESUME_SIZE = 5 * 1024 * 1024


def validate_resume(file_storage) -> tuple[bytes, str]:
    if not file_storage or not file_storage.filename:
        raise ValueError("A PDF resume file is required.")

    extension = Path(file_storage.filename).suffix.lower()
    if extension != ".pdf":
        raise ValueError("Only PDF resume files are accepted.")

    contents = file_storage.read(MAX_RESUME_SIZE + 1)
    if len(contents) > MAX_RESUME_SIZE:
        raise ValueError("Resume size must not exceed 5 MB.")
    if not contents.startswith(b"%PDF-"):
        raise ValueError("The selected file is not a valid PDF.")
    if b"%EOF" not in contents[-1024:]:
        raise ValueError("The selected PDF appears to be incomplete.")
    return contents, os.path.splitext(file_storage.filename)[0]


def save_resume(contents: bytes, student_id: int) -> tuple[str, str]:
    configured_directory = current_app.config.get("RESUME_UPLOAD_DIR")
    upload_directory = (
        Path(configured_directory)
        if configured_directory
        else Path(current_app.root_path) / "uploads" / "resumes"
    )
    upload_directory.mkdir(parents=True, exist_ok=True)
    unique_name = f"{student_id}_{uuid.uuid4().hex}.pdf"
    destination = upload_directory / unique_name
    destination.write_bytes(contents)
    return unique_name, str(destination.resolve())
