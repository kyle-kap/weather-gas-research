"""Rebuild the studies from frozen data and run their tests."""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STUDIES = {
    "baseline": ["study", "validation", "timing", "figures", "test_study"],
    "reversals": ["reversal", "legs", "exhibit", "test_reversal"],
    "revisions": ["study", "audit", "exhibit", "test_revision"],
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tests-only", action="store_true", help="Skip rebuilding results")
    args = parser.parse_args()
    # Each study has its own local imports, including two modules named study.
    for folder, scripts in STUDIES.items():
        for script in scripts:
            if args.tests_only and not script.startswith("test_"):
                continue
            path = Path(folder) / f"{script}.py"
            print(f"Running {path}", flush=True)
            subprocess.run([sys.executable, str(path)], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
