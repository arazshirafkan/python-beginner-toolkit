"""Compatibility launcher for the original python main.py command."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from python_toolkit.cli.app import main
if __name__ == "__main__":
    raise SystemExit(main())
