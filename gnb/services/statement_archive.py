"""Create ZIP archives of statements without invoking a shell."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from werkzeug.utils import secure_filename


def create_statement_archive(directory, requested):
    if not isinstance(requested, str) or not 1 <= len(requested) <= 251:
        return None
    name = secure_filename(requested)
    if name != requested:
        return None
    root = Path(directory).resolve()
    destination = root / f"{name}.zip"
    if (
        destination.is_symlink()
        or destination.resolve().parent != root
        or (destination.exists() and not destination.is_file())
    ):
        return None

    # Keep partial archives out of concurrent ZIPs and replace the previous result atomically.
    prefix = ".statement-zip-"
    with TemporaryDirectory(dir=root, prefix=prefix) as staging:
        pending = Path(staging) / "archive.zip"
        with ZipFile(pending, "w", compression=ZIP_DEFLATED) as archive:
            for folder, directories, files in root.walk():
                if folder == root:
                    directories[:] = [d for d in directories if not d.startswith(prefix)]
                else:
                    archive.write(folder, folder.relative_to(root))
                for filename in files:
                    path = folder / filename
                    if path != destination and not path.is_symlink() and path.is_file():
                        archive.write(path, path.relative_to(root))
        pending.replace(destination)
    return name
