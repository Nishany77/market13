"""Risk agent: surfaces concrete, data-driven cautions for the session."""
from __future__ import annotations
from .base import Agent


class RiskAgent(Agent):
    name = "risk"

    def run(self, ctx):
        snap = ctx
        risks = []
        vix = snap.get("vix")
        br = snap.get("breadth", {})
        adv, dec = br.get("advances", 0), br.get("declines", 0)
        secs = snap.get("sectors", [])
        macro = snap.get("macro", {})

        if vix:
            if vix > 18:
                risks.append(f"Elevated India VIX ({vix}) signals higher intraday swings — size positions carefully.")
            elif vix < 12:
                risks.append(f"Very low India VIX ({vix}) can precede sharp volatility spikes — complacency risk.")
        if dec > adv:
            risks.append(f"Negative breadth ({adv} up / {dec} down) shows weak participation beneath the index.")
        if secs:
            weak = secs[-1]
            if weak["change_pct"] < -1:
                risks.append(f"{weak['name']} is the heaviest drag ({weak['change_pct']:+.2f}%) — watch for contagion.")
        usd = macro.get("USD/INR")
        if usd and usd.get("change_pct") and usd["change_pct"] > 0.3:
            risks.append(f"Rupee weakening ({usd['change_pct']:+.2f}% USD/INR) pressures import-heavy names.")
        crude = macro.get("Brent ($/bbl)")
        if crude and crude.get("change_pct") and crude["change_pct"] > 1.5:
            risks.append(f"Brent up {crude['change_pct']:+.2f}% — inflation/oil-marketing margin risk.")

        if not risks:
            risks.append("No outsized risk flags from current data — conditions look orderly, stay disciplined.")
        return {"risks": risks}
