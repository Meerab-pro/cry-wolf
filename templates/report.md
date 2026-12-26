# Cry Wolf: how sure should a city be before it sends a flood warning?

> **This is a student model, not real emergency advice.** The costs, trust numbers and flood chances are assumptions. If you get a real warning, follow it.

{{notice}}## Summary

**Our answer: warn when the flood chance is about {{best}} or more, not {{simple}}.**

A city can send flood warnings to phones. If it warns too rarely, people are caught unprotected. If it warns too often, most warnings are false alarms and people stop listening. We looked for the threshold (the lowest flood chance that triggers a warning) with the lowest total cost.

A classic rule compares two costs. Acting costs 5 points and being caught unprotected costs 100, so it says to warn at 5 / 100 = {{simple}}. That rule is right if trust never changes. In our model trust goes up after a correct warning and down after a false alarm. We simulated {{sims}} histories of {{events}} events for {{n_thresholds}} thresholds.

- The cheapest threshold is **{{best}}**. Anything from {{close_low}} to {{close_high}} costs within 1% of the best.
- It costs {{cost}} points per person, against {{cost_simple}} for the {{simple}} rule. That saves only about **{{saving_pct}}**.
- People are not much safer. In an average flood **{{unprot}}** are unprotected at {{best}}, and {{unprot_simple}} at {{simple}}. The saving comes from fewer needless evacuations.
- The answer depends on how much trust a false alarm costs. If false alarms don't hurt trust, the best threshold goes back to {{d0_best}} and **our advice is wrong**.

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
| Trust lost, d | {{d}} in the main case (we try 0 to {{dmax}}) | A small loss each time. This is our least certain number |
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

We add up the cost over {{events}} events, average over {{sims}} histories, and pick the threshold with the lowest average. Every threshold gets **the same random events**, so differences come from the threshold and not from luck.

**Why the simple answer is 5%.** Suppose trust T never changes.

1. Expected cost without a warning: 100p.
2. Expected cost with a warning: 5T + 100p(1 − T) = 100p + T(5 − 100p).
3. The difference is T(5 − 100p). A warning is cheaper when this is below zero, so when p > 5/100 = **5%**.
4. T only makes the difference bigger or smaller. It never changes its sign. So 5% is best for any fixed trust above 0. ∎

**Why changing trust pushes it higher.** At p = 5%, there are about 19 false alarms for every correct warning. The warning is worth almost nothing today, but on average it lowers the trust we need for the next big flood. So it pays to skip the weakest warnings.

## 4. Results

![Total cost for each threshold](charts/1_total_cost.png)

Main case (d = {{d}}), per person over {{events}} events:

| Threshold | Average cost | 95% of histories | Unprotected in a flood | Average trust | False alarms |
|---|---|---|---|---|---|
{{t_table}}

Never warning at all costs {{never}}. Every threshold from 0% to 60% is in `results/thresholds.csv`.

- **The best threshold is {{best}}.** With a finer search it is {{best_fine}} (95% range {{best_low}} to {{best_high}}).
- **{{best}} beats {{simple}} by {{saving}} ± {{saving_error}} points on average**, but only in {{wins}} of histories. Luck with floods matters more than this choice, which is why the 95% ranges are wide.
- **Most warnings are still false alarms,** even at {{best}}: {{fa}} of {{warn}} ({{fa_share}}).

The answer for each value of d:

| d | Best threshold | Within 1% of best | Average cost | 95% of histories | Unprotected in a flood |
|---|---|---|---|---|---|
{{d_table}}

![Trust over time](charts/2_trust_over_time.png)

Warning at {{t_low}} keeps trust near {{end_low}}. Warning at {{t_high}} keeps it near {{end_high}}. But the highest trust is not the goal: at {{t_high}} the city stays silent before too many floods, and the total cost is higher.

## 5. Checks

**Three events by hand** (threshold 10%, starting trust 0.8, d = 0.05):

