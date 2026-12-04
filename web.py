"""Local Bitcoin Script workspace: .venv/Scripts/python.exe web.py."""
import argparse
from pathlib import Path

from src.webapp import serve


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Lab 02 — ví và giao dịch P2PKH/P2SH trên localhost")
    parser.add_argument("--port", type=int, default=8501)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    args = parser.parse_args()
    serve(args.port, args.data_dir)
