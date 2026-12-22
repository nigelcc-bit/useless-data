"""Verdict rule, first match wins (PREREG section 6)."""

LEDGER_VALUE = {"DESCRIPTIVE ONLY": "prior-only", "FRAGILE": "weak", "SUPPORTED": "supported",
                "OPPOSITE SIGN": "killed", "NOT RESOLVED": "inconclusive"}


def verdict(mode: str, b: float, p: float, bh: float, stable: bool) -> str:
    if mode not in ("CONFIRMATORY", "DESCRIPTIVE"):
        raise ValueError(mode)
    if mode == "DESCRIPTIVE":
        return "DESCRIPTIVE ONLY"
    sig = p <= 0.05 and bh <= 0.10
    if sig and not stable:
        return "FRAGILE"
    if sig and b > 0:
        return "SUPPORTED"
    if sig and b < 0:
        return "OPPOSITE SIGN"
    return "NOT RESOLVED"
