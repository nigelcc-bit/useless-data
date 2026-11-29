"""Issued supply from the subsidy schedule: block h pays floor(50e8 / 2**(h // 210000)) sat."""
from __future__ import annotations


def cum_subsidy_sat(max_height: int) -> int:
    """Total subsidy of blocks 0..max_height inclusive (genesis included)."""
    total, h, era = 0, 0, 0
    while h <= max_height:
        reward = (50 * 10**8) >> era
        end = min((era + 1) * 210000 - 1, max_height)
        total += reward * (end - h + 1)
        h, era = end + 1, era + 1
    return total
