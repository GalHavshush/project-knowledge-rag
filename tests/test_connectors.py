import io
import tarfile
from pathlib import Path

import httpx
import pytest

from knowledge_rag.connectors.filters import MAX_FILE_BYTES, is_text, should_index
from knowledge_rag.connectors.github import GitHubConnector
from knowledge_rag.connectors.local import LocalDirConnector


@pytest.mark.parametrize(
    ("path", "size", "expected"),
    [
        ("README.md", 100, True),
        ("src/app/main.py", 100, True),
        ("docs/guide.rst", 100, True),
        ("pyproject.toml", 100, True),
        ("ci/config.yml", 100, True),
        ("ci/config.yaml", 100, True),
        ("src/app/main.py", MAX_FILE_BYTES, True),
        ("src/app/main.py", MAX_FILE_BYTES + 1, False),
        ("uv.lock", 100, False),
        ("poetry.lock", 100, False),
        ("logo.png", 100, False),
        ("Makefile", 100, False),
        ("node_modules/pkg/index.md", 100, False),
        ("src/vendor/lib.py", 100, False),
        (".venv/lib/x.py", 100, False),
        ("docs/build/index.md", 100, False),
        ("static/app.min.py", 100, False),
    ],
)
def test_should_index(path: str, size: int, expected: bool) -> None:
    assert should_index(path, size) is expected


def test_is_text() -> None:
    assert is_text("héllo".encode())
    assert not is_text(b"abc\x00def")
    assert not is_text(b"\xff\xfe\xfa")


def test_local_connector_filters_and_orders(tmp_path: Path) -> None:
    (tmp_path / "a.py").write_text("print('a')")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "b.md").write_text("# b")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "x.py").write_text("skipped")
    (tmp_path / "image.png").write_bytes(b"\x89PNG")
    (tmp_path / "bin.py").write_bytes(b"\x00\x01")
    (tmp_path / "link.py").symlink_to(tmp_path / "a.py")

    connector = LocalDirConnector(tmp_path)
    sha = connector.resolve("abc123")
    assert sha == "abc123"
    assert list(connector.files(sha)) == [
        ("a.py", b"print('a')"),
        ("docs/b.md", b"# b"),
    ]


def _tarball(entries: list[tuple[str, bytes | None]]) -> bytes:
    """Build a .tar.gz like GitHub's: everything under one top-level folder.

    An entry whose content is None becomes a symlink.
    """
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for name, content in entries:
            info = tarfile.TarInfo(name)
            if content is None:
                info.type = tarfile.SYMTYPE
                info.linkname = "/etc/passwd"
                tar.addfile(info)
            else:
                info.size = len(content)
                tar.addfile(info, io.BytesIO(content))
    return buf.getvalue()


def _connector(
    tarball: bytes, **kwargs: int
) -> tuple[GitHubConnector, list[httpx.Request]]:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        if request.url.path.endswith("/commits/main"):
            return httpx.Response(200, text="f" * 40 + "\n")
        if request.url.path.endswith("/tarball/" + "f" * 40):
            return httpx.Response(200, content=tarball)
        return httpx.Response(404)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    return GitHubConnector(
        "o", "r", token="secret-token", client=client, **kwargs
    ), seen


def test_github_resolve_and_files() -> None:
    tarball = _tarball(
        [
            ("o-r-fff/README.md", b"# hi"),
            ("o-r-fff/src/app.py", b"x = 1"),
            ("o-r-fff/node_modules/z.py", b"skipped"),
            ("o-r-fff/logo.png", b"\x89PNG"),
            ("o-r-fff/evil.py", None),  # symlink
            ("o-r-fff/../escape.py", b"traversal"),
            ("/abs.py", b"absolute"),
            ("o-r-fff/big.py", b"x" * (MAX_FILE_BYTES + 1)),
        ]
    )
    connector, seen = _connector(tarball)

    sha = connector.resolve("main")
    assert sha == "f" * 40
    assert sorted(connector.files(sha)) == [
        ("README.md", b"# hi"),
        ("src/app.py", b"x = 1"),
    ]
    assert all(r.headers["Authorization"] == "Bearer secret-token" for r in seen)


def test_github_tarball_size_cap() -> None:
    connector, _ = _connector(
        _tarball([("o-r-fff/a.py", b"x" * 5000)]), max_tarball_bytes=100
    )
    with pytest.raises(ValueError, match="size cap"):
        list(connector.files("f" * 40))


def test_github_http_error_raises() -> None:
    connector, _ = _connector(b"")
    with pytest.raises(httpx.HTTPStatusError):
        connector.resolve("nope")
