"""Count immediate, non-hidden entries within the statement tree."""
import os
from pathlib import Path

from werkzeug.utils import secure_filename


def count_visible_entries(directory, folder):
    components = []
    for part in Path(folder).parts:
        name = secure_filename(part)
        if not name or name != part or len(name) > 255:
            return None
        components.append(name)

    # Open each directory relative to its parent without following a substituted link.
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    try:
        fd = os.open(Path(directory).resolve(), flags)
        try:
            for component in components:
                child = os.open(component, flags, dir_fd=fd)
                os.close(fd)
                fd = child
            with os.scandir(fd) as entries:
                return sum(1 for entry in entries if not entry.name.startswith("."))
        finally:
            os.close(fd)
    except FileNotFoundError:
        return 0
    except NotADirectoryError:
        return None
