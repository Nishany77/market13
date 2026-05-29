"""Orchestrator — the conductor of the live agent pipeline.

Stage 1  fetch live quotes (one bulk yfinance call)
Stage 2  data agents: pulse, sector, movers, macro, news
Stage 3  forecast + risk agents reason over the assembled snapshot
Stage 4  commentary agent writes the human-readable read (offline or LLM)
"""
from __future__ import annotations
from datetime import datetime
from zoneinfo import ZoneInfo

from .config import config
from .providers.market_data import MarketDataProvider
from .providers.llm import make_llm
from .agents.data_agents import PulseAgent, SectorAgent, MoversAgent, MacroAgent, NewsAgent
from .agents.forecast_agent import ForecastAgent
from .agents.risk_agent import RiskAgent
from .agents.chart_agent import ChartAgent, FlowsAgent

IST = ZoneInfo("Asia/Kolkata")


def _market_status(now=None):
    now = now or datetime.now(IST)
    if now.weekday() >= 5:
        return "closed (weekend)"
    t = now.hour * 60 + now.minute
    if t < 9 * 60:
        return "pre-open"
    if t < 9 * 60 + 15:
        return "pre-open"
    if t <= 15 * 60 + 30:
        return "open"
    return "post-close"


class Orchestrator:
    def __init__(self):
        self.market = MarketDataProvider()
        self.llm = make_llm(config)
        self.data_agents = [PulseAgent(), SectorAgent(), MoversAgent(), MacroAgent(), NewsAgent()]
        self.chart = ChartAgent(self.market)
        self.flows = FlowsAgent()
        self.forecast = ForecastAgent()
        self.risk = RiskAgent()

    def _all_symbols(self):
        syms = list(config.INDICES.values()) + [config.VIX] + list(config.MACRO.values())
        for members in config.SECTORS.values():
            syms += members
        syms += config.NIFTY50
        return list(dict.fromkeys(syms))

    def run(self):
        now = datetime.now(IST)
        quotes = self.market.fetch_quotes(self._all_symbols())
        got = sum(1 for v in quotes.values() if v)
        degraded = got < 5

        snap = {"as_of": now.strftime("%d %b %Y, %I:%M %p IST"),
                "market_status": _market_status(now),
                "data_source": "degraded — check connection" if degraded else self.market.name,
                "llm": self.llm.name}

        ctx = {"quotes": quotes}
        for agent in self.data_agents:
            try:
                snap.update(agent.run(ctx))
            except Exception as e:
                snap.setdefault("errors", []).append(f"{agent.name}: {e}")
            ctx.update(snap)

        for agent in (self.forecast, self.risk):
            try:
                snap.update(agent.run(snap))
            except Exception as e:
                snap.setdefault("errors", []).append(f"{agent.name}: {e}")

        # intraday chart + FII/DII flows (independent, best-effort)
        for agent in (self.chart, self.flows):
            try:
                snap.update(agent.run({"quotes": quotes}))
            except Exception as e:
                snap.setdefault("errors", []).append(f"{agent.name}: {e}")

        try:
            snap["commentary"] = self.llm.commentary(snap)
        except Exception as e:
            snap["commentary"] = f"Commentary unavailable ({e})."

        return snap

    def ask(self, question):
        return self.llm.answer(question, {})

    def watchlist(self, symbols):
        return {"watchlist": self.market.fetch_watchlist(symbols)}
