"""The files `linear watch` writes itself, next to the changelog of cli-watch-kit."""

from __future__ import annotations

from pathlib import Path
from typing import cast

import pytest
from cli_watch_kit.client import Backend, WriterContext
from cli_watch_kit.events import Event
from cli_watch_kit.paths import ScratchpadMissing
from cli_watch_kit.sinks import StatusOutput
from cli_watch_kit.source import Target

from linear_mcp.watch.files import LinearWriter, resource_dir

COMMENT = Event(
    "comment_created",
    "issue ABC-1",
    1,
    "2026-01-10T10:00:30Z",
    {"issue": "ABC-1", "comment_id": "c1", "author": "Jane", "created_at": "2026-01-10T10:00:30Z", "body": "Hello"},
)


def writer(base: Path) -> LinearWriter:
    target = Target("issue", "ABC-1")
    place = resource_dir("example")(base, target)
    return LinearWriter(WriterContext(base, place, target, cast(Backend, None), StatusOutput("")))


def test_a_comment_file_goes_into_a_new_comments_dir(tmp_path: Path) -> None:
    base = tmp_path / "scratchpad" / "linear-watch"
    base.mkdir(parents=True)

    [event] = writer(base).attach([COMMENT])

    path = base / "example" / "issues" / "ABC-1" / "comments" / "20260110T100030-Jane-c1.md"
    assert event.artifacts == (str(path),)
    assert path.read_text().endswith("\n\nHello\n")


def test_a_comment_file_never_creates_the_scratchpad(tmp_path: Path) -> None:
    """The scratchpad was deleted during the watch. cli-watch-kit moves the watch on this error."""
    scratchpad = tmp_path / "scratchpad"

    with pytest.raises(ScratchpadMissing):
        writer(scratchpad / "linear-watch").attach([COMMENT])

    assert not scratchpad.exists()
