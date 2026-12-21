"""Delete regular files from the statement archive."""
import os
import stat
from pathlib import Path

from werkzeug.exceptions import BadRequest, NotFound
from werkzeug.utils import secure_filename


def delete_statement(directory, requested):
    parts = []
    for component in requested.split("/"):
        name = secure_filename(component)
        if not name or name != component or len(name) > 255:
            raise BadRequest("Invalid archive path")
        parts.append(name)

    archive = Path(directory).resolve() / "archive"
    try:
        target = archive.joinpath(*parts).resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        raise NotFound() from exc
    if not target.is_relative_to(archive):
        raise NotFound()

    # Pin the parent directory so a link swap cannot redirect the deletion.
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    try:
        fd = os.open(archive, flags)
        try:
            for folder in parts[:-1]:
                child = os.open(folder, flags, dir_fd=fd)
                os.close(fd)
                fd = child
            entry = os.stat(parts[-1], dir_fd=fd, follow_symlinks=False)
            if not stat.S_ISREG(entry.st_mode):
                raise NotFound()
            os.unlink(parts[-1], dir_fd=fd)
        finally:
            os.close(fd)
    except (FileNotFoundError, NotADirectoryError, IsADirectoryError) as exc:
        raise NotFound() from exc
