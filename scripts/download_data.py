"""Download fund NAVs, Nifty indices and the risk-free proxy into data/.

    python scripts/download_data.py

Sources are free and public (AMFI via mfapi.in, Yahoo Finance, FRED). Nothing is
redistributed with the repository; this script rebuilds the inputs locally.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mfportfolio.data import download_all  # noqa: E402

if __name__ == "__main__":
    download_all()
    print("Saved to data/")
