"""
model.py - the maths of the flood-warning model.

One event:
  1. The forecast gives a flood chance p.
  2. If p is at or above the threshold, the city sends a warning.
  3. A share T of people trust it and act. Acting costs COST_ACT each.
  4. If a flood comes, everyone who did not act costs COST_FLOOD each.
  5. Trust goes up after a correct warning and down after a false alarm.
"""
import numpy as np

import settings

NAMES = ["FLOOD_AVERAGE", "FORECAST_SPREAD", "TRUST_START", "TRUST_REGAINED",
         "TRUST_LOST", "COST_ACT", "COST_FLOOD"]


def get_params(**changes):
    """The model's numbers from settings.py, with any changes we want to try."""
    params = {name: getattr(settings, name) for name in NAMES}
    params.update(changes)
    return params


def next_trust(trust, flood, params):
    """Trust after a warning was sent."""
    if flood:
        return trust + params["TRUST_REGAINED"] * (1 - trust)   # correct warning
    return trust - params["TRUST_LOST"] * trust                 # false alarm


def run_one_history(chances, floods, threshold, params):
    """Simple version: one history, one event at a time. Easy to read and check by hand."""
    trust = params["TRUST_START"]
    rows = []
    for p, flood in zip(chances, floods):
        warned = p >= threshold
        acting = trust if warned else 0.0
        cost = acting * params["COST_ACT"]
        if flood:
            cost += (1 - acting) * params["COST_FLOOD"]
        trust_before = trust
        if warned:
            trust = next_trust(trust, flood, params)
        rows.append({"p": float(p), "flood": bool(flood), "warned": bool(warned),
                     "trust_before": trust_before, "cost": cost, "trust_after": trust})
    return rows


def beta_from_luck(luck, a, b, points=20001):
    """
    Turn even random numbers (0 to 1) into Beta(a, b) flood chances.

    How: build a table of "what share of chances are below p?", then read it backwards.
    We use x = p to the power a, because the Beta curve shoots up to infinity at p = 0
    when a is below 1, but in x it is a smooth curve that is easy to add up. Needs b >= 1.
    """
    if b < 1:
        raise ValueError("beta_from_luck needs b >= 1; choose a bigger FORECAST_SPREAD")
    x = np.linspace(0, 1, points)
    height = (1 - x ** (1 / a)) ** (b - 1)
    share_below = np.concatenate([[0], np.cumsum((height[1:] + height[:-1]) / 2)])
    share_below /= share_below[-1]
    return np.interp(luck, share_below, x) ** (1 / a)


def make_events(params, simulations=None, events=None, seed=None):
    """Random flood chances, and whether each flood happens. Shape: (simulations, events)."""
    rng = np.random.default_rng(settings.RANDOM_SEED if seed is None else seed)
    shape = (simulations or settings.SIMULATIONS, events or settings.EVENTS)
    luck_chance, luck_flood = rng.random(shape), rng.random(shape)
    a = params["FLOOD_AVERAGE"] * params["FORECAST_SPREAD"]          # 0.5
    b = (1 - params["FLOOD_AVERAGE"]) * params["FORECAST_SPREAD"]    # 4.5
    chances = beta_from_luck(luck_chance, a, b)
    floods = luck_flood < chances           # the flood happens with chance p
    return chances, floods


def run_all_thresholds(chances, floods, params, thresholds=None):
    """
    Fast version: every history and every threshold at once.
    Every threshold sees the SAME events, so the comparison is fair.
    """
    thresholds = np.array(settings.THRESHOLDS if thresholds is None else thresholds, float)
    sims, events = chances.shape
    trust = np.full((sims, len(thresholds)), float(params["TRUST_START"]))
    cost = np.zeros_like(trust)
    unprotected = np.zeros_like(trust)
    warnings = np.zeros_like(trust)
    false_alarms = np.zeros_like(trust)
    trust_sum = np.zeros_like(trust)
    for e in range(events):
        warned = chances[:, e, None] >= thresholds
        flood = floods[:, e, None]
        acting = np.where(warned, trust, 0.0)
        cost += acting * params["COST_ACT"] + flood * (1 - acting) * params["COST_FLOOD"]
        unprotected += flood * (1 - acting)
        warnings += warned
        false_alarms += warned & ~flood
        up = trust + params["TRUST_REGAINED"] * (1 - trust)
        down = trust - params["TRUST_LOST"] * trust
        trust = np.where(warned, np.where(flood, up, down), trust)
        trust_sum += trust
    return {
        "thresholds": thresholds,
        "cost": cost,                       # total cost per person, one row per history
        "unprotected": unprotected,         # floods x share unprotected, added up
        "floods": floods.sum(axis=1),
        "warnings": warnings,
        "false_alarms": false_alarms,
        "average_trust": trust_sum / events,
    }


def best_index(result):
    """Which threshold has the lowest average total cost?"""
    return int(np.argmin(result["cost"].mean(axis=0)))


def share_unprotected(result):
    """Of all people caught in floods, the share who were unprotected (per threshold)."""
    return result["unprotected"].sum(axis=0) / result["floods"].sum()
