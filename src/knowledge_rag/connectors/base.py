from collections.abc import Iterator
from typing import Protocol


class Connector(Protocol):
    """A source of repository files at an exact, immutable version."""

    def resolve(self, ref: str) -> str:
        """Turn a branch, tag or SHA into a full commit SHA."""
        ...

    def files(self, sha: str) -> Iterator[tuple[str, bytes]]:
        """Yield ``(repo-relative POSIX path, content)`` for each indexable file.

        Files that fail the filters in ``filters.py`` are never yielded.
        """
        ...
