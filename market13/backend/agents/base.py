"""Agent base. Each agent is a small unit that reads context and returns a slice."""
from __future__ import annotations


class Agent:
    name = "agent"

    def run(self, ctx: dict) -> dict:  # pragma: no cover - interface
        raise NotImplementedError
