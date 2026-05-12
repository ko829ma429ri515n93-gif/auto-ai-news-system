# auto-ai-news-system

AI関連ニュースをRSSフィードから自動収集し、Claude API (`claude-opus-4-7`) で日本語要約し、Markdownダイジェストとして出力するシステムです。GitHub Actionsで毎日自動実行できます。

## 機能

- 複数のRSS/Atomフィードから記事を取得 (Anthropic / OpenAI / Google AI / Hugging Face / Hacker News など)
- 直近の記事のみフィルタリング (デフォルト24時間)
- リンク重複を排除
- Claude API (adaptive thinking + streaming) で日本語要約 & 重要度タグ付与
- Markdownダイジェストを `output/ai-news-YYYY-MM-DD.md` と `output/latest.md` に書き出し
- GitHub Actionsで毎日07:00 JSTに自動実行 (`.github/workflows/daily-news.yml`)

## セットアップ

```bash
git clone https://github.com/ko829ma429ri515n93-gif/auto-ai-news-system.git
cd auto-ai-news-system
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env  # ANTHROPIC_API_KEY を設定
```

## 使い方

```bash
export ANTHROPIC_API_KEY=sk-ant-...
auto-ai-news -v
cat output/latest.md
```

## 環境変数

| 変数 | 説明 | デフォルト |
|---|---|---|
| `ANTHROPIC_API_KEY` | 必須。Claude APIキー | - |
| `AI_NEWS_MODEL` | 使用モデル | `claude-opus-4-7` |
| `AI_NEWS_LANGUAGE` | 出力言語 (`ja` / `en`) | `ja` |
| `AI_NEWS_MAX_ITEMS` | フィードあたり最大記事数 | `5` |
| `AI_NEWS_LOOKBACK_HOURS` | 何時間以内の記事を対象とするか | `24` |
| `AI_NEWS_OUTPUT_DIR` | 出力ディレクトリ | `output` |
| `AI_NEWS_FEEDS` | カンマ区切りのフィードURL | (内蔵デフォルト) |

## GitHub Actionsでの自動実行

リポジトリの **Settings → Secrets and variables → Actions** に `ANTHROPIC_API_KEY` を登録すると、毎日07:00 JSTに自動でダイジェストが生成・コミットされます。手動実行は **Actions** タブから `Daily AI News` → `Run workflow`。

## アーキテクチャ

```
fetcher.py     RSSフィード取得 + HTML除去 + 重複排除
summarizer.py  Claude API で各記事を要約 (streaming + adaptive thinking)
formatter.py   Markdownダイジェストに整形 (重要度順)
main.py        CLIエントリポイント
config.py      環境変数からの設定読み込み
```

## 開発

```bash
pytest                  # テスト実行
ruff check src tests    # リント
```

## ライセンス

MIT
