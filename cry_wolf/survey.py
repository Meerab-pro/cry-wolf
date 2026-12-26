"""
survey.py - estimates d (trust lost per false alarm) from survey.csv.

The idea: if d is the share of trust lost per false alarm, then after k false alarms
the share of people who still act should be   T0 x (1 - d)^k
We try many values of T0 and d and keep the pair that fits the yes/no answers best.
"""
import csv
from pathlib import Path

import numpy as np

import settings

FILE = Path(__file__).resolve().parent.parent / "survey.csv"
COLUMNS = {"after_0": 0, "after_1": 1, "after_3": 3, "after_5": 5}
FALSE_ALARMS = np.array(list(COLUMNS.values()))
D_GRID = np.arange(0, 0.9001, 0.005)
T0_GRID = np.arange(0.01, 1.0, 0.01)


def read(file=FILE):
    """Returns a table of 1 (yes) and 0 (no): one row per person."""
    answers = []
    with open(file, newline="", encoding="utf-8-sig") as f:
        for line, row in enumerate(csv.DictReader(f), start=2):
            values = [(row.get(c) or "").strip().lower() for c in COLUMNS]
            if not any(values):
                continue                      # empty line
            if any(v not in ("yes", "no") for v in values):
                raise ValueError(f"survey.csv line {line}: every answer must be yes or no, but I found {values}")
            answers.append([1 if v == "yes" else 0 for v in values])
    return np.array(answers, dtype=int).reshape(-1, len(COLUMNS))


def fit(answers):
    """The T0 and d that make these answers most likely."""
    yes, n = answers.sum(axis=0), len(answers)
    chance = T0_GRID[:, None, None] * (1 - D_GRID[None, :, None]) ** FALSE_ALARMS
    score = (yes * np.log(chance) + (n - yes) * np.log(1 - chance)).sum(axis=2)
    i, j = np.unravel_index(np.argmax(score), score.shape)
    return float(T0_GRID[i]), float(D_GRID[j])


def estimate(answers):
    """None if there is not enough to go on. Otherwise d with a rough 95% range."""
    n = len(answers)
    if n < settings.SURVEY_MIN_PEOPLE or answers[:, 0].sum() == 0:
        return None      # too few people, or nobody trusted warnings to begin with
    t0, d = fit(answers)
    rng = np.random.default_rng(settings.RANDOM_SEED)
    # Re-pick PEOPLE (not single answers), because one person's four answers belong together.
    again = [fit(answers[rng.integers(0, n, n)])[1] for _ in range(300)]
    return {"people": n, "t0": t0, "d": d, "yes": answers.sum(axis=0).tolist(),
            "low": float(np.percentile(again, 2.5)), "high": float(np.percentile(again, 97.5))}
