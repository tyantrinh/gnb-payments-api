"""Store loan documents under the configured upload root."""
import os
from pathlib import Path
from secrets import token_hex

from werkzeug.utils import secure_filename


def save_loan_document(directory, requested, upload):
    name = secure_filename(requested)
    if not name or name != requested or name.startswith("-") or len(name) > 255:
        return False

    loans = Path(directory).resolve() / "loans"
    target = loans / name
    if loans.is_symlink() or target.is_symlink() or target.resolve().parent != loans:
        return False
    if target.exists() and not target.is_file():
        return False

    # Pin the directory and replace the entry without writing through existing links.
    folder = os.open(loans, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        staged = ".upload-" + token_hex(16)
        fd = os.open(staged, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=folder)
        try:
            with os.fdopen(fd, "wb") as stream:
                upload.save(stream)
            os.replace(staged, name, src_dir_fd=folder, dst_dir_fd=folder)
        except BaseException:
            os.unlink(staged, dir_fd=folder)
            raise
    finally:
        os.close(folder)
    return True
