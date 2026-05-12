"""Configuration for the auto AI news system."""

from __future__ import annotations

import os
from dataclasses import dataclass, field

DEFAULT_FEEDS: tuple[str, ...] = (
    "https://www.anthropic.com/news/rss.xml",
    "https://openai.com/news/rss.xml",
    "https://blog.google/technology/ai/rss/",
    "https://huggingface.co/blog/feed.xml",
    "https://hnrss.org/newest?q=AI+OR+LLM+OR+Claude+OR+GPT",
)


@dataclass(frozen=True)
class Settings:
    """Runtime settings, populated from environment variables."""

    anthropic_api_key: str
    model: str = "claude-opus-4-7"
    feeds: tuple[str, ...] = field(default_factory=lambda: DEFAULT_FEEDS)
    max_items_per_feed: int = 5
    lookback_hours: int = 24
    output_dir: str = "output"
    language: str = "ja"

    @classmethod
    def from_env(cls) -> Settings:
        api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set. Set it in the environment or a .env file."
            )

        feeds_env = os.environ.get("AI_NEWS_FEEDS", "").strip()
        feeds = (
            tuple(f.strip() for f in feeds_env.split(",") if f.strip())
            if feeds_env
            else DEFAULT_FEEDS
        )

        return cls(
            anthropic_api_key=api_key,
            model=os.environ.get("AI_NEWS_MODEL", "claude-opus-4-7"),
            feeds=feeds,
            max_items_per_feed=int(os.environ.get("AI_NEWS_MAX_ITEMS", "5")),
            lookback_hours=int(os.environ.get("AI_NEWS_LOOKBACK_HOURS", "24")),
            output_dir=os.environ.get("AI_NEWS_OUTPUT_DIR", "output"),
            language=os.environ.get("AI_NEWS_LANGUAGE", "ja"),
        )
