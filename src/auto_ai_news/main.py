"""CLI entry point for the auto AI news system."""

from __future__ import annotations

import argparse
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

from .config import Settings
from .fetcher import fetch_all
from .formatter import format_digest
from .summarizer import summarize_all


def _setup_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
    )


def run(settings: Settings) -> Path:
    """Run the pipeline: fetch → summarize → format → write to disk."""
    items = fetch_all(
        feeds=settings.feeds,
        max_items=settings.max_items_per_feed,
        lookback_hours=settings.lookback_hours,
    )
    logging.info("Fetched %d unique items across %d feeds", len(items), len(settings.feeds))

    summarized = summarize_all(
        api_key=settings.anthropic_api_key,
        items=items,
        model=settings.model,
        language=settings.language,
    )
    logging.info("Successfully summarized %d/%d items", len(summarized), len(items))

    digest = format_digest(summarized, language=settings.language)

    output_dir = Path(settings.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    output_path = output_dir / f"ai-news-{today}.md"
    output_path.write_text(digest, encoding="utf-8")

    latest = output_dir / "latest.md"
    latest.write_text(digest, encoding="utf-8")

    logging.info("Wrote digest to %s", output_path)
    return output_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Fetch and summarize AI news.")
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable debug logging.")
    args = parser.parse_args(argv)
    _setup_logging(args.verbose)

    try:
        settings = Settings.from_env()
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    try:
        run(settings)
    except Exception as exc:
        logging.exception("Pipeline failed: %s", exc)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
