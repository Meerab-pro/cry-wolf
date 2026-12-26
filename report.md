# Cry Wolf: how sure should a city be before it sends a flood warning?

> **This is a student model, not real emergency advice.** The costs, trust numbers and flood chances are assumptions. If you get a real warning, follow it.

## Summary

**Our answer: warn when the flood chance is about 10% or more, not 5%.**

A city can send flood warnings to phones. If it warns too rarely, people are caught unprotected. If it warns too often, most warnings are false alarms and people stop listening. We looked for the threshold (the lowest flood chance that triggers a warning) with the lowest total cost.

A classic rule compares two costs. Acting costs 5 points and being caught unprotected costs 100, so it says to warn at 5 / 100 = 5%. That rule is right if trust never changes. In our model trust goes up after a correct warning and down after a false alarm. We simulated 2,000 histories of 400 events for 61 thresholds.

- The cheapest threshold is **10%**. Anything from 8% to 12% costs within 1% of the best.
- It costs 2,349 points per person, against 2,444 for the 5% rule. That saves only about **4%**.
- People are not much safer. In an average flood **47%** are unprotected at 10%, and 46% at 5%. The saving comes from fewer needless evacuations.
- The answer depends on how much trust a false alarm costs. If false alarms don't hurt trust, the best threshold goes back to 5% and **our advice is wrong**.

## 1. The problem

Forecasts are never certain. A city can miss a flood, so everyone is unprotected. Or it can send a false alarm, so people act for nothing and may trust the next warning less.

This idea is not new. The simple rule "act when the chance is above cost ÷ loss" is well known in weather forecasting. Roulston and Smith (2004) already studied false alarms with it, and found that setting the threshold *above* cost ÷ loss can be better. **What we add is trust that goes up and down over time,** event by event, so today's warning changes how people react to the next one.

Researchers disagree about how strong the effect is:

- **Simmons and Sutter (2009)** studied US tornadoes from 1986 to 2004. Places with more false alarms had more deaths and injuries.
- **LeClerc and Joslyn (2015)** ran an experiment about salting roads. Very high *and* very low false alarm rates led to worse decisions, but lowering the rate slightly made no significant difference.
- **Lim, Liu and Egnoto (2019)** surveyed 4,162 people in the south-eastern US. The real false alarm rate where people lived did not predict whether they sheltered.

So we do not assume the effect is large. We test everything from "no effect" to "strong effect".

## 2. Assumptions

**None of these numbers were measured.** They are all in `settings.py`.

| Assumption | Value | Why we chose it |
|---|---|---|
| Flood chance p | Beta(0.5, 4.5), average 10% | Most events have a tiny chance and a few have a big one |
| The forecast is honest | A 20% chance really floods 20% of the time | Keeps the model simple. Real forecasts can be off |
| Starting trust T | 0.8 | Most people act at first, but not everyone |
| Trust regained | 0.3 of the missing trust | A correct warning is strong proof that the system works |
| Trust lost, d | 0.05 in the main case (we try 0 to 0.2) | A small loss each time. This is our least certain number |
| Cost of acting | 5 points per person | Lost time and effort |
| Cost of being unprotected | 100 points per person | Much worse than acting. Only the ratio 5 : 100 sets the threshold |
| Acting works | Full protection | Real protection is not perfect |
| A missed flood | Does not change trust | A simplification. In real life it might lower trust |

## 3. The maths

For each event with flood chance p and trust T:

- **Warn** if p ≥ threshold. A share T acts. The rest, 1 − T, do not.
- **Cost with a warning** = 5T, plus 100(1 − T) if it floods.
- **Cost without a warning** = 0, or 100 if it floods.
- **After a correct warning:** T becomes T + 0.3 × (1 − T).
- **After a false alarm:** T becomes T − d × T.

We add up the cost over 400 events, average over 2,000 histories, and pick the threshold with the lowest average. Every threshold gets **the same random events**, so differences come from the threshold and not from luck.

**Why the simple answer is 5%.** Suppose trust T never changes.

1. Expected cost without a warning: 100p.
2. Expected cost with a warning: 5T + 100p(1 − T) = 100p + T(5 − 100p).
3. The difference is T(5 − 100p). A warning is cheaper when this is below zero, so when p > 5/100 = **5%**.
4. T only makes the difference bigger or smaller. It never changes its sign. So 5% is best for any fixed trust above 0. ∎

**Why changing trust pushes it higher.** At p = 5%, there are about 19 false alarms for every correct warning. The warning is worth almost nothing today, but on average it lowers the trust we need for the next big flood. So it pays to skip the weakest warnings.

## 4. Results

![Total cost for each threshold](charts/1_total_cost.png)

Main case (d = 0.05), per person over 400 events:

| Threshold | Average cost | 95% of histories | Unprotected in a flood | Average trust | False alarms |
|---|---|---|---|---|---|
| 2% | 2,680 | 2,219 to 3,092 | 49% | 52% | 232 |
| 5% (simple rule) | 2,444 | 1,998 to 2,911 | 46% | 58% | 166 |
| 10% (cheapest) | 2,349 | 1,795 to 2,994 | 47% | 66% | 105 |
| 20% | 2,601 | 1,816 to 3,428 | 59% | 75% | 45 |
| 30% | 3,042 | 2,093 to 4,062 | 73% | 81% | 19 |

Never warning at all costs 4,005. Every threshold from 0% to 60% is in `results/thresholds.csv`.

- **The best threshold is 10%.** With a finer search it is 9.5% (95% range 9.5% to 10%).
- **10% beats 5% by 95 ± 8 points on average**, but only in 71% of histories. Luck with floods matters more than this choice, which is why the 95% ranges are wide.
- **Most warnings are still false alarms,** even at 10%: 105 of 137 (77%).

