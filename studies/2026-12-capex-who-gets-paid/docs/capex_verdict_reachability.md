# Verdict reachability (H1, simulated data)

Real event dates, `RAISE` vector, seasons and weights; season-blocked non-event residuals; 2000 simulations per row, through the real verdict function with all four stability checks. Written by `src/power.py`; no event-window return is used. H1 and H2 carry the effect and H3 is zero.

| Mode | True average effect (pts) and spread over raise dates | DESCRIPTIVE ONLY | FRAGILE | SUPPORTED | OPPOSITE SIGN | NOT RESOLVED |
|---|---|---|---|---|---|---|
| CONFIRMATORY | -8, even | 0.0% | 2.8% | 0.0% | 97.2% | 0.1% |
| CONFIRMATORY | 0 | 0.0% | 2.6% | 0.8% | 1.1% | 95.6% |
| CONFIRMATORY | +8, even | 0.0% | 2.2% | 97.7% | 0.0% | 0.1% |
| DESCRIPTIVE | +8, even | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| CONFIRMATORY | +3, even | 0.0% | 22.3% | 52.1% | 0.0% | 25.6% |
| CONFIRMATORY | +3, all on memory-clash dates | 0.0% | 38.4% | 37.1% | 0.0% | 24.6% |

Every verdict row reached at least once: **yes**.

## Pure year gap

Zero effect inside every calendar year. All 2024 to 2026 dates, raise and no-change alike, are shifted against 2023 by a constant sized so that the pooled `b` is +3 or -3. Any SUPPORTED or OPPOSITE SIGN here is a false positive. `CONFIRMATORY` rule.

| Pooled b (pts) | Year shift (pts) | Checks used | DESCRIPTIVE ONLY | FRAGILE | SUPPORTED | OPPOSITE SIGN | NOT RESOLVED | Wrong confirmatory verdicts |
|---|---|---|---|---|---|---|---|---|
| +3 | +4.82 | three | 0.0% | 0.8% | 41.6% | 0.0% | 57.6% | 41.6% |
| +3 | +4.82 | four | 0.0% | 37.9% | 4.5% | 0.0% | 57.6% | 4.5% |
| -3 | -4.82 | three | 0.0% | 0.5% | 0.0% | 41.3% | 58.1% | 41.3% |
| -3 | -4.82 | four | 0.0% | 37.1% | 0.0% | 4.8% | 58.1% | 4.8% |

Stop rule: with four checks, at most 10% of runs may be SUPPORTED or OPPOSITE SIGN. Largest share: **4.8%**, **within the rule**.
