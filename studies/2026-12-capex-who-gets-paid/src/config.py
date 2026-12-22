"""Frozen design constants. Mirrors PREREG.md; change nothing here without a deviation."""
import sys
from pathlib import Path

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[1]
if str(ROOT) not in sys.path:      # core/ lives at the repository root
    sys.path.append(str(ROOT))
DATA, DOCS, OUT = STUDY / "data", STUDY / "docs", STUDY / "outputs"

REPORTERS = ("MSFT", "GOOGL", "AMZN", "META")
SAMPLE_START, SAMPLE_END = "2023-01-01", "2026-11-05"
CONTROLS = ("TXN", "ADI")
AI_BASKET = ("NVDA", "AVGO", "MRVL", "MU")
# outcome -> (long legs, short legs); each side is equal-weighted
OUTCOMES = {
    "CUS_MEM": (("AVGO", "MRVL"), ("MU",)),
    "CUS_GPU": (("AVGO", "MRVL"), ("NVDA",)),
    "GPU_MEM": (("NVDA",), ("MU",)),
}
AVGO_ONLY = (("AVGO",), ("MU",))
HYPOTHESES = {"H1": "CUS_MEM", "H2": "CUS_GPU", "H3": "GPU_MEM"}

WINDOW, GAP, MIN_DAYS = 120, 6, 100   # 120 trading days ending at T-6; >= 100 valid
GUARD_AFTER = 5                       # returns dated T..T+5 are locked in Stage 1
B, SEED = 9_999, 20261222
RW_MAX, P_MAX, P_STABLE, MIN_GROUP = 0.10, 0.05, 0.10, 8
MDE_LIMIT, N_SIM, POWER = 4.0, 2_000, 0.80