The answer for each value of d:

| d | Best threshold | Within 1% of best | Average cost | 95% of histories | Unprotected in a flood |
|---|---|---|---|---|---|
| 0 | 5% | 4% to 6% | 1,376 | 1,077 to 1,773 | 9% |
| 0.02 | 7% | 6% to 9% | 1,908 | 1,497 to 2,414 | 31% |
| 0.05 | 10% | 8% to 12% | 2,349 | 1,795 to 2,994 | 47% |
| 0.1 | 13% | 9% to 15% | 2,749 | 2,072 to 3,504 | 61% |
| 0.2 | 14% | 11% to 20% | 3,140 | 2,339 to 3,970 | 74% |

![Trust over time](charts/2_trust_over_time.png)

Warning at 2% keeps trust near 50%. Warning at 20% keeps it near 75%. But the highest trust is not the goal: at 20% the city stays silent before too many floods, and the total cost is higher.

## 5. Checks

**Three events by hand** (threshold 10%, starting trust 0.8, d = 0.05):

| Event | What happens | Cost | New trust |
|---|---|---|---|
| p = 30%, flood | Warn. 0.8 act, 0.2 are caught | 0.8 × 5 + 0.2 × 100 = **24** | 0.8 + 0.3 × 0.2 = **0.86** |
| p = 20%, no flood | Warn. False alarm | 0.86 × 5 = **4.3** | 0.86 − 0.05 × 0.86 = **0.817** |
| p = 4%, flood | No warning. Everyone is caught | 1 × 100 = **100** | stays **0.817** |

The total is **128.3**, and the code gives the same.

Each run also checks that fixed trust gives 5%, as proved above, that a fast and a simple version of the code agree, and that the flood chances follow the Beta distribution. All checks passed (`results/checks.txt`).

## 6. What changes the answer

We halved and doubled each number, one at a time, with 10,000 histories each.

![What matters most](charts/3_what_matters.png)

(Starting trust stops at 1, its maximum. The exact numbers are in `results/what_matters.csv`.)

- **With equal changes, the two costs matter most** (5.5 points). They match because only their ratio matters. Trust lost (4.0) and trust regained (4.0) come next. We repeated this with different random events: the order stayed the same, but single results moved by up to 1 point.
- **Trust lost (d) is the number we know least about.** Over its full range, 0 to 0.2, the best threshold moves from 5% to 14.5%, or 9.5 points. That is the biggest move we found, so it is the number most worth measuring.
- **Starting trust hardly matters** (0.5 points), because trust soon settles at its own level.
- **Time matters.** With only 20 events the best threshold is 6.5%, and with 100 it is 9%. Protecting trust pays off only if there are later events.

**When our advice stops working.** We compared 10% with the simple 5% rule for small d:

| d | Using 10% instead of 5% is... | Is 10% better? |
|---|---|---|
| 0 | 12% dearer (161 ± 10 points) | **no** |
| 0.01 | 4% dearer (65 ± 9 points) | **no** |
| 0.02 | 0% dearer (1 ± 9 points) | about the same |
| 0.03 | 2% cheaper (43 ± 9 points) | yes |
| 0.05 | 4% cheaper (95 ± 8 points) | yes |

If a false alarm costs less than about 2% of trust, the simple 5% rule is as good or better. If false alarms cost no trust at all, our advice makes things about 12% more expensive. Since real studies disagree about d, a city should measure it before using our number.

**Our survey.** `survey.csv` has answers from **0 people** so far. We need at least 5 before we estimate d, so **no survey result is reported yet** and d = 0.05 is still only an assumption. When answers are typed in and `python run_all.py` is run again, the estimate appears here. Even then the survey will be small.

## 7. Limits

- All the numbers are assumptions, so the result shows how the trade-off works. It is not a threshold for a real city.
- Everyone shares one trust level. Real people differ and talk to each other.
- The forecast is honest in our model. If a real forecast always showed double the true chance, the threshold would have to double too.
- Missed floods don't lower trust, and acting always works.
- Every flood is equally bad, and points treat money, time and harm as one thing. A real city would warn earlier for a deadly flood.
- Our reading of the research is based on abstracts (the official summaries), not the full papers.

## 8. Recommendation

In our model, a city should warn when the flood chance is about 10% (anywhere from 8% to 12% is nearly as good), because warning at every 5% chance slowly uses up people's trust. Before using this, the city should measure how much trust a false alarm really costs, because if that is under about 2% the simple 5% rule is as good or better.

## Sources

Each paper's abstract was opened and its details were checked online on 26 December 2026, by the AI assistant (see `AI-USE.md`). The full papers were not read.

1. Roulston, M. S., & Smith, L. A. (2004). The boy who cried wolf revisited: The impact of false alarm intolerance on cost-loss scenarios. *Weather and Forecasting, 19*(2), 391–397. DOI: `10.1175/1520-0434(2004)019<0391:TBWCWR>2.0.CO;2`
2. Simmons, K. M., & Sutter, D. (2009). False alarms, tornado warnings, and tornado casualties. *Weather, Climate, and Society, 1*(1), 38–53. https://doi.org/10.1175/2009WCAS1005.1
3. LeClerc, J., & Joslyn, S. (2015). The cry wolf effect and weather-related decision making. *Risk Analysis, 35*(3), 385–395. https://doi.org/10.1111/risa.12336
4. Lim, J. R., Liu, B. F., & Egnoto, M. (2019). Cry wolf effect? Evaluating the impact of false alarms on public responses to tornado alerts in the southeastern United States. *Weather, Climate, and Society, 11*(3), 549–563. https://doi.org/10.1175/WCAS-D-18-0080.1
