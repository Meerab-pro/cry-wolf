# Cry Wolf

**How sure should a city be before it sends a flood warning?** A maths model where people's trust goes up after correct warnings and down after false alarms.

> This is a student model, not real emergency advice. All the numbers are assumptions.

**Try it:** https://meerab-pro.github.io/cry-wolf/site/ · **Read the report:** https://meerab-pro.github.io/cry-wolf/site/report.html

## How to run it

Open the Terminal app and go to the folder:

```bash
cd ~/Desktop/cry-wolf
```

**1. Set up Python.** The `.venv` folder on the original computer is already set up, so skip this there. On a new computer, run these two lines once:

```bash
python3 -m venv .venv
```

```bash
.venv/bin/pip install -r requirements.txt
```

**2. Turn it on.** Do this each time you open a new Terminal window. On a Mac, `python` only works after this step:

```bash
source .venv/bin/activate
```

**3. Run everything.** It takes about a minute:

```bash
python run_all.py
```

This checks the model, runs the simulations, draws the charts and rewrites `report.md` and `explain-to-me.md` with the new numbers. It also updates the website.

## The website

Open `site/index.html` in a browser. It works without the internet.

The sliders run the model again in JavaScript, with the same rules and the same random events as Python. To check that both give the same answers, run this after `run_all.py` (it needs [Node.js](https://nodejs.org)):

```bash
python test_site.py
```

To put it online, upload the whole `site` folder. `data.js`, `report.html`, `code.html` and `charts/` in it are made by `run_all.py`, so don't edit those. Your single survey answers are never on the website, only the totals in the report.

## How to add survey answers

Ask: *"After 0, 1, 3 and 5 false alarms, would you still act on a flood warning?"*

Open `survey.csv`. Add one line per person, with a number and four answers (`yes` or `no`). **No names.** The first line stays as it is. Each new line has this shape:

```
person,after_0,after_1,after_3,after_5
1,<yes or no>,<yes or no>,<yes or no>,<yes or no>
```

Save, then run `python run_all.py`. With 5 people or more, the report shows an estimate of d (trust lost per false alarm). Type in only real answers.

## How to change something

- **Numbers:** `settings.py`. If you change the main ones, the report puts a warning at the top, because its sentences were written for the original numbers.
- **Words in the report:** change `templates/report.md` and `templates/explain-to-me.md`, not the finished files. Every run overwrites the finished ones.

## What's in the folder

| File | What it is |
|---|---|
| `report.md` | The report (`report.pdf` is a copy to print, and does not update by itself) |
| `explain-to-me.md` | The project in simple words, with 5 judge questions |
| `AI-USE.md` | What AI helped with |
| `settings.py` | Every assumption |
| `survey.csv` | Survey answers (empty until you fill it in) |
| `run_all.py` | Runs everything |
| `cry_wolf/model.py` | The maths |
| `cry_wolf/experiments.py` | The simulations and "what if" tests |
| `cry_wolf/checks.py` | The checks |
| `cry_wolf/survey.py` | Estimates d from the survey |
| `cry_wolf/charts.py`, `cry_wolf/report.py` | Make the charts and fill in the documents |
| `site/` | The website |
| `cry_wolf/website.py` | Updates the website's numbers, charts and report page |
| `test_site.py` | Checks that the website matches the Python model |
| `charts/`, `results/` | The 3 charts, and tables of all the numbers |
