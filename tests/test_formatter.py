"""Tests for the formatter module."""

from __future__ import annotations

from datetime import datetime, timezone

from auto_ai_news.fetcher import NewsItem
from auto_ai_news.formatter import format_digest
from auto_ai_news.summarizer import SummarizedItem


def _make_summary(title: str, tag: str, summary: str = "要約テキスト") -> SummarizedItem:
    return SummarizedItem(
        item=NewsItem(
            title=title,
            link=f"https://example.com/{title}",
            summary="excerpt",
            published=datetime(2026, 5, 12, 10, 0, tzinfo=timezone.utc),
            source="Test Source",
        ),
        tag=tag,
        summary=summary,
    )


def test_format_digest_empty_ja():
    out = format_digest([], language="ja")
    assert "自動AIニュースダイジェスト" in out
    assert "見つかりませんでした" in out


def test_format_digest_empty_en():
    out = format_digest([], language="en")
    assert "Auto AI News Digest" in out
    assert "No news items" in out


def test_format_digest_sorts_by_tag_priority_ja():
    items = [
        _make_summary("low", "[参考]"),
        _make_summary("high", "[重要]"),
        _make_summary("mid", "[注目]"),
    ]
    out = format_digest(items, language="ja")
    high_pos = out.index("high")
    mid_pos = out.index("mid")
    low_pos = out.index("low")
    assert high_pos < mid_pos < low_pos


def test_format_digest_includes_url_and_source():
    items = [_make_summary("title-x", "[重要]", summary="本文")]
    out = format_digest(items, language="ja")
    assert "本文" in out
    assert "https://example.com/title-x" in out
    assert "Test Source" in out
