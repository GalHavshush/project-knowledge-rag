"""Decide which repository files are worth indexing."""

from pathlib import PurePosixPath

ALLOWED_EXTENSIONS = frozenset({".py", ".md", ".rst", ".toml", ".yaml", ".yml"})
MAX_FILE_BYTES = 200 * 1024
SKIP_DIRS = frozenset(
    {
        ".git",
        "node_modules",
        "vendor",
        "venv",
        ".venv",
        "__pycache__",
        "dist",
        "build",
        "site-packages",
    }
)


def should_index(path: str, size: int) -> bool:
    """True if a file at this repo-relative POSIX path and byte size is indexable.

    Lockfiles (uv.lock, poetry.lock, ...) are excluded because ``.lock`` is not
    an allowed extension.
    """
    p = PurePosixPath(path)
    if p.suffix not in ALLOWED_EXTENSIONS or size > MAX_FILE_BYTES:
        return False
    if ".min." in p.name:
        return False
    return not any(part in SKIP_DIRS for part in p.parts[:-1])


def is_text(data: bytes) -> bool:
    """True if the bytes look like UTF-8 text (no NUL bytes, decodes cleanly)."""
    if b"\x00" in data:
        return False
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return True
