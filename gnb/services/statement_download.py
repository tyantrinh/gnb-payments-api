"""Read regular files beneath the configured statements directory."""
import errno
import os
import stat
from pathlib import Path

from werkzeug.exceptions import BadRequest, NotFound
from werkzeug.utils import secure_filename


def read_statement(directory, filename):
    parts = []
    for part in filename.split("/"):
        name = secure_filename(part)
        if not name or name != part or len(name) > 255:
            raise BadRequest("Invalid statement name")
        parts.append(name)

    root = Path(directory).resolve()
    try:
        target = root.joinpath(*parts).resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        raise NotFound() from exc
    if not target.is_relative_to(root) or not target.is_file():
        raise NotFound()

    # Prevent link substitution between resolution and opening the file.
    flags = os.O_RDONLY | os.O_NOFOLLOW
    try:
        fd = os.open(root, flags | os.O_DIRECTORY)
        try:
            for index, component in enumerate(parts):
                mode = os.O_NONBLOCK if index == len(parts) - 1 else os.O_DIRECTORY
                child = os.open(component, flags | mode, dir_fd=fd)
                os.close(fd)
                fd = child
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise NotFound()
            with open(fd, "rb", closefd=False) as statement:
                return statement.read()
        finally:
            os.close(fd)
    except (FileNotFoundError, NotADirectoryError, PermissionError) as exc:
        raise NotFound() from exc
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            raise NotFound() from exc
        raise
