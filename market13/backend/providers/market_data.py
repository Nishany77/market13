"""Live market-data provider (Yahoo Finance via yfinance).

Single bulk download, then derive indices / sectors / movers / breadth / macro.
Every symbol is fetched best-effort: a failure on one never breaks the run.
"""
from __future__ import annotations
import logging
import statistics

# Keep the console clean: yfinance logs a line per transiently-failed ticker.
for _n in ("yfinance", "urllib3", "peewee"):
    logging.getLogger(_n).setLevel(logging.CRITICAL)


def _pct(last, prev):
    if not prev or last is None:
        return None
    return round((last - prev) / prev * 100, 2)


class MarketDataProvider:
    name = "yfinance (live)"

    def fetch_quotes(self, symbols):
        """Return {symbol: {last, prev, change, change_pct}} or {symbol: None}."""
        import yfinance as yf
        symbols = list(dict.fromkeys(symbols))  # de-dupe, keep order
        out = {s: None for s in symbols}
        if not symbols:
            return out
        try:
            data = yf.download(
                symbols, period="5d", interval="1d", group_by="ticker",
                auto_adjust=False, progress=False, threads=True,
            )
        except Exception:
            return out

        multi = len(symbols) > 1
        for s in symbols:
            try:
                df = data[s] if multi else data
                closes = df["Close"].dropna()
                if len(closes) >= 2:
                    last, prev = float(closes.iloc[-1]), float(closes.iloc[-2])
                elif len(closes) == 1:
                    last = prev = float(closes.iloc[-1])
                else:
                    continue
                out[s] = {
                    "last": round(last, 2), "prev": round(prev, 2),
                    "change": round(last - prev, 2), "change_pct": _pct(last, prev),
                }
            except Exception:
                continue
        return out

    # ---- derived views (pure functions over a quotes dict) ----
    @staticmethod
    def indices(quotes, mapping):
        rows = []
        for name, sym in mapping.items():
            q = quotes.get(sym)
            if q:
                rows.append({"name": name, "last": q["last"],
                             "change": q["change"], "change_pct": q["change_pct"]})
        return rows

    @staticmethod
    def sectors(quotes, sector_map):
        rows = []
        for name, members in sector_map.items():
            vals = [quotes[m]["change_pct"] for m in members
                    if quotes.get(m) and quotes[m]["change_pct"] is not None]
            if vals:
                rows.append({"name": name, "change_pct": round(statistics.mean(vals), 2)})
        rows.sort(key=lambda r: r["change_pct"], reverse=True)
        return rows

    @staticmethod
    def movers(quotes, universe, n=4):
        rows = [{"t": s.replace(".NS", ""), "pct": quotes[s]["change_pct"]}
                for s in universe
                if quotes.get(s) and quotes[s]["change_pct"] is not None]
        rows.sort(key=lambda r: r["pct"], reverse=True)
        return {"gainers": rows[:n], "losers": list(reversed(rows[-n:]))}

    @staticmethod
    def breadth(quotes, universe):
        adv = dec = 0
        for s in universe:
            q = quotes.get(s)
            if not q or q["change_pct"] is None:
                continue
            if q["change_pct"] > 0:
                adv += 1
            elif q["change_pct"] < 0:
                dec += 1
        return {"advances": adv, "declines": dec}

    @staticmethod
    def macro(quotes, macro_map):
        rows = {}
        for name, sym in macro_map.items():
            q = quotes.get(sym)
            rows[name] = {"last": q["last"], "change_pct": q["change_pct"]} if q else None
        return rows

    def fetch_intraday(self, mapping):
        """Return {name: {points:[{t,c}], change_pct}} for a name->symbol map."""
        import yfinance as yf
        symbols = list(mapping.values())
        out = {}
        try:
            data = yf.download(symbols, period="1d", interval="5m", group_by="ticker",
                               auto_adjust=False, progress=False, threads=True)
            if data is None or data.empty:
                data = yf.download(symbols, period="5d", interval="15m", group_by="ticker",
                                   auto_adjust=False, progress=False, threads=True)
        except Exception:
            return out

        multi = len(symbols) > 1
        for name, sym in mapping.items():
            try:
                df = (data[sym] if multi else data).dropna(subset=["Close"])
                if df.empty:
                    continue
                # keep only the most recent session
                last_day = df.index[-1].date()
                df = df[df.index.map(lambda x: x.date() == last_day)]
                if df.empty:
                    continue
                pts = [{"t": ts.strftime("%H:%M"), "c": round(float(c), 2)}
                       for ts, c in zip(df.index, df["Close"])]
                first, last = pts[0]["c"], pts[-1]["c"]
                out[name] = {"points": pts,
                             "change_pct": round((last - first) / first * 100, 2) if first else None}
            except Exception:
                continue
        return out

    @staticmethod
    def normalize(sym):
        """RELIANCE -> RELIANCE.NS; leave indices (^), fx/futures (=) untouched."""
        s = sym.strip().upper()
        if not s:
            return s
        if s.startswith("^") or "=" in s or "." in s:
            return s
        return s + ".NS"

    def fetch_watchlist(self, raw_symbols):
        mapping = {self.normalize(s): s.strip().upper() for s in raw_symbols if s.strip()}
        quotes = self.fetch_quotes(list(mapping.keys()))
        rows = []
        for ysym, label in mapping.items():
            q = quotes.get(ysym)
            rows.append({"symbol": label,
                         "last": q["last"] if q else None,
                         "change": q["change"] if q else None,
                         "change_pct": q["change_pct"] if q else None})
        return rows
