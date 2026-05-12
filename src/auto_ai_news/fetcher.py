"""Fetch news items from RSS/Atom feeds."""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser

import feedparser

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class NewsItem:
    title: str
    link: str
    summary: str
    published: datetime
    source: str


class _HTMLStripper(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self._parts.append(data)

    def text(self) -> str:
        return "".join(self._parts)


def _strip_html(value: str) -> str:
    if not value:
        return ""
    stripper = _HTMLStripper()
    stripper.feed(value)
    text = stripper.text()
    return re.sub(r"\s+", " ", text).strip()


def _parse_published(entry: feedparser.FeedParserDict) -> datetime:
    for key in ("published_parsed", "updated_parsed", "created_parsed"):
        value = entry.get(key)
        if value:
            return datetime(*value[:6], tzinfo=timezone.utc)
    return datetime.now(timezone.utc)


def fetch_feed(url: str, max_items: int, lookback_hours: int) -> list[NewsItem]:
    """Fetch one feed and return items newer than `lookback_hours`."""
    logger.info("Fetching feed: %s", url)
    parsed = feedparser.parse(url)
    if parsed.bozo and not parsed.entries:
        logger.warning("Feed parse error for %s: %s", url, parsed.bozo_exception)
        return []

    source = _strip_html(parsed.feed.get("title", url)) or url
    cutoff = datetime.now(timezone.utc) - timedelta(hours=lookback_hours)
    items: list[NewsItem] = []

    for entry in parsed.entries[: max_items * 3]:
        published = _parse_published(entry)
        if published < cutoff:
            continue
        title = _strip_html(entry.get("title", "")) or "(untitled)"
        link = entry.get("link", "")
        raw_summary = entry.get("summary") or entry.get("description") or ""
        summary = _strip_html(raw_summary)[:1000]
        items.append(
            NewsItem(
                title=title,
                link=link,
                summary=summary,
                published=published,
                source=source,
            )
        )
        if len(items) >= max_items:
            break

    logger.info("Collected %d items from %s", len(items), source)
    return items


def fetch_all(feeds: tuple[str, ...], max_items: int, lookback_hours: int) -> list[NewsItem]:
    """Fetch all feeds and return a deduplicated, sorted list of items."""
    seen_links: set[str] = set()
    items: list[NewsItem] = []
    for url in feeds:
        try:
            for item in fetch_feed(url, max_items, lookback_hours):
                if item.link and item.link in seen_links:
                    continue
                if item.link:
                    seen_links.add(item.link)
                items.append(item)
        except Exception as exc:
            logger.exception("Failed to fetch %s: %s", url, exc)
    items.sort(key=lambda i: i.published, reverse=True)
    return items