| Event | What happens | Cost | New trust |
|---|---|---|---|
| p = 30%, flood | Warn. 0.8 act, 0.2 are caught | 0.8 × 5 + 0.2 × 100 = **24** | 0.8 + 0.3 × 0.2 = **0.86** |
| p = 20%, no flood | Warn. False alarm | 0.86 × 5 = **4.3** | 0.86 − 0.05 × 0.86 = **0.817** |
| p = 4%, flood | No warning. Everyone is caught | 1 × 100 = **100** | stays **0.817** |

The total is **128.3**, and the code gives the same.

Each run also checks that fixed trust gives {{fixed_best}}, as proved above, that a fast and a simple version of the code agree, and that the flood chances follow the Beta distribution. All checks passed (`results/checks.txt`).

## 6. What changes the answer

We halved and doubled each number, one at a time, with {{what_sims}} histories each.

![What matters most](charts/3_what_matters.png)

(Starting trust stops at 1, its maximum. The exact numbers are in `results/what_matters.csv`.)

- **With equal changes, the two costs matter most** ({{swing_act}} points). They match because only their ratio matters. Trust lost ({{swing_d}}) and trust regained ({{swing_r}}) come next. We repeated this with different random events: the order stayed the same, but single results moved by up to 1 point.
- **Trust lost (d) is the number we know least about.** Over its full range, 0 to {{dmax}}, the best threshold moves from {{d0_best}} to {{dmax_best}}, or {{d_swing}} points. That is the biggest move we found, so it is the number most worth measuring.
- **Starting trust hardly matters** ({{swing_start}} points), because trust soon settles at its own level.
- **Time matters.** With only 20 events the best threshold is {{ev20}}, and with 100 it is {{ev100}}. Protecting trust pays off only if there are later events.

**When our advice stops working.** We compared {{best}} with the simple {{simple}} rule for small d:

| d | Using {{best}} instead of {{simple}} is... | Is {{best}} better? |
|---|---|---|
{{a_table}}

If a false alarm costs less than about 2% of trust, the simple {{simple}} rule is as good or better. If false alarms cost no trust at all, our advice makes things about {{loss_d0}} more expensive. Since real studies disagree about d, a city should measure it before using our number.

**Our survey.** {{survey}}

## 7. Limits

- All the numbers are assumptions, so the result shows how the trade-off works. It is not a threshold for a real city.
- Everyone shares one trust level. Real people differ and talk to each other.
- The forecast is honest in our model. If a real forecast always showed double the true chance, the threshold would have to double too.
- Missed floods don't lower trust, and acting always works.
- Every flood is equally bad, and points treat money, time and harm as one thing. A real city would warn earlier for a deadly flood.
- Our reading of the research is based on abstracts (the official summaries), not the full papers.

## 8. Recommendation

In our model, a city should warn when the flood chance is about {{best}} (anywhere from {{close_low}} to {{close_high}} is nearly as good), because warning at every {{simple}} chance slowly uses up people's trust. Before using this, the city should measure how much trust a false alarm really costs, because if that is under about 2% the simple {{simple}} rule is as good or better.

## Sources

Each paper's abstract was opened and its details were checked online on 26 December 2026, by the AI assistant (see `AI-USE.md`). The full papers were not read.

1. Roulston, M. S., & Smith, L. A. (2004). The boy who cried wolf revisited: The impact of false alarm intolerance on cost-loss scenarios. *Weather and Forecasting, 19*(2), 391–397. DOI: `10.1175/1520-0434(2004)019<0391:TBWCWR>2.0.CO;2`
2. Simmons, K. M., & Sutter, D. (2009). False alarms, tornado warnings, and tornado casualties. *Weather, Climate, and Society, 1*(1), 38–53. https://doi.org/10.1175/2009WCAS1005.1
3. LeClerc, J., & Joslyn, S. (2015). The cry wolf effect and weather-related decision making. *Risk Analysis, 35*(3), 385–395. https://doi.org/10.1111/risa.12336
4. Lim, J. R., Liu, B. F., & Egnoto, M. (2019). Cry wolf effect? Evaluating the impact of false alarms on public responses to tornado alerts in the southeastern United States. *Weather, Climate, and Society, 11*(3), 549–563. https://doi.org/10.1175/WCAS-D-18-0080.1
