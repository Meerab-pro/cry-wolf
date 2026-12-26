"""
Reruns the whole project:   python run_all.py
"""
import sys
import time


def main():
    start = time.time()
    try:
        import matplotlib, numpy  # noqa: F401
    except ImportError:
        sys.exit("numpy or matplotlib is missing. README.md, step 1, shows how to set up Python.")
    import settings
    from cry_wolf import charts, checks, experiments, report, survey, website

    print("1/6  Checking the model...")
    lines, ok = checks.run()
    print("     " + "\n     ".join(lines))
    experiments.RESULTS.mkdir(exist_ok=True)
    (experiments.RESULTS / "checks.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if not ok:
        sys.exit("A check failed, so I stopped. No new results were written.")

    print("2/6  Reading survey.csv...")
    try:
        answers = survey.read()
    except ValueError as problem:
        sys.exit(f"     {problem}")
    estimate = survey.estimate(answers)
    print(f"     {len(answers)} people. " + (f"d is about {estimate['d']:.3f}" if estimate else
          f"Not enough to estimate d (it needs {settings.SURVEY_MIN_PEOPLE} people)."))

    print(f"3/6  Running {settings.SIMULATIONS} simulations of {settings.EVENTS} events, many times...")
    out = experiments.run_everything(estimate["d"] if estimate else None)
    experiments.save_tables(out)

    print("4/6  Drawing the charts...")
    ends = charts.draw_all(out)

    print("5/6  Writing report.md and explain-to-me.md...")
    report.write(report.values(out, ends, answers, estimate))

    print("6/6  Updating the website...")
    website.build(out["main"]["best"])

    m = out["main"]
    print(f"\nCheapest threshold: {m['best']:.0%} (cost {m['best_cost']:,.0f} points per person). "
          f"The simple rule says {m['simple']:.0%} (cost {m['best_cost'] + out['gap']['mean']:,.0f}).")
    print(f"Done in {time.time() - start:.0f} seconds. Open report.md, the charts folder or site/index.html.")


if __name__ == "__main__":      # needed so the helper processes don't start the whole program again
    main()
