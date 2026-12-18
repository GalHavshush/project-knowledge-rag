import tarfile
import tempfile
from collections.abc import Iterator
from pathlib import PurePosixPath
from typing import IO

import httpx

from knowledge_rag.connectors.filters import is_text, should_index

API = "https://api.github.com"
MAX_TARBALL_BYTES = 100 * 1024 * 1024


class GitHubConnector:
    """Fetches a public (or token-accessible) repo as a tarball at a given SHA."""

    def __init__(
        self,
        owner: str,
        repo: str,
        token: str | None = None,
        client: httpx.Client | None = None,
        max_tarball_bytes: int = MAX_TARBALL_BYTES,
    ) -> None:
        self.owner = owner
        self.repo = repo
        self.max_tarball_bytes = max_tarball_bytes
        headers = {"X-GitHub-Api-Version": "2022-11-28"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        self._client = client or httpx.Client(follow_redirects=True, timeout=60)
        self._headers = headers

    def resolve(self, ref: str) -> str:
        response = self._client.get(
            f"{API}/repos/{self.owner}/{self.repo}/commits/{ref}",
            headers={**self._headers, "Accept": "application/vnd.github.sha"},
        )
        response.raise_for_status()
        return response.text.strip()

    def files(self, sha: str) -> Iterator[tuple[str, bytes]]:
        with tempfile.TemporaryFile() as tmp:
            self._download(sha, tmp)
            tmp.seek(0)
            with tarfile.open(fileobj=tmp, mode="r:gz") as tar:
                for member in tar:
                    if not member.isfile():  # skips symlinks, hardlinks, dirs
                        continue
                    # GitHub wraps everything in a "<owner>-<repo>-<sha>/" folder.
                    parts = PurePosixPath(member.name).parts[1:]
                    if (
                        not parts
                        or ".." in parts
                        or PurePosixPath(member.name).is_absolute()
                    ):
                        continue
                    path = PurePosixPath(*parts).as_posix()
                    if not should_index(path, member.size):
                        continue
                    extracted = tar.extractfile(member)
                    if extracted is None:
                        continue
                    data = extracted.read()
                    if is_text(data):
                        yield path, data

    def _download(self, sha: str, dest: IO[bytes]) -> None:
        url = f"{API}/repos/{self.owner}/{self.repo}/tarball/{sha}"
        total = 0
        with self._client.stream("GET", url, headers=self._headers) as response:
            response.raise_for_status()
            for chunk in response.iter_bytes():
                total += len(chunk)
                if total > self.max_tarball_bytes:
                    raise ValueError("tarball exceeds the download size cap")
                dest.write(chunk)
