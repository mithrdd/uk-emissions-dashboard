"""
Data acquisition: download raw source files into data/raw/.

Each file is cached on disk; re-running this script will skip files that
already exist unless --refresh is passed. This is what the dashboard's
build pipeline calls first; it can also be run standalone.

Run from project root:
    python -m src.acquire
    python -m src.acquire --refresh
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import requests

from src.config import SOURCES

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

USER_AGENT = (
    "uk-emissions-dashboard/0.1 (portfolio project; "
    "+https://github.com/<your-handle>/uk-emissions-dashboard)"
)


def download(url: str, destination: Path, refresh: bool = False) -> Path:
    """Download a URL to destination, skipping if already present."""
    if destination.exists() and not refresh:
        print(f"  cached  {destination.name}")
        return destination

    print(f"  fetch   {destination.name}")
    response = requests.get(
        url,
        headers={"User-Agent": USER_AGENT},
        timeout=60,
        stream=True,
    )
    response.raise_for_status()

    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("wb") as f:
        for chunk in response.iter_content(chunk_size=64 * 1024):
            f.write(chunk)

    size_kb = destination.stat().st_size / 1024
    print(f"          {size_kb:,.0f} KB")
    return destination


def acquire_all(refresh: bool = False) -> dict[str, Path]:
    """Download every configured source. Returns key -> local path mapping."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}

    for key, src in SOURCES.items():
        print(f"\n[{key}] {src['name']}")
        try:
            paths[key] = download(
                url=src["url"],
                destination=RAW_DIR / src["filename"],
                refresh=refresh,
            )
        except requests.HTTPError as exc:
            print(f"  ERROR   {exc}", file=sys.stderr)
            paths[key] = None  # type: ignore[assignment]
        except requests.RequestException as exc:
            print(f"  ERROR   {exc}", file=sys.stderr)
            paths[key] = None  # type: ignore[assignment]

    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="Re-download files even if cached locally.",
    )
    args = parser.parse_args()

    print("Acquiring raw data sources to", RAW_DIR)
    paths = acquire_all(refresh=args.refresh)
    print("\nDone.")
    for key, path in paths.items():
        status = "ok" if path else "FAILED"
        print(f"  {key:<25} {status}")


if __name__ == "__main__":
    main()
