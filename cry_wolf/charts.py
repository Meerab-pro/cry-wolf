"""
charts.py - draws the 3 charts.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator, PercentFormatter
import numpy as np

import settings
from cry_wolf import experiments, model

FOLDER = Path(__file__).resolve().parent.parent / "charts"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, GREY, GRID = "#191919", "#666666", "#e6e6e6"
LOW_THRESHOLD, HIGH_THRESHOLD = 0.02, 0.20      # the two shown in the trust chart

plt.rcParams.update({
    "font.family": "sans-serif", "font.size": 11, "text.color": INK, "axes.edgecolor": "#bbbbbb",
    "axes.labelcolor": GREY, "xtick.color": GREY, "ytick.color": GREY, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "axes.axisbelow": True,
})


def _titles(fig, title, subtitle):
    fig.text(0.02, 0.965, title, fontsize=15, fontweight="bold", va="top")
    fig.text(0.02, 0.895, subtitle, fontsize=10.5, color=GREY, va="top")


def _save(fig, name):
    FOLDER.mkdir(exist_ok=True)
    fig.savefig(FOLDER / name, dpi=160, facecolor="white")
    plt.close(fig)


def cost_chart(out):
    main = out["main"]
    d_low, d_high = min(settings.TRUST_LOST_TRY), max(settings.TRUST_LOST_TRY)
    fig, ax = plt.subplots(figsize=(9, 5.6))
    fig.subplots_adjust(left=0.09, right=0.74, top=0.80, bottom=0.12)
    t = main["thresholds"]
    ax.fill_between(t, main["low"], main["high"], color=BLUE, alpha=0.13, lw=0)
    lines = [(out[("d", d_high)], ORANGE, f"d = {d_high}: false alarms\nhurt trust a lot", 12),
             (main, BLUE, f"d = {settings.TRUST_LOST}: our\nmain case", 0),
             (out[("d", d_low)], AQUA, f"d = {d_low}: false alarms\ndon't hurt trust", -12)]
    for r, colour, label, _ in lines:
        ax.plot(t, r["mean"], color=colour, lw=2)
        ax.plot(r["best"], r["best_cost"], "o", ms=9, color=colour, mec="white", mew=2, zorder=5)
        ax.annotate(f"{r['best']:.0%}", (r["best"], r["best_cost"]), xytext=(0, -17),
                    textcoords="offset points", ha="center", fontweight="bold")
    ax.legend([plt.Line2D([], [], color=c, lw=2.5) for _, c, _, _ in lines], [l for _, _, l, _ in lines],
              loc="upper left", bbox_to_anchor=(1.01, 1.0), frameon=False, labelspacing=1.1, fontsize=10)
    ax.text(1.03, 0.42, "Dots: cheapest\nthreshold\n\nShaded: where 95%\nof histories land\n(main case)",
            transform=ax.transAxes, fontsize=9.5, color=GREY, va="top")
    ax.set_xlim(0, max(t)); ax.set_ylim(0)
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.set_xlabel("Threshold: the city warns when the flood chance is at least this")
    ax.set_ylabel(f"Total cost per person over {settings.EVENTS} events (points)")
    ax.grid(axis="x", visible=False)
    _titles(fig, f"The cheapest threshold is about {main['best']:.0%}, not {main['simple']:.0%}, once trust can be lost",
            f"Average of {settings.SIMULATIONS:,} simulated histories. All thresholds face the same events. Costs are assumptions.")
    _save(fig, "1_total_cost.png")


def trust_chart():
    fig, axes = plt.subplots(1, 2, figsize=(9, 5), sharey=True)
    fig.subplots_adjust(left=0.10, right=0.97, top=0.74, bottom=0.12, wspace=0.12)
    ends = []
    for ax, threshold, colour, word in ((axes[0], LOW_THRESHOLD, ORANGE, "Low"), (axes[1], HIGH_THRESHOLD, BLUE, "High")):
        paths = experiments.trust_paths(threshold)
        x = np.arange(paths.shape[1])
        ax.fill_between(x, *np.percentile(paths, [2.5, 97.5], axis=0), color=colour, alpha=0.15, lw=0,
                        label="95% of histories")
        ax.plot(x, paths[0], color="#a8a8a8", lw=1, label="one example history")
        ax.plot(x, paths.mean(axis=0), color=colour, lw=2.5, label="average")
        ends.append(paths[:, -100:].mean())
        ax.set_title(f"{word} threshold: warn at {threshold:.0%}", loc="left", fontsize=12, fontweight="bold")
        ax.set_ylim(0, 1); ax.set_xlim(0, settings.EVENTS)
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ax.set_xlabel("Event number")
        ax.legend(loc="lower center", ncol=3, frameon=False, fontsize=8.5, handlelength=1.5, columnspacing=1)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("Trust: share who act on a warning")
    _titles(fig, "Warning too easily keeps trust low",
            f"Trust settles near {ends[0]:.0%} when the city warns at {LOW_THRESHOLD:.0%}, and near {ends[1]:.0%} when it warns at {HIGH_THRESHOLD:.0%}. "
            f"Simulated, d = {settings.TRUST_LOST}.")
    _save(fig, "2_trust_over_time.png")
    return ends


def matters_chart(out):
    rows, base = out["ranking"][::-1], out["fine_base"]
    fig, ax = plt.subplots(figsize=(9, 5.4))
    fig.subplots_adjust(left=0.36, right=0.97, top=0.76, bottom=0.12)
    ax.axvline(base, color=GREY, lw=1, ls=(0, (4, 3)))
    ax.annotate(f"main case {base:.1%}", (base, 1), xycoords=("data", "axes fraction"), xytext=(0, 4),
                textcoords="offset points", ha="center", fontsize=9.5, color=GREY)
    for y, row in enumerate(rows):
        lo, hi = row["low"]["best"], row["high"]["best"]
        if row["name"] == "TRUST_LOST":
            ends = [out[("fine_d", d)]["best"] for d in (min(settings.TRUST_LOST_TRY), max(settings.TRUST_LOST_TRY))]
            ax.plot(ends, [y, y], color="#cccccc", lw=2, zorder=1)
            ax.plot(ends, [y, y], "o", ms=8, mfc="white", mec=GREY, zorder=2)
            for e, d, side in zip(ends, (min(settings.TRUST_LOST_TRY), max(settings.TRUST_LOST_TRY)), ("right", "left")):
                ax.annotate(f"d = {d}", (e, y), xytext=(-9 if side == "right" else 9, 0), textcoords="offset points",
                            ha=side, va="center", fontsize=9.5, color=GREY)
        ax.plot([lo, hi], [y, y], color="#9a9a9a", lw=4, zorder=3, solid_capstyle="round")
        ax.plot(lo, y, "o", ms=11, color=BLUE, mec="white", mew=2, zorder=4)
        ax.plot(hi, y, "o", ms=11, color=ORANGE, mec="white", mew=2, zorder=4)
        if lo == hi:
            ax.annotate("same answer both ways", (hi, y), xytext=(10, 0), textcoords="offset points",
                        va="center", fontsize=9.5, color=GREY)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{experiments.LABELS[r['name']]}\n{r['low_value']:g} to {r['high_value']:g}" for r in rows],
                       color=INK, fontsize=10)
    ax.set_ylim(-0.6, len(rows) - 0.2)
    ax.set_xlim(0, max(0.2, max(max(r["low"]["best"], r["high"]["best"]) for r in rows) + 0.03))
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.xaxis.set_major_locator(MultipleLocator(0.02))
    ax.set_xlabel("Best threshold")
    ax.grid(axis="y", visible=False)
    handles = [plt.Line2D([], [], marker="o", ls="", ms=9, color=c) for c in (BLUE, ORANGE)]
    handles.append(plt.Line2D([], [], marker="o", ls="", ms=8, mfc="white", mec=GREY))
    fig.legend(handles, ["number halved", "number doubled (starting trust: up to 1)", "smallest and largest d we tried"],
               loc="upper left", bbox_to_anchor=(0.012, 0.865), ncol=3, frameon=False, fontsize=10, handletextpad=0.2)
    _titles(fig, "What moves the best threshold most", "Each number is halved and doubled while the others stay the same. A longer bar matters more.")
    _save(fig, "3_what_matters.png")


def draw_all(out):
    cost_chart(out)
    ends = trust_chart()
    matters_chart(out)
    return ends
