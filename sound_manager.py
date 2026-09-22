# sound_manager.py
# Handles local storage, copying, and resolution of user audio files (MP3/WAV)

import os
import shutil
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SOUNDS_DIR = os.path.join(BASE_DIR, "sounds")

os.makedirs(SOUNDS_DIR, exist_ok=True)


def resolve_sound_path(relative_or_abs_path):
    """Return the absolute path to a sound file, checking sounds/ if relative."""
    if not relative_or_abs_path:
        return ""
    if os.path.isabs(relative_or_abs_path):
        if os.path.isfile(relative_or_abs_path):
            return relative_or_abs_path
    # Check relative to BASE_DIR
    p1 = os.path.join(BASE_DIR, relative_or_abs_path)
    if os.path.isfile(p1):
        return p1
    # Check inside sounds/
    p2 = os.path.join(SOUNDS_DIR, os.path.basename(relative_or_abs_path))
    if os.path.isfile(p2):
        return p2
    return ""


def import_sound_file(source_path):
    """
    Copy a chosen MP3 or WAV file from anywhere on the PC into the local 'sounds/' folder.
    Returns the relative path 'sounds/<filename>' to keep project fully portable.
    """
    if not source_path or not os.path.isfile(source_path):
        return ""

    source_path = os.path.abspath(source_path)
    filename = os.path.basename(source_path)

    # Sanitize filename (letters, numbers, underscores, dashes, dots)
    name, ext = os.path.splitext(filename)
    safe_name = re.sub(r'[^a-zA-Z0-9_\-\u0D80-\u0DFF\u0B80-\u0BFF]', '_', name)
    ext = ext.lower()
    target_filename = f"{safe_name}{ext}"
    target_path = os.path.join(SOUNDS_DIR, target_filename)

    # If the source file is already inside sounds/ directory, just return the relative path
    if os.path.dirname(source_path) == os.path.abspath(SOUNDS_DIR):
        return f"sounds/{filename}"

    # If a file with the same name already exists but is different, add a counter
    counter = 1
    while os.path.exists(target_path):
        # If identical file size, assume same file
        if os.path.getsize(source_path) == os.path.getsize(target_path):
            break
        target_filename = f"{safe_name}_{counter}{ext}"
        target_path = os.path.join(SOUNDS_DIR, target_filename)
        counter += 1

    # Copy the file into the local sounds/ folder
    shutil.copy2(source_path, target_path)
    return f"sounds/{target_filename}"


def get_available_sounds():
    """List all audio files present in the local sounds/ directory."""
    if not os.path.isdir(SOUNDS_DIR):
        return []
    valid_exts = {".wav", ".mp3", ".wma", ".ogg"}
    files = []
    for f in sorted(os.listdir(SOUNDS_DIR)):
        ext = os.path.splitext(f)[1].lower()
        if ext in valid_exts:
            files.append(f)
    return files
