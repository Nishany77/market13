"""FII / DII provisional flows from NSE's public endpoint.

NSE requires a browser-like session: hit the homepage first to obtain cookies,
then call the JSON API. This can break if NSE changes things, so every failure
degrades to {available: False} rather than raising.
"""
from __future__ import annotations

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/reports/fii-dii",
}


def _num(x):
    try:
        return round(float(str(x).replace(",", "").strip()), 2)
    except Exception:
        return None


class FlowsProvider:
    name = "NSE (live)"

    def fetch(self):
        import requests
        try:
            s = requests.Session()
            s.headers.update(HEADERS)
            s.get("https://www.nseindia.com", timeout=10)
            r = s.get("https://www.nseindia.com/api/fiidiiTradeReact", timeout=10)
            r.raise_for_status()
            rows = r.json()
        except Exception:
            return {"available": False}

        fii = dii = date = None
        try:
            for row in rows:
                cat = (row.get("category") or "").upper()
                net = _num(row.get("netValue"))
                date = row.get("date") or date
                if "FII" in cat or "FPI" in cat:
                    fii = net
                elif "DII" in cat:
                    dii = net
        except Exception:
            return {"available": False}

        if fii is None and dii is None:
            return {"available": False}
        return {"available": True, "fii_net": fii, "dii_net": dii, "date": date}
