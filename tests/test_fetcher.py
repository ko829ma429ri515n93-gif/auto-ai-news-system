"""Tests for the fetcher module."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from auto_ai_news.fetcher import NewsItem, _strip_html, fetch_all, fetch_feed


def test_strip_html_basic():
    assert _strip_html("<p>Hello <b>world</b></p>") == "Hello world"


def test_strip_html_collapses_whitespace():
    assert _strip_html("foo\n\n   bar\t\tbaz") == "foo bar baz"


def test_strip_html_empty():
    assert _strip_html("") == ""


def _fake_feed(entries):
    class _Feed:
        bozo = False
        bozo_exception = None
        feed = {"title": "Test Feed"}

        def __init__(self):
            self.entries = entries

    return _Feed()


def test_fetch_feed_respects_lookback():
    now = datetime.now(timezone.utc)
    recent = now - timedelta(hours=1)
    old = now - timedelta(hours=48)

    entries = [
        {
            "title": "Recent",
            "link": "https://example.com/recent",
            "summary": "Recent summary",
            "published_parsed": recent.timetuple(),
        },
        {
            "title": "Old",
            "link": "https://example.com/old",
            "summary": "Old summary",
            "published_parsed": old.timetuple(),
        },
    ]

    with patch("auto_ai_news.fetcher.feedparser.parse", return_value=_fake_feed(entries)):
        items = fetch_feed("https://example.com/feed", max_items=5, lookback_hours=24)

    assert len(items) == 1
    assert items[0].title == "Recent"
    assert items[0].source == "Test Feed"


def test_fetch_feed_limits_count():
    now = datetime.now(timezone.utc)
    entries = [
        {
            "title": f"Item {i}",
            "link": f"https://example.com/{i}",
            "summary": "x",
            "published_parsed": now.timetuple(),
        }
        for i in range(10)
    ]
    with patch("auto_ai_news.fetcher.feedparser.parse", return_value=_fake_feed(entries)):
        items = fetch_feed("https://example.com/feed", max_items=3, lookback_hours=24)
    assert len(items) == 3


def test_fetch_all_deduplicates_by_link():
    now = datetime.now(timezone.utc)
    entry = {
        "title": "Same",
        "link": "https://example.com/same",
        "summary": "x",
        "published_parsed": now.timetuple(),
    }
    with patch("auto_ai_news.fetcher.feedparser.parse", return_value=_fake_feed([entry])):
        items = fetch_all(
            feeds=("https://a.example/feed", "https://b.example/feed"),
            max_items=5,
            lookback_hours=24,
        )
    assert len(items) == 1


def test_news_item_is_immutable():
    item = NewsItem(
        title="t",
        link="https://example.com",
        summary="s",
        published=datetime.now(timezone.utc),
        source="src",
    )
    try:
        item.title = "new"  # type: ignore[misc]
    except Exception:
        return
    raise AssertionError("NewsItem should be frozen")
