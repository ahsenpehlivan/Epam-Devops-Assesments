import logging
import os
import shutil
import sys
import tempfile
import zipfile


LOGGER = logging.getLogger(__name__)


def setup_logging() -> None:
    """Configure basic logging for the script."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s:%(name)s:%(message)s",
    )


def get_zip_paths(zip_path: str) -> tuple[str, str]:
    """Return original and new archive paths.

    New archive path is created by inserting "_new" before extension.
    """
    base, ext = os.path.splitext(os.path.abspath(zip_path))
    if not ext:
        ext = ".zip"
    new_zip = f"{base}_new{ext}"
    return os.path.abspath(zip_path), new_zip


def collect_directories_without_init(root_dir: str) -> list[str]:
    """Collect directories (except root) that do not contain __init__.py.

    Returns absolute paths. A directory is considered "without __init__.py"
    if it does not contain a file named "__init__.py" directly inside it.

    Only the top-most such directories are returned: if a parent directory
    is selected, its children are not added separately.
    """
    candidates: list[str] = []

    for dirpath, dirnames, filenames in os.walk(root_dir):
        # Skip the root directory itself.
        if os.path.abspath(dirpath) == os.path.abspath(root_dir):
            continue

        if "__init__.py" not in filenames:
            candidates.append(os.path.abspath(dirpath))

    # Keep only top-most directories: if a directory is already scheduled
    # for removal, its children should not be listed separately.
    selected: list[str] = []
    for path in sorted(candidates):
        if not any(
            path == parent or path.startswith(parent + os.sep)
            for parent in selected
        ):
            selected.append(path)

    return selected


def write_cleaned_file(root_dir: str, removed_dirs: list[str]) -> None:
    """Write cleaned.txt with sorted list of removed directories.

    Paths are written relative to root_dir and use forward slashes.
    """
    rel_paths = [
        os.path.relpath(d, root_dir)
        for d in removed_dirs
    ]
    # Use forward slashes for consistency across platforms.
    normalized = sorted(p.replace(os.path.sep, "/") for p in rel_paths)
    cleaned_path = os.path.join(root_dir, "cleaned.txt")

    with open(cleaned_path, "w", encoding="utf-8") as f:
        for path in normalized:
            f.write(f"{path}\n")


def create_new_archive(root_dir: str, new_zip_path: str) -> None:
    """Create a new zip archive from the contents of root_dir."""
    with zipfile.ZipFile(new_zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for foldername, _dirnames, filenames in os.walk(root_dir):
            for filename in filenames:
                file_path = os.path.join(foldername, filename)
                arcname = os.path.relpath(file_path, root_dir)
                zf.write(file_path, arcname)


def clean_archive(zip_path: str) -> None:
    """Main cleaning workflow."""
    original_zip, new_zip = get_zip_paths(zip_path)
    LOGGER.info("Using archive: %s", original_zip)
    LOGGER.info("New archive will be created as: %s", new_zip)

    if not os.path.isfile(original_zip):
        LOGGER.error("Archive not found: %s", original_zip)
        raise FileNotFoundError(f"Archive not found: {original_zip}")

    with tempfile.TemporaryDirectory() as temp_dir:
        LOGGER.info("Extracting archive to temporary directory: %s", temp_dir)
        with zipfile.ZipFile(original_zip, "r") as zf:
            zf.extractall(temp_dir)

        # temp_dir is treated as the root of the extracted project.
        removed_dirs = collect_directories_without_init(temp_dir)
        LOGGER.info("Directories without __init__.py: %d", len(removed_dirs))

        for directory in removed_dirs:
            LOGGER.info("Removing directory: %s", directory)
            shutil.rmtree(directory)

        # cleaned.txt must exist even if nothing was removed.
        write_cleaned_file(temp_dir, removed_dirs)

        LOGGER.info("Creating new archive...")
        create_new_archive(temp_dir, new_zip)

    LOGGER.info("Finished. New archive: %s", new_zip)


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: python clean_app.py <zip-file name>")
        return 1

    setup_logging()
    try:
        clean_archive(argv[1])
    except Exception as exc:
        LOGGER.exception("Failed to clean archive: %s", exc)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
