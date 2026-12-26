"""
report.py - fills the numbers into report.md and explain-to-me.md.

The words live in templates/. A mark like {{best}} is replaced by a number from the
newest run, so the documents can't show old numbers.
"""
import re
from pathlib import Path

import settings
from cry_wolf import charts, experiments, survey

ROOT = Path(__file__).resolve().parent.parent

# The sentences in templates/ were written for these settings.
WRITTEN_FOR = dict(FLOOD_AVERAGE=0.10, FORECAST_SPREAD=5.0, TRUST_START=0.8, TRUST_REGAINED=0.3,
                   TRUST_LOST=0.05, COST_ACT=5, COST_FLOOD=100, EVENTS=400)


def pct(x, digits=0):
    return f"{100 * x:.{digits}f}%"


def pct1(x):
    """9.5% stays 9.5%, 10.0% becomes 10%"""
    return f"{100 * x:.1f}".replace(".0", "") + "%"


def survey_text(answers, estimate, out):
    n = len(answers)
    if estimate is None and n >= settings.SURVEY_MIN_PEOPLE:
        return (f"We asked **{n} people**, a small survey. Nobody said they would act even after 0 false alarms, "
                "so we can't measure trust being lost and give no estimate of d.")
    if estimate is None:
        return (f"`survey.csv` has answers from **{n} people** so far. We need at least "
                f"{settings.SURVEY_MIN_PEOPLE} before we estimate d, so **no survey result is reported yet** "
                f"and d = {settings.TRUST_LOST} is still only an assumption. When answers are typed in and "
                "`python run_all.py` is run again, the estimate appears here. Even then the survey will be small.")
    r, yes = out["survey"], estimate["yes"]
    table = "\n".join(f"| {k} | {y} of {n} | {pct(y / n)} | {pct(estimate['t0'] * (1 - estimate['d']) ** k)} |"
                      for k, y in zip(survey.FALSE_ALARMS, yes))
    return f"""We asked **{n} people** (anonymous): "After 0, 1, 3 and 5 false alarms, would you still act on a flood warning?"

| False alarms | Said yes | Share | Our fitted curve |
|---|---|---|---|
{table}

If each false alarm removes a share d of trust, then after k false alarms the share still acting is T0 x (1 - d)^k. The values that fit best are T0 = {estimate['t0']:.2f} and **d = {estimate['d']:.3f}** (rough 95% range {estimate['low']:.3f} to {estimate['high']:.3f}). With that d the model's best threshold is **{pct1(r['best'])}**.

**This is a small survey.** The people were not picked at random, and they said what they *would* do, which may differ from what they really do. We use it as a hint, not as proof."""


