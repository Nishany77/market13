"""Data agents: thin, named units over the live quotes dict + news feed."""
from __future__ import annotations
from .base import Agent
from ..providers.market_data import MarketDataProvider
from ..providers.news import NewsProvider
from ..config import config


class PulseAgent(Agent):
    name = "pulse"

    def run(self, ctx):
        q = ctx["quotes"]
        vix_q = q.get(config.VIX)
        return {
            "indices": MarketDataProvider.indices(q, config.INDICES),
            "vix": vix_q["last"] if vix_q else None,
            "breadth": MarketDataProvider.breadth(q, config.NIFTY50),
        }


class SectorAgent(Agent):
    name = "sector"

    def run(self, ctx):
        return {"sectors": MarketDataProvider.sectors(ctx["quotes"], config.SECTORS)}


class MoversAgent(Agent):
    name = "movers"

    def run(self, ctx):
        return {"movers": MarketDataProvider.movers(ctx["quotes"], config.NIFTY50)}


class MacroAgent(Agent):
    name = "macro"

    def run(self, ctx):
        return {"macro": MarketDataProvider.macro(ctx["quotes"], config.MACRO)}


class NewsAgent(Agent):
    name = "news"

    def __init__(self):
        self.provider = NewsProvider()

    def run(self, ctx):
        return {"news": self.provider.fetch(config.NEWS_FEEDS)}
