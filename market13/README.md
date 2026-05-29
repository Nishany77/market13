# Market13 — Live Agentic Market Intelligence

A multi-agent system for the Indian market (NSE/BSE). It fetches **live** data,
runs a pipeline of specialised agents, and renders a professional dashboard with
commentary, a fear/greed gauge, a sector heatmap, top movers, live news with
sentiment, macro/flows, a Bull/Base/Bear forecast, and a risk desk.

> **No mock data.** Prices come live from Yahoo Finance via `yfinance` and news
> from public RSS feeds — **no API key required**. An optional LLM key upgrades
> the commentary and unlocks the live Q&A agent.

---

## 1. Quickstart (3 commands)

```bash
cd market13
pip install -r requirements.txt
python run.py
```

`run.py` starts the server and opens **http://127.0.0.1:8000** automatically.
Click **▶ Run Live Analysis**. That's it.

> Windows tip: run each command on its own line and press Enter before the next.

---

## 2. What you get

| Panel | Agent | Source |
|---|---|---|
| Ticker (Nifty, Sensex, Bank Nifty, IT, Midcap, VIX, breadth) | Pulse | yfinance |
| Sector heatmap (8 sectors) | Sector | yfinance |
| Top gainers / losers | Movers | yfinance |
| Flows & macro (USD/INR, Brent, Gold, Dow, Nasdaq) | Macro | yfinance |
| News & sentiment | News | RSS |
| Fear/greed mood, key levels, Bull/Base/Bear | Forecast | computed |
| Risk desk | Risk | computed |
| AI commentary | Commentary | offline writer or LLM |
| Ask Market13 (free-form) | Research | LLM only |

---

## 3. Architecture

```
                       run.py  ──►  FastAPI (backend/server.py)
                                         │
                                   Orchestrator
                                         │
   ┌─────────────────────────────────────────────────────────────┐
   │  Stage 1   one bulk yfinance download → quotes{}             │
   │  Stage 2   Pulse · Sector · Movers · Macro · News agents     │
   │  Stage 3   Forecast agent (mood/levels/scenarios) · Risk     │
   │  Stage 4   Commentary agent (offline writer | Anthropic)     │
   └─────────────────────────────────────────────────────────────┘
                                         │
                          /api/snapshot → frontend/index.html
```

Every agent is a small class behind an `Agent` base, and every external service
sits behind a provider. One bulk download keeps it fast; any single failed
ticker is skipped, so the run never crashes — it degrades.

```
market13/
├── run.py                  # launcher
├── requirements.txt
├── .env.example
├── backend/
│   ├── config.py           # tickers, sectors, settings
│   ├── orchestrator.py     # the conductor
│   ├── server.py           # FastAPI: /api/snapshot, /api/ask, /
│   ├── providers/          # market_data (yfinance), news (RSS), llm
│   └── agents/             # pulse, sector, movers, macro, news, forecast, risk
└── frontend/index.html     # single-file dashboard
```

---

## 4. Optional: smarter AI

The dashboard is fully functional without any key. To upgrade the commentary and
enable the **Ask Market13** research agent:

```bash
copy .env.example .env      # Windows  (use: cp on Mac/Linux)
```

Then put your key in `.env`:

```
ANTHROPIC_API_KEY=sk-ant-...
```

Restart `python run.py`. The commentary agent will now write a richer narrative,
and the Ask box will answer live questions with web search.

---

## 5. API

| Endpoint | Description |
|---|---|
| `GET /api/snapshot` | Runs the full live pipeline, returns JSON |
| `GET /api/ask?q=...` | Free-form research answer (needs LLM key) |
| `GET /api/health` | Status + active providers |

---

## 6. Troubleshooting

- **All panels show "—" / source says "degraded":** your network blocked Yahoo.
  Check your connection / firewall and click Refresh.
- **A few tickers missing:** Yahoo occasionally drops a symbol; the rest still load.
- **Port busy:** change `PORT` in `.env`.

---

## 7. Honest scope & disclaimer

This is a real, runnable system — not a brokerage product. Live figures can lag
the exchange by minutes; always verify against official NSE/BSE feeds. The
forecast and mood are transparent heuristics over live data, and all output is
**descriptive analysis, not investment advice.**

Roadmap ideas: WebSocket streaming, intraday charts, a watchlist, FII/DII
scraping, options/PCR via NSE, and a PDF "research note" export.
