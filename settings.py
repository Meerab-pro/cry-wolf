"""
settings.py - every number in the project lives here.

*** THESE NUMBERS ARE ASSUMPTIONS, NOT MEASUREMENTS. ***
We chose them so we could study the question. They do not describe a real city.
Change a number, save, and run:  python run_all.py
"""

# ---------- How floods and forecasts behave ----------
FLOOD_AVERAGE = 0.10       # ASSUMPTION: 10% of events become a flood, on average
FORECAST_SPREAD = 5.0      # ASSUMPTION: 0.5 + 4.5, so p comes from Beta(0.5, 4.5).
                           #   Smaller = chances nearer 0 or 1 = a MORE accurate forecast.
                           #   Bigger  = chances all near 10%  = a LESS accurate forecast.

# ---------- How trust behaves ----------
TRUST_START = 0.8          # ASSUMPTION: 80% of people act on the first warning
TRUST_REGAINED = 0.3       # ASSUMPTION: a correct warning wins back 30% of the missing trust
TRUST_LOST = 0.05          # ASSUMPTION: a false alarm loses 5% of trust. This is "d".
TRUST_LOST_TRY = [0, 0.02, 0.05, 0.1, 0.2]     # the values of d we compare

# ---------- Costs (per person, in made-up "cost points") ----------
COST_ACT = 5               # ASSUMPTION: cost of acting on a warning (leaving work, moving things)
COST_FLOOD = 100           # ASSUMPTION: cost of being unprotected in a flood

# ---------- How big the experiment is ----------
SIMULATIONS = 2000         # how many made-up histories (the task needs at least 500)
WHAT_IF_SIMULATIONS = 10000 # more histories here, because small differences need less luck
EVENTS = 400               # events in each history
THRESHOLDS = [i / 100 for i in range(0, 61)]   # try 0%, 1%, 2% ... 60%
RANDOM_SEED = 2026         # the same seed gives the same random events every time

# ---------- "What changes the answer": the low and high value for each number ----------
# To be fair, every number is HALVED and DOUBLED. (Starting trust stops at 1.0 = everyone.)
WHAT_IF = {
    "TRUST_LOST":      (0.025, 0.1),
    "TRUST_REGAINED":  (0.15, 0.6),
    "TRUST_START":     (0.4, 1.0),
    "COST_ACT":        (2.5, 10),
    "COST_FLOOD":      (50, 200),
    "FLOOD_AVERAGE":   (0.05, 0.20),
    "FORECAST_SPREAD": (2.5, 10),
}

# ---------- Survey ----------
SURVEY_MIN_PEOPLE = 5      # with fewer people than this we don't estimate d
