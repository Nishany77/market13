"""Market13 launcher — starts the server and opens the dashboard.

    python run.py
"""
import threading
import webbrowser

import uvicorn

from backend.config import config


def _open():
    webbrowser.open(f"http://{config.HOST}:{config.PORT}/")


if __name__ == "__main__":
    print(f"\n  MARKET13  ·  http://{config.HOST}:{config.PORT}\n")
    threading.Timer(1.8, _open).start()
    uvicorn.run("backend.server:app", host=config.HOST, port=config.PORT, reload=False)
