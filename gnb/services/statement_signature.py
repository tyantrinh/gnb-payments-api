"""Store statement signatures directly under the configured upload directory."""
from pathlib import Path
from tempfile import NamedTemporaryFile

from werkzeug.utils import secure_filename


def save_signature(directory, requested, upload):
    name = secure_filename(requested)
    if not name or name != requested or len(name) > 255:
        return False

    root = Path(directory).resolve()
    target = root / name
    if target.is_symlink() or target.resolve().parent != root:
        return False
    if target.exists() and not target.is_file():
        return False

    # Replace the directory entry instead of writing through an existing link.
    staged = NamedTemporaryFile(dir=root, delete=False)
    try:
        with staged:
            upload.save(staged)
        Path(staged.name).replace(target)
    finally:
        Path(staged.name).unlink(missing_ok=True)
    return True
