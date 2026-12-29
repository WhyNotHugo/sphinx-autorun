"""Tests for the runblock directive."""

from __future__ import annotations

import pytest
from docutils.nodes import literal_block
from sphinx.testing.util import SphinxTestApp


def _literal_texts(app: SphinxTestApp) -> list[str]:
    doctree = app.env.get_and_resolve_doctree(
        "index", app.builder, tags=app.builder.tags
    )
    return [node.astext() for node in doctree.findall(literal_block)]


@pytest.mark.sphinx("html", testroot="empty-output", warningiserror=True)
def test_console_runblock_with_empty_output(app: SphinxTestApp) -> None:
    """Commands with no stdout/stderr must not raise UnboundLocalError."""
    app.build()
    assert _literal_texts(app) == ["$ true\n"]


@pytest.mark.sphinx("html", testroot="stdout", warningiserror=True)
def test_console_runblock_with_stdout(app: SphinxTestApp) -> None:
    app.build()
    assert _literal_texts(app) == ["$ echo hello\nhello\n"]


@pytest.mark.sphinx("html", testroot="stdout", warningiserror=True)
def test_pycon_exception_keeps_transcript(app: SphinxTestApp) -> None:
    (app.srcdir / "index.rst").write_text(
        "Title\n=====\n\n.. runblock:: pycon\n\n"
        "   >>> 1 + 1\n   >>> 1 / 0\n   >>> 3 + 4\n",
        encoding="utf-8",
    )
    app.build()
    (text,) = _literal_texts(app)
    assert text.startswith(">>> 1 + 1\n2\n>>> 1 / 0\nTraceback")
    assert "ZeroDivisionError" in text
    assert text.endswith(">>> 3 + 4\n7\n")
