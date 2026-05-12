"""Tests for the summarizer module (no live API calls)."""

from __future__ import annotations

from auto_ai_news.summarizer import _extract


def test_extract_tag():
    text = "<tag>[重要]</tag>\n<summary>Hello</summary>"
    assert _extract("tag", text) == "[重要]"
    assert _extract("summary", text) == "Hello"


def test_extract_missing():
    assert _extract("tag", "no tags here") == ""


def test_extract_malformed():
    assert _extract("tag", "</tag><tag>") == ""
