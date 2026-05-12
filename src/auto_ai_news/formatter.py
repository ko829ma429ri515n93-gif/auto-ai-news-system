"""Format summarized news items as Markdown."""

from __future__ import annotations

from datetime import datetime, timezone

from .summarizer import SummarizedItem

TAG_ORDER_JA = ("[重要]", "[注目]", "[参考]")
TAG_ORDER_EN = ("[Major]", "[Notable]", "[FYI]")


def _tag_rank(tag: str, language: str) -> int:
    order = TAG_ORDER_JA if language == "ja" else TAG_ORDER_EN
    for i, t in enumerate(order):
        if t in tag:
            return i
    return len(order)


def format_digest(items: list[SummarizedItem], language: str = "ja") -> str:
    """Render summarized items as a Markdown digest."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    if language == "ja":
        title = "# 自動AIニュースダイジェスト"
        generated_label = "生成日時"
        empty_msg = "本日対象のニュースは見つかりませんでした。"
        source_label = "出典"
    else:
        title = "# Auto AI News Digest"
        generated_label = "Generated"
        empty_msg = "No news items found for the lookback window."
        source_label = "Source"

    lines: list[str] = [title, "", f"_{generated_label}: {now}_", ""]

    if not items:
        lines.append(empty_msg)
        return "\n".join(lines) + "\n"

    sorted_items = sorted(
        items,
        key=lambda s: (_tag_rank(s.tag, language), -s.item.published.timestamp()),
    )

    for s in sorted_items:
        published = s.item.published.strftime("%Y-%m-%d")
        lines.append(f"## {s.tag} {s.item.title}")
        lines.append("")
        lines.append(s.summary)
        lines.append("")
        lines.append(f"- {source_label}: {s.item.source} ({published})")
        if s.item.link:
            lines.append(f"- URL: {s.item.link}")
        lines.append("")

    return "\n".join(lines) + "\n"
