"""Entry point: .venv/bin/python research/synthetic_speech/run_pipeline.py <command>. See pipeline/cli.py."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pipeline.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
