"""Verdict rule, first match wins (PREREG section 6). p = raw bootstrap p, rw = Romano-Wolf p."""

from .config import P_MAX, RW_MAX

LEDGER_VALUE = {"DESCRIPTIVE ONLY": "prior-only", "FRAGILE": "weak", "SUPPORTED": "supported",
                "OPPOSITE SIGN": "killed", "NOT RESOLVED": "inconclusive"}


def verdict(mode: str, b: float, p: float, rw: float, stable: bool) -> str:
    if mode not in ("CONFIRMATORY", "DESCRIPTIVE"):
        raise ValueError(mode)
    if mode == "DESCRIPTIVE":
        return "DESCRIPTIVE ONLY"
    sig = p <= P_MAX and rw <= RW_MAX
    if sig and not stable:
        return "FRAGILE"
    if sig and b > 0:
        return "SUPPORTED"
    if sig and b < 0:
        return "OPPOSITE SIGN"
    return "NOT RESOLVED"
