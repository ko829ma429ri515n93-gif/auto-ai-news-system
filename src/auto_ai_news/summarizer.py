"""Summarize news items using the Claude API."""

from __future__ import annotations

import logging
from dataclasses import dataclass

import anthropic

from .fetcher import NewsItem

logger = logging.getLogger(__name__)


SYSTEM_PROMPT_JA = """あなたはAI業界に詳しい日本語のテクニカルライターです。
与えられたニュース記事のタイトルと概要を元に、以下の形式で簡潔にまとめてください:

- 1〜2文の日本語要約(主要な事実のみ。誇張や憶測は避ける)
- 重要度タグ: [重要] / [注目] / [参考] のいずれか

出力フォーマット:
<tag>重要度タグ</tag>
<summary>日本語要約</summary>

要約以外の出力(前置き・補足説明等)は禁止です。"""

SYSTEM_PROMPT_EN = """You are a technical writer focused on the AI industry.
Given a news headline and excerpt, produce a concise summary in the following format:

- A 1-2 sentence English summary (key facts only; avoid speculation)
- An importance tag: one of [Major], [Notable], or [FYI]

Output format:
<tag>importance tag</tag>
<summary>english summary</summary>

Do not include any preamble or extra commentary."""


@dataclass(frozen=True)
class SummarizedItem:
    item: NewsItem
    tag: str
    summary: str


def _build_prompt(item: NewsItem) -> str:
    return (
        f"Source: {item.source}\n"
        f"Title: {item.title}\n"
        f"Published: {item.published.isoformat()}\n"
        f"Excerpt: {item.summary or '(no excerpt)'}\n"
        f"URL: {item.link}"
    )


def _extract(tag: str, text: str) -> str:
    open_tag = f"<{tag}>"
    close_tag = f"</{tag}>"
    start = text.find(open_tag)
    end = text.find(close_tag)
    if start == -1 or end == -1 or end <= start:
        return ""
    return text[start + len(open_tag) : end].strip()


def summarize_item(
    client: anthropic.Anthropic,
    item: NewsItem,
    model: str,
    language: str = "ja",
) -> SummarizedItem:
    """Summarize a single news item via the Claude API."""
    system_prompt = SYSTEM_PROMPT_JA if language == "ja" else SYSTEM_PROMPT_EN
    user_prompt = _build_prompt(item)

    with client.messages.stream(
        model=model,
        max_tokens=1024,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    ) as stream:
        final = stream.get_final_message()

    text = "".join(block.text for block in final.content if block.type == "text").strip()
    tag = _extract("tag", text) or ("[参考]" if language == "ja" else "[FYI]")
    summary = _extract("summary", text) or text
    logger.debug("Summarized: %s -> %s", item.title, summary[:60])
    return SummarizedItem(item=item, tag=tag, summary=summary)


def summarize_all(
    api_key: str,
    items: list[NewsItem],
    model: str,
    language: str = "ja",
) -> list[SummarizedItem]:
    """Summarize all items, skipping any that fail."""
    client = anthropic.Anthropic(api_key=api_key)
    results: list[SummarizedItem] = []
    for idx, item in enumerate(items, 1):
        logger.info("Summarizing %d/%d: %s", idx, len(items), item.title[:80])
        try:
            results.append(summarize_item(client, item, model=model, language=language))
        except anthropic.APIError as exc:
            logger.error("API error summarizing %r: %s", item.title, exc)
        except Exception as exc:
            logger.exception("Unexpected error summarizing %r: %s", item.title, exc)
    return results
