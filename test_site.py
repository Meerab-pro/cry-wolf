"""
Checks that the website and the Python model agree:   python test_site.py

It needs Node.js (https://nodejs.org), which runs the website's own JavaScript here.
Run  python run_all.py  first, so the website files are up to date.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

import settings
from cry_wolf import model, website

SITE = Path(__file__).resolve().parent / "site"
TRY_D = [0, 0.02, 0.05, 0.1, 0.13, 0.2]      # trust lost: all values in the report, and one more
SAME = {"cost": "cost", "warnings": "warnings", "falseAlarms": "false_alarms", "trust": "average_trust"}

RUN_JS = """
const m = require("./model.js"), data = require("./data.js");
const job = JSON.parse(require("fs").readFileSync(0, "utf8"));
const events = m.unpackEvents(data.events);
const grid = job.d.map(d => data.thresholds.map((_, i) => m.runModel(events, i, d, data.settings)));
const hand = m.runModel(m.unpackEvents(job.hand), 10, 0.05, { ...data.settings, ...job.handSettings });
const { events: _, ...rest } = data;
console.log(JSON.stringify({ grid, hand, data: rest, count: events.length }));
"""


def main():
    if not shutil.which("node"):
        sys.exit("This test needs Node.js. Get it from https://nodejs.org and try again.")
    if not (SITE / "data.js").exists():
        sys.exit("site/data.js is missing. Run  python run_all.py  first.")
    results = []

    def check(name, ok, detail=""):
        results.append(ok)
        print(f"{'PASS' if ok else 'FAIL'}  {name}{': ' + detail if detail else ''}")

    # The same 3 events that the report works out by hand: 30% flood, 20% no flood, 4% flood.
    hand = website.pack_events(np.array([0.30, 0.20, 0.04]), np.array([True, False, True]))
    hand_settings = {"EVENTS": 3, "TRUST_START": 0.8, "TRUST_REGAINED": 0.3, "COST_ACT": 5, "COST_FLOOD": 100}
    job = {"d": TRY_D, "hand": hand, "handSettings": hand_settings}
    done = subprocess.run(["node", "-e", RUN_JS], cwd=SITE, input=json.dumps(job),
                          capture_output=True, text=True)
    if done.returncode:
        sys.exit("The website's JavaScript stopped with an error:\n" + done.stderr)
    js = json.loads(done.stdout)

    # 1. Same settings.
    params = model.get_params()
    check("same settings", js["data"]["settings"] == {**params, "EVENTS": settings.EVENTS}
          and js["data"]["thresholds"] == settings.THRESHOLDS)
    check("same number of events", js["count"] == settings.SIMULATIONS * settings.EVENTS, f"{js['count']:,}")

    # 2. Same answers, for every threshold on the slider.
    chances, floods = model.make_events(params)
    biggest, compared, best = 0.0, 0, None
    for d, row in zip(TRY_D, js["grid"]):
        py = model.run_all_thresholds(chances, floods, model.get_params(TRUST_LOST=d))
        expected = {name: py[key].mean(axis=0) for name, key in SAME.items()}
        expected["unprotected"] = model.share_unprotected(py)
        for name, values in expected.items():
            web = np.array([r[name] for r in row])
            biggest = max(biggest, float(np.max(np.abs(web - values) / np.maximum(np.abs(values), 1))))
            compared += len(values)
        if d == settings.TRUST_LOST:
            best = settings.THRESHOLDS[model.best_index(py)]
    check("same answers as Python", biggest < 1e-9, f"{compared:,} numbers compared, biggest gap {biggest:.0e}")

    # 3. The 3 events by hand.
    check("3 events by hand", abs(js["hand"]["cost"] - 128.3) < 1e-9, f"total cost {js['hand']['cost']:.1f}")

    # 4. The numbers written in the page's sentences.
    page = (SITE / "index.html").read_text(encoding="utf-8")
    right = {"best": f"{best:.0%}" if best is not None else None,
             "simple": f"{params['COST_ACT'] / params['COST_FLOOD']:.0%}"}
    written = re.findall(r'data-check="(\w+)">([^<]+)<', page)
    check("numbers in the text", len(written) >= 3 and all(right[k] == v for k, v in written)
          and f"{js['data']['best']:.0%}" == right["best"],
          ", ".join(f"{k} {v}" for k, v in sorted(set(written))))

    # 5. The page is complete.
    links = [x for x in re.findall(r'(?:href|src)="([^"]+)"', page) if not x.startswith(("data:", "http"))]
    missing = [x for x in links if not (SITE / x).exists()]
    check("no broken links", not missing, ", ".join(missing) or f"{len(links)} files found")
    check("says it is a student model", "This is a student model, not real emergency advice." in page)

    if not all(results):
        sys.exit("\nSomething does not match. Run  python run_all.py  and test again.")
    print("\nThe website and the Python model agree.")


if __name__ == "__main__":
    main()
