# How AI was used

**Tool:** Claude Code (model: Claude Opus 5.6) by Anthropic, on 26 December 2026.

## What the student did

- Rejected AI's first idea, asked for a more original one, and chose this question from the ideas AI suggested.
- Asked for a website as well as the report.

## What AI did

| Part | What AI did | How it was checked |
|---|---|---|
| Idea and model design | AI suggested the question, the trust rules, the starting numbers, the checks, the survey question and the first three sources | The student chose the idea. Every number is labelled as an assumption and tested |
| Code | Wrote all of the Python code | 6 automatic checks run every time (`results/checks.txt`) |
| Main value of d | AI suggested the list of values and picked 0.05 as the main case | Results are shown for every value on the list |
| "What if" ranges | AI chose to halve and double each number, and to change forecast accuracy through the Beta spread | The ranges are in `settings.py` |
| 3 events by hand | AI worked out the steps | The code gives the same numbers. **The student should redo them on paper** |
| 5% proof | AI wrote the proof | Two different code tests agree |
| Sources | AI opened each paper's abstract and publication record online, and found the fourth paper (Lim and others, 2019) | Titles, authors, years and pages were compared with the records. **Only abstracts were read, not full papers** |
| Charts | AI drew them | AI looked at each picture. The numbers come straight from the code |
| Website | AI planned and wrote the page and a JavaScript copy of the model | `test_site.py` compares it with the Python model |
| Writing | AI wrote the first draft of every document | The numbers are filled in by the code |

AI did **not** make up any survey answers. The survey file starts empty. One automatic check uses computer-made test answers to see if the survey maths works. They are never saved or used as results.

## What the student checked

*Fill this in yourself. Tick only what you really did.*

- [ ] I redid the 3 events by hand.
- [ ] I can explain the 5% proof without notes.
- [ ] I ran `python run_all.py` and got the same results.
- [ ] I ran `python test_site.py` and tried the website's sliders.
- [ ] I opened the 4 sources myself.
- [ ] I changed a setting, guessed what would happen, and tested it.
- [ ] I rewrote the report in my own words where the rules ask for it.
- [ ] I checked what the competition rules allow AI to do.

Changes I made after AI: ______________________
