"""Live news + lexicon sentiment from free RSS feeds (no API key)."""
from __future__ import annotations

BULL = {"rally", "surge", "gain", "gains", "jump", "jumps", "rise", "rises", "up",
        "high", "record", "outperform", "beat", "beats", "upgrade", "boost", "soar",
        "recover", "rebound", "optimism", "strong", "buy", "bullish", "profit", "tops"}
BEAR = {"fall", "falls", "drop", "drops", "slump", "plunge", "decline", "down", "low",
        "loss", "losses", "cut", "cuts", "downgrade", "weak", "fear", "fears", "concern",
        "selloff", "sell-off", "crash", "slip", "slips", "tumble", "bearish", "miss", "drag"}


def _sentiment(text: str) -> str:
    t = text.lower()
    b = sum(w in t for w in BULL)
    s = sum(w in t for w in BEAR)
    if b > s:
        return "bullish"
    if s > b:
        return "bearish"
    return "neutral"


class NewsProvider:
    name = "RSS (live)"

    def fetch(self, feeds, limit=6):
        import feedparser
        items, seen = [], set()
        for source, url in feeds:
            try:
                d = feedparser.parse(url)
            except Exception:
                continue
            for e in d.entries[:4]:
                title = (e.get("title") or "").strip()
                if not title or title.lower() in seen:
                    continue
                seen.add(title.lower())
                items.append({
                    "title": title,
                    "source": source,
                    "link": e.get("link", ""),
                    "sentiment": _sentiment(title + " " + e.get("summary", "")),
                })
        items = items[:limit]
        score = 50
        if items:
            b = sum(i["sentiment"] == "bullish" for i in items)
            s = sum(i["sentiment"] == "bearish" for i in items)
            score = round(50 + (b - s) / len(items) * 50)
        overall = "bullish" if score > 55 else "bearish" if score < 45 else "neutral"
        return {"headlines": items, "sentiment_score": score, "overall_sentiment": overall}
