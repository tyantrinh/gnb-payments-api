"""Stage reports directly under the configured publishing directory."""
import os
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile

from werkzeug.exceptions import BadRequest
from werkzeug.utils import secure_filename


@contextmanager
def open_report(directory, requested):
    name = secure_filename(requested) if isinstance(requested, str) else ""
    if not name or name != requested or len(name) > 255:
        raise BadRequest("Invalid report name")

    root = Path(directory).resolve()
    target = root / name
    if target.is_symlink() or target.resolve().parent != root:
        raise BadRequest("Invalid report path")
    if target.exists() and not target.is_file():
        raise BadRequest("Invalid report path")

    # Replace the directory entry rather than writing through an existing link.
    staged = NamedTemporaryFile(mode="w", dir=root, delete=False)
    try:
        with staged:
            yield os.path.join(directory, name), staged
        os.replace(staged.name, target)
    except BaseException:
        Path(staged.name).unlink(missing_ok=True)
        raise
