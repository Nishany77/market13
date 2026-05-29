"""Forecast agent: a data-driven fear/greed gauge, key levels and Bull/Base/Bear
scenarios. Deterministic and grounded in the live snapshot (no randomness)."""
from __future__ import annotations
import math
from .base import Agent


def _clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


class ForecastAgent(Agent):
    name = "forecast"

    def run(self, ctx):
        snap = ctx
        nifty = next((i for i in snap.get("indices", []) if i["name"] == "NIFTY 50"), None)
        br = snap.get("breadth", {})
        adv, dec = br.get("advances", 0), br.get("declines", 0)
        total = adv + dec
        vix = snap.get("vix")

        breadth_ratio = (adv / total) if total else 0.5
        trend = (nifty["change_pct"] if nifty and nifty["change_pct"] is not None else 0.0)
        trend_score = _clamp((trend + 1.5) / 3.0)
        vix_score = _clamp((20 - (vix if vix else 18)) / 15.0)

        mood = round(100 * (0.4 * breadth_ratio + 0.3 * trend_score + 0.3 * vix_score))
        label = ("Extreme Fear" if mood < 25 else "Fear" if mood < 45
                 else "Neutral" if mood <= 55 else "Greed" if mood <= 75 else "Extreme Greed")

        levels = {}
        scenarios = []
        if nifty:
            last = nifty["last"]
            support = int(math.floor((last * 0.992) / 50) * 50)
            resistance = int(math.ceil((last * 1.008) / 50) * 50)
            levels = {"support": support, "resistance": resistance}
            tilt = (mood - 50) / 50.0  # -1..1
            bull = max(8, round(33 + tilt * 18))
            bear = max(8, round(33 - tilt * 18))
            base = 100 - bull - bear
            scenarios = [
                {"name": "Bullish", "prob": bull,
                 "trigger": f"Sustained move above {resistance:,}",
                 "target": f"{int(resistance * 1.01):,} zone"},
                {"name": "Base", "prob": base,
                 "trigger": f"Range between {support:,} and {resistance:,}",
                 "target": "Consolidation, stock-specific action"},
                {"name": "Bearish", "prob": bear,
                 "trigger": f"Breakdown below {support:,}",
                 "target": f"{int(support * 0.99):,} zone"},
            ]

        return {"forecast": {"mood": mood, "mood_label": label,
                             "key_levels": levels, "scenarios": scenarios}}
