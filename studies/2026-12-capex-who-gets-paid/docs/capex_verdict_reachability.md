# Verdict reachability (H1, simulated data)

Real event dates, `RAISE` vector, seasons and weights; season-blocked non-event residuals; 400 simulations per row. Written by `src/power.py`; no event-window return is used. In the +8 and -8 rows H1 and H2 carry the effect and H3 is zero.

| Mode | True average effect (pts) | How it is spread over raise dates | DESCRIPTIVE ONLY | FRAGILE | SUPPORTED | OPPOSITE SIGN | NOT RESOLVED |
|---|---|---|---|---|---|---|---|
| CONFIRMATORY | -8 | even | 0.0% | 0.0% | 0.0% | 99.8% | 0.2% |
| CONFIRMATORY | +0 | even | 0.0% | 0.0% | 1.5% | 2.8% | 95.8% |
| CONFIRMATORY | +8 | even | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% |
| DESCRIPTIVE | +8 | even | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| CONFIRMATORY | +3 | even | 0.0% | 0.5% | 71.8% | 0.0% | 27.8% |
| CONFIRMATORY | +3 | all on memory-clash dates | 0.0% | 29.0% | 45.2% | 0.0% | 25.8% |

Every verdict row reached at least once: **yes**.
