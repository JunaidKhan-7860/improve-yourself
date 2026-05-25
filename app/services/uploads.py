import os
import uuid
from pathlib import Path

from flask import current_app
from werkzeug.utils import secure_filename


def _ext(filename: str) -> str:
    return filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''


def allowed_file(filename: str) -> bool:
    ext = _ext(filename)
    return ext in current_app.config.get('ALLOWED_MISSION_EXTENSIONS', set())


def file_category(filename: str) -> str:
    ext = _ext(filename)
    if ext in {'png', 'jpg', 'jpeg', 'gif', 'webp'}:
        return 'image'
    if ext in {'mp4', 'mov', 'webm'}:
        return 'video'
    if ext in {'zip', 'rar', '7z'}:
        return 'archive'
    if ext in {'prproj', 'aep', 'drp'}:
        return 'project'
    return 'file'


def save_mission_upload(user_id: int, mission_id: int, file_storage) -> tuple[str, str, str, int]:
    if not file_storage or not file_storage.filename:
        raise ValueError('No file provided')
    if not allowed_file(file_storage.filename):
        raise ValueError('File type not allowed')

    original = secure_filename(file_storage.filename)
    ext = _ext(original)
    subdir = os.path.join(
        current_app.config['UPLOAD_FOLDER'],
        'missions',
        str(user_id),
        str(mission_id),
    )
    os.makedirs(subdir, exist_ok=True)

    stored_name = f'{uuid.uuid4().hex}.{ext}'
    abs_path = os.path.join(subdir, stored_name)
    file_storage.save(abs_path)

    rel_path = os.path.join('missions', str(user_id), str(mission_id), stored_name).replace('\\', '/')
    size = os.path.getsize(abs_path)
    return rel_path, original, file_category(original), size


def absolute_path(relative_path: str) -> str:
    return os.path.join(current_app.config['UPLOAD_FOLDER'], relative_path.replace('/', os.sep))
