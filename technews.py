#!/usr/bin/env python3
"""Fetch public technology RSS feeds, filter relevant items, and emit small context."""
from __future__ import annotations

import hashlib
import html
import json
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_STATE = Path(__file__).resolve().parent / "state" / "news-feed-state.json"
STATE = Path(__import__("os").environ.get("TECHNEWS_STATE_FILE", DEFAULT_STATE))
FEEDS = {
    "TechCrunch AI": "https://techcrunch.com/category/artificial-intelligence/feed/",
    "The Verge AI": "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml",
    "Ars Technica AI": "https://feeds.arstechnica.com/arstechnica/technology-lab",
    "MIT Technology Review AI": "https://www.technologyreview.com/topic/artificial-intelligence/feed/",
    "VentureBeat AI": "https://venturebeat.com/category/ai/feed/",
    "Hacker News": "https://hnrss.org/newest?q=AI+OR+agents+OR+MCP+OR+OpenAI+OR+Anthropic",
    "Hugging Face": "https://huggingface.co/blog/feed.xml",
    "arXiv AI": "https://export.arxiv.org/rss/cs.AI",
}
KEYWORDS = re.compile(
    r"\b(ai|artificial intelligence|agent|agents|agentic|llm|model|models|api|mcp|"
    r"openai|anthropic|claude|gpt|gemini|google deepmind|meta ai|xai|mistral|"
    r"hugging face|n8n|automation|browserbase|playwright|skill|robotics|"
    r"machine learning|deep learning|inference|benchmark|open source)\b",
    re.I,
)
HEADERS = {"User-Agent": "technology-radar/1.0 (+RSS collector)"}


def load_state() -> dict:
    try:
        return json.loads(STATE.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return {"seen": {}}


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as response:
        return response.read(800_000)


def text(node: ET.Element | None) -> str:
    if node is None:
        return ""
    return " ".join("".join(node.itertext()).split())


def parse_feed(source: str, url: str, body: bytes) -> list[dict]:
    root = ET.fromstring(body)
    items = root.findall(".//item")
    if not items:
        items = root.findall(".//{*}entry")
    result = []
    for item in items[:40]:
        title = text(item.find("title"))
        link_node = item.find("link")
        link = text(link_node)
        if not link and link_node is not None:
            link = link_node.attrib.get("href", "")
        if not link:
            link = text(item.find("{*}link"))
        summary = text(item.find("description")) or text(item.find("{*}summary"))
        published = (
            text(item.find("pubDate"))
            or text(item.find("published"))
            or text(item.find("{*}updated"))
        )
        summary = re.sub(r"<[^>]+>", " ", summary)
        summary = html.unescape(" ".join(summary.split()))
        if not title or not link:
            continue
        haystack = f"{title} {summary}"
        if not KEYWORDS.search(haystack):
            continue
        canonical = link.split("#", 1)[0]
        key = hashlib.sha256(canonical.encode()).hexdigest()[:20]
        result.append({
            "id": key,
            "source": source,
            "title": title,
            "url": canonical,
            "published": published,
            "summary": summary[:500],
        })
    return result


def main() -> int:
    send_mode = "--send" in sys.argv
    state = load_state()
    seen = state.setdefault("seen", {})
    fresh: list[dict] = []
    failures: list[str] = []
    for source, url in FEEDS.items():
        try:
            for item in parse_feed(source, url, fetch(url)):
                if item["id"] not in seen:
                    fresh.append(item)
        except Exception as exc:
            failures.append(f"{source}: {type(exc).__name__}")
    fresh.sort(key=lambda x: (x["published"], x["source"]), reverse=True)
    # Keep the prompt bounded; the full state remains local for deduplication.
    selected = fresh[:5]
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for item in fresh:
        seen[item["id"]] = {"title": item["title"], "seen_at": now}
    if len(seen) > 3000:
        for key in list(seen)[:-3000]:
            del seen[key]
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n")
    if not selected:
        if not send_mode:
            print("NO_CHANGE")
            if failures:
                print("SOURCE_FAILURES: " + "; ".join(failures))
        return 0
    if send_mode:
        print("📰 *Technology News*\n")
    else:
        print(f"NEW_TECH_ITEMS: {len(selected)}")
    for n, item in enumerate(selected, 1):
        print(f"\n[{n}] {item['source']} | {item['published']}\n{item['title']}\n{item['url']}\n{item['summary']}")
    if failures:
        print("\nSOURCE_FAILURES: " + "; ".join(failures))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (BrokenPipeError, KeyboardInterrupt):
        raise SystemExit(0)
