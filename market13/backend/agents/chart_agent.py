"""Chart agent (intraday index series) and Flows agent (FII/DII)."""
from __future__ import annotations
from .base import Agent
from ..providers.flows import FlowsProvider
from ..config import config


class ChartAgent(Agent):
    name = "chart"

    def __init__(self, market):
        self.market = market

    def run(self, ctx):
        return {"intraday": self.market.fetch_intraday(config.CHART)}


class FlowsAgent(Agent):
    name = "flows"

    def __init__(self):
        self.provider = FlowsProvider()

    def run(self, ctx):
        return {"flows": self.provider.fetch()}
