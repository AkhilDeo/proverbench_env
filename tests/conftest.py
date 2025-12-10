import sys
from pathlib import Path


# Ensure the environment package (src/ProverBench) is importable in tests
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"

for path in (ROOT, SRC):
    path_str = str(path)
    if path_str not in sys.path:
        sys.path.insert(0, path_str)