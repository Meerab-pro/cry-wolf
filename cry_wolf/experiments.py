"""
experiments.py - runs the model many times and collects the answers.
"""
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import settings
from cry_wolf import model

RESULTS = Path(__file__).resolve().parent.parent / "results"

LABELS = {
    "TRUST_LOST": "Trust lost per false alarm (d)",
    "TRUST_REGAINED": "Trust regained per correct warning",
    "TRUST_START": "Starting trust",
    "COST_ACT": "Cost of acting",
    "COST_FLOOD": "Cost of being unprotected",
    "FLOOD_AVERAGE": "How common floods are",
    "FORECAST_SPREAD": "How UNsure the forecast is",
}
FINE = [i / 200 for i in range(0, 61)]     # 0%, 0.5%, 1% ... 30%, used to find the best threshold


def summarise(changes, thresholds=None, simulations=None, events=None):
    """Run the model once for a set of changed numbers. Returns simple averages and ranges."""
    params = model.get_params(**changes)
    chances, floods = model.make_events(params, simulations, events)
    r = model.run_all_thresholds(chances, floods, params, thresholds)
    cost, i, n = r["cost"], model.best_index(r), len(r["cost"])
    mean = cost.mean(axis=0)

    # How sure are we which threshold is best? Pick histories at random (with repeats),
    # find the best threshold again, and do that 400 times.
    rng = np.random.default_rng(1)
    again = [r["thresholds"][np.argmin(cost[rng.integers(0, n, n)].mean(axis=0))] for _ in range(400)]
    close = r["thresholds"][mean <= mean[i] * 1.01]
    simple = params["COST_ACT"] / params["COST_FLOOD"]
    return {
        "changes": changes, "params": params, "thresholds": r["thresholds"],
        "mean": mean,
        "low": np.percentile(cost, 2.5, axis=0), "high": np.percentile(cost, 97.5, axis=0),
        "unprotected": model.share_unprotected(r),
        "trust": r["average_trust"].mean(axis=0),
        "warnings": r["warnings"].mean(axis=0), "false_alarms": r["false_alarms"].mean(axis=0),
        "never": params["COST_FLOOD"] * r["floods"].mean(),
        "i": i, "best": r["thresholds"][i], "best_cost": mean[i],
        "best_low": np.percentile(again, 2.5), "best_high": np.percentile(again, 97.5),
        "close_low": close.min(), "close_high": close.max(),
        "simple": simple,
    }


def compare_two(changes, first, second, simulations=None, events=None):
    """Average of (cost with first threshold - cost with second), on the same events."""
    params = model.get_params(**changes)
    chances, floods = model.make_events(params, simulations, events)
    cost = model.run_all_thresholds(chances, floods, params, [first, second])["cost"]
    gap = cost[:, 0] - cost[:, 1]
    return {"mean": gap.mean(), "error": 1.96 * gap.std(ddof=1) / len(gap) ** 0.5,
            "percent": 100 * gap.mean() / cost[:, 0].mean(), "wins": (gap > 0).mean()}


def _job(job):
    function, args, kwargs = job
    return globals()[function](*args, **kwargs)


def run_everything(survey_d=None):
    """All the experiments, shared over a few processor cores to save time."""
    jobs, names = [], []

    def add(name, function, *args, **kwargs):
        names.append(name)
        jobs.append((function, args, kwargs))

    add("main", "summarise", {})
    add("fixed_trust", "summarise", {"TRUST_LOST": 0, "TRUST_REGAINED": 0})
    for d in settings.TRUST_LOST_TRY:
        add(("d", d), "summarise", {"TRUST_LOST": d})
    many = settings.WHAT_IF_SIMULATIONS
    add(("fine", "main"), "summarise", {}, FINE, many)
    for name, pair in settings.WHAT_IF.items():
        for value in pair:
            add(("fine", name, value), "summarise", {name: value}, FINE, many)
    for d in (min(settings.TRUST_LOST_TRY), max(settings.TRUST_LOST_TRY)):
        add(("fine_d", d), "summarise", {"TRUST_LOST": d}, FINE, many)
    for events, sims in ((20, 40000), (100, 20000)):
        add(("events", events), "summarise", {}, FINE, sims, events)
    if survey_d is not None:
        add("survey", "summarise", {"TRUST_LOST": survey_d}, FINE, many)

    with ProcessPoolExecutor(max_workers=4) as pool:
        out = dict(zip(names, pool.map(_job, jobs)))

        # Is our advice better or worse than the simple rule when false alarms hardly matter?
        best, simple = out["main"]["best"], out["main"]["simple"]
        small_d = [0, 0.005, 0.01, 0.015, 0.02, 0.03, 0.05, 0.1, 0.2]
        gaps = pool.map(_job, [("compare_two", ({"TRUST_LOST": d}, simple, best), {}) for d in small_d])
        out["advice"] = dict(zip(small_d, gaps))
    out["gap"] = compare_two({}, simple, best)

    base = out[("fine", "main")]["best"]
    out["ranking"] = sorted(
        [{"name": name, "low_value": lo, "high_value": hi,
          "low": out[("fine", name, lo)], "high": out[("fine", name, hi)],
          "swing": abs(out[("fine", name, hi)]["best"] - out[("fine", name, lo)]["best"])}
         for name, (lo, hi) in settings.WHAT_IF.items()],
        key=lambda row: -row["swing"])
    out["fine_base"] = base
    return out


def trust_paths(threshold, params=None):
    """Trust after every event, for every history, at one threshold."""
    params = params or model.get_params()
    chances, floods = model.make_events(params)
    trust = np.full(len(chances), params["TRUST_START"])
    path = [trust]
    for e in range(chances.shape[1]):
        warned, flood = chances[:, e] >= threshold, floods[:, e]
        changed = np.where(flood, model.next_trust(trust, True, params), model.next_trust(trust, False, params))
        trust = np.where(warned, changed, trust)
        path.append(trust)
    return np.array(path).T        # one row per history


def save_tables(out):
    RESULTS.mkdir(exist_ok=True)
    with open(RESULTS / "thresholds.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["trust_lost_d", "threshold", "average_cost", "cost_low_95", "cost_high_95",
                    "share_unprotected", "average_trust", "warnings", "false_alarms"])
        for d in settings.TRUST_LOST_TRY:
            r = out[("d", d)]
            for k, t in enumerate(r["thresholds"]):
                w.writerow([d, t] + [round(float(r[c][k]), 4) for c in
                           ("mean", "low", "high", "unprotected", "trust", "warnings", "false_alarms")])
    with open(RESULTS / "what_matters.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["number", "low_value", "high_value", "best_threshold_at_low", "best_threshold_at_high",
                    "swing", "cost_at_low", "cost_at_high"])
        for row in out["ranking"]:
            w.writerow([row["name"], row["low_value"], row["high_value"], row["low"]["best"], row["high"]["best"],
                        round(row["swing"], 4), round(row["low"]["best_cost"], 1), round(row["high"]["best_cost"], 1)])
