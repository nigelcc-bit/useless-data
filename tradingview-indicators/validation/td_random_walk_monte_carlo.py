"""How often does a random walk print a DeMark buy 9, and what follows? (toolkit section 3, 23 Oct 2026)
Result: ~3.59 buy 9s/yr with no drift (naive 0.5^9 says 0.49); forward returns after a 9 equal drift.
"""
import numpy as np
rng = np.random.default_rng(0)

def setups(c):
    n = len(c); cnt = 0; ev = []
    for t in range(5, n):
        if c[t] < c[t-4]:
            if cnt == 0 and not (c[t-1] > c[t-5]):
                continue  # requires price flip to start
            cnt += 1
            if cnt == 9:
                ev.append(t); cnt = 0
        else:
            cnt = 0
    return ev

N = 252 * 400
for mu, sig, lab in [(0, 0.012, 'no drift'), (0.0005, 0.012, '+12.6%/yr drift')]:
    r = rng.normal(mu, sig, N); c = np.exp(np.cumsum(r))
    ev = setups(c)
    print(lab, 'buy 9s per year:', round(len(ev)/400, 2), 'naive 0.5^9 implies', round(252*0.5**9, 2))
    ev = np.array([e for e in ev if e + 10 < N])
    fwd = np.log(c[ev+5] / c[ev])
    print('  mean 5d fwd after 9:', round(fwd.mean()*1e4, 1), 'bp vs drift', round(mu*5*1e4, 1), 'bp')