def values(out, ends, answers, estimate):
    m, fine = out["main"], out[("fine", "main")]
    i, s = m["i"], int(abs(m["thresholds"] - m["simple"]).argmin())
    d0, d_max = out[("fine_d", min(settings.TRUST_LOST_TRY))], out[("fine_d", max(settings.TRUST_LOST_TRY))]
    rank = out["ranking"]
    swing = {r["name"]: r["swing"] for r in rank}

    d_table = "\n".join(
        f"| {d} | {pct(r['best'])} | {pct(r['close_low'])} to {pct(r['close_high'])} | {r['best_cost']:,.0f} | "
        f"{r['low'][r['i']]:,.0f} to {r['high'][r['i']]:,.0f} | {pct(r['unprotected'][r['i']])} |"
        for d in settings.TRUST_LOST_TRY for r in [out[("d", d)]])
    pick = sorted({2, s, i, 20, 30})
    t_table = "\n".join(
        f"| {pct(m['thresholds'][k])}{' (simple rule)' if k == s else ' (cheapest)' if k == i else ''} | {m['mean'][k]:,.0f} | "
        f"{m['low'][k]:,.0f} to {m['high'][k]:,.0f} | {pct(m['unprotected'][k])} | {pct(m['trust'][k])} | {m['false_alarms'][k]:.0f} |"
        for k in pick)
    m_table = "\n".join(
        f"| {experiments.LABELS[r['name']]} | {r['low_value']:g} / {r['high_value']:g} | {pct1(r['low']['best'])} | "
        f"{pct1(r['high']['best'])} | {100 * r['swing']:.1f} points |" for r in rank)
    a_table = "\n".join(
        f"| {d} | {abs(g['percent']):.0f}% {'cheaper' if g['mean'] > 0 else 'dearer'} ({abs(g['mean']):.0f} ± {g['error']:.0f} points) | "
        f"{'about the same' if abs(g['mean']) <= g['error'] else 'yes' if g['mean'] > 0 else '**no**'} |"
        for d, g in out["advice"].items() if d in (0, 0.01, 0.02, 0.03, 0.05))
    stops = [d for d, g in out["advice"].items() if g["mean"] < -g["error"]]

    changed = [k for k, v in WRITTEN_FOR.items() if getattr(settings, k) != v]
    notice = ("" if not changed else
              f"> **Careful:** {', '.join(changed)} changed in settings.py. The numbers and tables below are new, "
              "but the sentences were written for the original settings. Read them again and fix what no longer fits.\n\n")
    return {
        "notice": notice, "sims": f"{settings.SIMULATIONS:,}", "events": settings.EVENTS, "n_thresholds": len(m["thresholds"]),
        "best": pct(m["best"]), "best_fine": pct1(fine["best"]), "simple": pct(m["simple"]),
        "best_low": pct1(fine["best_low"]), "best_high": pct1(fine["best_high"]),
        "close_low": pct(m["close_low"]), "close_high": pct(m["close_high"]),
        "cost": f"{m['best_cost']:,.0f}", "cost_low": f"{m['low'][i]:,.0f}", "cost_high": f"{m['high'][i]:,.0f}",
        "cost_simple": f"{m['mean'][s]:,.0f}", "never": f"{m['never']:,.0f}",
        "saving": f"{out['gap']['mean']:.0f}", "saving_error": f"{out['gap']['error']:.0f}",
        "saving_pct": f"{out['gap']['percent']:.0f}%", "wins": pct(out["gap"]["wins"]),
        "unprot": pct(m["unprotected"][i]), "unprot_simple": pct(m["unprotected"][s]),
        "trust": pct(m["trust"][i]), "trust_simple": pct(m["trust"][s]),
        "warn": f"{m['warnings'][i]:.0f}", "warn_simple": f"{m['warnings'][s]:.0f}",
        "fa": f"{m['false_alarms'][i]:.0f}", "fa_simple": f"{m['false_alarms'][s]:.0f}",
        "fa_share": pct(m["false_alarms"][i] / m["warnings"][i]),
        "d": settings.TRUST_LOST, "d0_best": pct1(d0["best"]), "dmax": max(settings.TRUST_LOST_TRY),
        "dmax_best": pct1(d_max["best"]), "d_swing": f"{100 * (d_max['best'] - d0['best']):.1f}",
        "what_sims": f"{settings.WHAT_IF_SIMULATIONS:,}",
        "d0_cost": f"{out[('d', min(settings.TRUST_LOST_TRY))]['best_cost']:,.0f}",
        "dmax_cost": f"{out[('d', max(settings.TRUST_LOST_TRY))]['best_cost']:,.0f}",
        "stops_d": max(stops) if stops else "none", "fixed_best": pct(out["fixed_trust"]["best"]),
        "loss_d0": f"{-out['advice'][0]['percent']:.0f}%",
        "swing_act": f"{100 * swing['COST_ACT']:.1f}", "swing_flood": f"{100 * swing['COST_FLOOD']:.1f}",
        "swing_d": f"{100 * swing['TRUST_LOST']:.1f}", "swing_r": f"{100 * swing['TRUST_REGAINED']:.1f}",
        "swing_start": f"{100 * swing['TRUST_START']:.1f}",
        "ev20": pct1(out[("events", 20)]["best"]), "ev100": pct1(out[("events", 100)]["best"]),
        "end_low": pct(ends[0]), "end_high": pct(ends[1]),
        "t_low": pct(charts.LOW_THRESHOLD), "t_high": pct(charts.HIGH_THRESHOLD),
        "d_table": d_table, "t_table": t_table, "m_table": m_table, "a_table": a_table,
        "survey": survey_text(answers, estimate, out),
    }


def write(vals):
    for name in ("report.md", "explain-to-me.md"):
        text = (ROOT / "templates" / name).read_text(encoding="utf-8")
        text = re.sub(r"\{\{(\w+)\}\}", lambda hit: str(vals[hit.group(1)]), text)
        (ROOT / name).write_text(text, encoding="utf-8")
