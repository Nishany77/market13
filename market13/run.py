"""Market13 launcher — starts the server and opens the dashboard.

    python run.py
"""
import os
import threading
import webbrowser
import uvicorn

from backend.config import config


def _open():
    webbrowser.open(f"http://{config.HOST}:{config.PORT}/")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", config.PORT))

    print(f"\n  MARKET13  ·  http://0.0.0.0:{port}\n")

    threading.Timer(1.8, _open).start()

    uvicorn.run(
        "backend.server:app",
        host="0.0.0.0",
        port=port,
        reload=False
    )
