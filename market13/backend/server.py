"""FastAPI server for Market13. Serves the dashboard and the live API."""
from __future__ import annotations
import asyncio
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse

from .orchestrator import Orchestrator
from .config import config

app = FastAPI(title="Market13", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

orch = Orchestrator()
FRONTEND = Path(__file__).resolve().parent.parent / "frontend" / "index.html"


@app.get("/api/health")
def health():
    return {"status": "ok", "llm": orch.llm.name, "data": orch.market.name}


@app.get("/api/snapshot")
async def snapshot():
    snap = await asyncio.to_thread(orch.run)
    return JSONResponse(snap)


@app.get("/api/ask")
async def ask(q: str = ""):
    if not q.strip():
        return JSONResponse({"answer": "Ask a question, e.g. 'Why is Bank Nifty moving today?'"})
    answer = await asyncio.to_thread(orch.ask, q)
    return JSONResponse({"answer": answer})


@app.get("/api/watchlist")
async def watchlist(symbols: str = ""):
    syms = [s for s in symbols.split(",") if s.strip()]
    if not syms:
        from .config import config as _c
        syms = _c.WATCHLIST_DEFAULT
    data = await asyncio.to_thread(orch.watchlist, syms)
    return JSONResponse(data)


@app.get("/")
def index():
    return FileResponse(str(FRONTEND))
