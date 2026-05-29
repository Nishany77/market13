"""LLM layer.

Default = OfflineWriter: a deterministic, data-driven commentary generator that
needs no key and never hallucinates numbers. If ANTHROPIC_API_KEY is set, the
Anthropic client produces a richer narrative grounded in the same live data.
"""
from __future__ import annotations
import json


def _nifty(snap):
    for i in snap.get("indices", []):
        if i["name"] == "NIFTY 50":
            return i
    return None


class OfflineWriter:
    name = "offline (data-driven)"
    available = True

    def commentary(self, snap):
        n = _nifty(snap)
        br = snap.get("breadth", {})
        adv, dec = br.get("advances", 0), br.get("declines", 0)
        secs = snap.get("sectors", [])
        top = secs[0]["name"] if secs else "—"
        bot = secs[-1]["name"] if secs else "—"
        vix = snap.get("vix")
        sent = snap.get("news", {}).get("overall_sentiment", "neutral")

        if n is None:
            return ("Live index data is unavailable right now, so this is a degraded "
                    "snapshot. Re-run once your connection to the market feed is restored.")

        d = n["change_pct"] or 0
        tone = ("advances" if d > 0.25 else "slips" if d < -0.25 else "trades flat")
        breadth_word = "positive" if adv >= dec else "negative"
        vix_word = (f"India VIX near {vix} keeps volatility "
                    f"{'subdued' if (vix or 20) < 14 else 'elevated' if (vix or 20) > 18 else 'moderate'}. "
                    if vix else "")

        p1 = (f"NIFTY 50 {tone} {abs(d):.2f}% to {n['last']:,.0f} in the latest session. "
              f"Market breadth is {breadth_word} at {adv} advances against {dec} declines, "
              f"with {top} leading and {bot} lagging. {vix_word}").strip()

        p2 = (f"News flow reads {sent}. The setup points to a "
              f"{'constructive' if d > 0 and adv >= dec else 'cautious' if d < 0 else 'range-bound'} "
              f"bias for now; watch the key levels and the risk notes below before acting. "
              f"This is descriptive analysis, not investment advice.")
        return p1 + "\n\n" + p2

    def answer(self, question, snap):
        return ("Free-form Q&A needs an LLM key. Add ANTHROPIC_API_KEY to your .env to "
                "enable the live research agent. The dashboard's live panels work without it.")


class AnthropicWriter:
    name = "anthropic"

    def __init__(self, api_key, model):
        self.api_key, self.model = api_key, model

    @property
    def available(self):
        return bool(self.api_key)

    def _call(self, system, prompt, search=False):
        import requests
        body = {"model": self.model, "max_tokens": 700,
                "messages": [{"role": "user", "content": prompt}], "system": system}
        if search:
            body["tools"] = [{"type": "web_search_20250305", "name": "web_search"}]
        r = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={"x-api-key": self.api_key, "anthropic-version": "2023-06-01",
                     "content-type": "application/json"},
            data=json.dumps(body), timeout=60,
        )
        r.raise_for_status()
        data = r.json()
        return "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text").strip()

    def commentary(self, snap):
        compact = {k: snap[k] for k in ("indices", "breadth", "sectors", "movers", "vix", "news")
                   if k in snap}
        sys = ("You are the commentary agent of a live market terminal. Write a tight, "
               "professional 2-paragraph (~110 word) read of Indian equities from the data. "
               "Be analytical and descriptive. Never give investment advice. "
               "End with 'Not investment advice.'")
        try:
            return self._call(sys, "Live data:\n" + json.dumps(compact, default=str))
        except Exception:
            return OfflineWriter().commentary(snap)

    def answer(self, question, snap):
        sys = ("You are Market13, a sharp live equity-research analyst for Indian markets. "
               "Answer concisely using current data from web search. Describe and analyse; "
               "never advise. End with 'Not investment advice.'")
        try:
            return self._call(sys, question, search=True)
        except Exception as e:
            return f"Could not reach the research agent ({e})."


def make_llm(config):
    if config.ANTHROPIC_API_KEY:
        return AnthropicWriter(config.ANTHROPIC_API_KEY, config.ANTHROPIC_MODEL)
    return OfflineWriter()
