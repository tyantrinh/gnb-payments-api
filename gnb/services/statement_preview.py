"""Read statement previews from the templates directory."""
import errno
import os
import stat
from pathlib import Path

from werkzeug.exceptions import BadRequest, NotFound
from werkzeug.utils import secure_filename


def read_template(directory, requested):
    parts = []
    for component in requested.split("/"):
        name = secure_filename(component)
        if not name or name != component or len(name) > 255:
            raise BadRequest("Invalid template path")
        parts.append(name)

    templates = Path(directory).resolve() / "templates"
    try:
        target = templates.joinpath(*parts).resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        raise NotFound() from exc
    if not target.is_relative_to(templates) or not target.is_file():
        raise NotFound()

    # Prevent a link swap between path resolution and opening the template.
    flags = os.O_RDONLY | os.O_NOFOLLOW
    try:
        fd = os.open(templates, flags | os.O_DIRECTORY)
        try:
            for index, component in enumerate(parts):
                mode = os.O_NONBLOCK if index == len(parts) - 1 else os.O_DIRECTORY
                child = os.open(component, flags | mode, dir_fd=fd)
                os.close(fd)
                fd = child
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise NotFound()
            with open(fd, closefd=False) as template:
                return template.read()
        finally:
            os.close(fd)
    except OSError as exc:
        if exc.errno in (errno.ENOENT, errno.ENOTDIR, errno.ELOOP, errno.EACCES):
            raise NotFound() from exc
        raise
