"""
checks.py - tests that the code does what the maths says. If one fails, run_all.py stops.
"""
import numpy as np

import settings
from cry_wolf import model, survey

# Fixed numbers for the hand check, so it still works if you change settings.py
HAND = dict(TRUST_START=0.8, TRUST_REGAINED=0.3, TRUST_LOST=0.05, COST_ACT=5, COST_FLOOD=100)
HAND_THRESHOLD = 0.10
HAND_EVENTS = [(0.30, True), (0.20, False), (0.04, True)]       # (flood chance, did it flood?)
# Worked out with pencil and paper (the steps are written in report.md):
HAND_COSTS = [24.0, 4.3, 100.0]
HAND_TRUST = [0.86, 0.817, 0.817]


def run():
    lines = []

    def check(name, ok, detail):
        lines.append(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")

    # 1. Three events by hand
    params = model.get_params(**HAND)
    chances = np.array([p for p, _ in HAND_EVENTS])
    floods = np.array([f for _, f in HAND_EVENTS])
    rows = model.run_one_history(chances, floods, HAND_THRESHOLD, params)
    costs, trust = [r["cost"] for r in rows], [r["trust_after"] for r in rows]
    check("3 events by hand", np.allclose(costs, HAND_COSTS) and np.allclose(trust, HAND_TRUST),
          f"costs {[round(c, 3) for c in costs]}, trust {[round(t, 3) for t in trust]}, total {sum(costs):.1f}")

    # 2. The fast version must agree with the simple, easy-to-read version
    p0 = model.get_params()
    chances, floods = model.make_events(p0, simulations=5, events=200)
    fast = model.run_all_thresholds(chances, floods, p0, [0.0, 0.05, 0.1, 0.3])["cost"]
    slow = [[sum(r["cost"] for r in model.run_one_history(chances[s], floods[s], t, p0))
             for t in (0.0, 0.05, 0.1, 0.3)] for s in range(5)]
    check("fast code = simple code", np.allclose(fast, slow), "20 histories give the same cost both ways")

    # 3. If trust never changes, the best threshold must be cost of acting / cost of flood
    fixed = model.get_params(TRUST_LOST=0, TRUST_REGAINED=0)
    want = fixed["COST_ACT"] / fixed["COST_FLOOD"]
    chances, floods = model.make_events(fixed)
    r = model.run_all_thresholds(chances, floods, fixed)
    got = r["thresholds"][model.best_index(r)]
    check("fixed trust, simulation", abs(got - want) <= 0.0101, f"best threshold {got:.0%}, theory says {want:.1%}")

    # 4. The same, without flood luck: use the expected cost of each event (chance x cost)
    grid = np.round(np.arange(0, 0.3001, 0.001), 3)
    p = np.sort(chances.ravel())
    extra = fixed["TRUST_START"] * (fixed["COST_ACT"] - fixed["COST_FLOOD"] * p)   # warning minus no warning
    add_up = np.concatenate([np.cumsum(extra[::-1])[::-1], [0]])
    totals = add_up[np.searchsorted(p, grid, side="left")]
    got = grid[np.argmin(totals)]
    check("fixed trust, no flood luck", abs(got - want) <= 0.00101, f"best threshold {got:.1%}, theory says {want:.1%}")

    # 5. The flood chances really follow the Beta distribution
    a = p0["FLOOD_AVERAGE"] * p0["FORECAST_SPREAD"]
    b = (1 - p0["FLOOD_AVERAGE"]) * p0["FORECAST_SPREAD"]
    ours = model.beta_from_luck(np.random.default_rng(5).random(400000), a, b)
    numpys = np.random.default_rng(6).beta(a, b, 400000)
    cuts = [0.01, 0.05, 0.1, 0.3]
    worst = max(abs((ours >= c).mean() - (numpys >= c).mean()) for c in cuts)
    check("flood chances are Beta", abs(ours.mean() - a / (a + b)) < 0.001 and worst < 0.005,
          f"average {ours.mean():.3f} (theory {a / (a + b):.3f}); biggest gap to numpy's own Beta {worst:.4f}")

    # 6. Can the survey maths find a d that we hid? (Computer-made TEST answers. Never saved to survey.csv.)
    rng = np.random.default_rng(7)
    test = (rng.random((4000, 4)) < 0.8 * (1 - 0.15) ** survey.FALSE_ALARMS).astype(int)
    found = survey.fit(test)[1]
    check("survey maths finds a hidden d", abs(found - 0.15) < 0.02, f"hid 0.15, found {found:.3f} (made-up test data)")
    return lines, all(line.startswith("PASS") for line in lines)
