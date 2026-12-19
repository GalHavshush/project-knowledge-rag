import os
from collections.abc import Iterator
from pathlib import Path

from knowledge_rag.connectors.filters import SKIP_DIRS, is_text, should_index


class LocalDirConnector:
    """Reads files from a directory on disk. Used by tests; needs no network."""

    def __init__(self, root: Path) -> None:
        self.root = root

    def resolve(self, ref: str) -> str:
        return ref

    def files(self, sha: str) -> Iterator[tuple[str, bytes]]:
        for dirpath, dirnames, filenames in os.walk(self.root):
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
            for name in sorted(filenames):
                full = Path(dirpath) / name
                rel = full.relative_to(self.root).as_posix()
                if full.is_symlink() or not should_index(rel, full.stat().st_size):
                    continue
                data = full.read_bytes()
                if is_text(data):
                    yield rel, data
