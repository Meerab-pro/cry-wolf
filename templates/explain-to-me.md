# Cry Wolf, explained to me

{{notice}}*A student model, not real emergency advice.*

## The story

You know the boy who cried wolf: he raised so many false alarms that nobody came when the wolf was real. A city with flood warnings has the same problem.

- Warn at every tiny chance → lots of false alarms → people stop listening.
- Warn only when you're almost certain → many floods arrive with no warning.

The **threshold** is the line in between. "Threshold 10%" means: send a warning if the flood chance is 10% or more. The project finds the best line.

## How the model works

Think of a game with {{events}} rounds. Each round:

1. The forecast shows a flood chance, for example 30%.
2. If it is above the threshold, the city warns.
3. Some people act. That share is **trust**. It starts at 80%.
4. Everyone who acts pays 5 points. Everyone caught in a flood unprotected pays 100.
5. Warning was right → trust goes up. Warning was false → trust drops a bit.

The computer plays the game {{sims}} times for each threshold and works out the average cost. The lowest average wins. Every threshold plays with **the same floods**, like giving every student the same exam.

## The words you need

- **p**: the flood chance, from 0 to 1.
- **Beta(0.5, 4.5)**: a recipe for making flood chances. Most come out tiny, a few come out big, and the average is 10%.
- **T**: trust, the share of people who act on a warning.
- **d**: the share of trust lost after one false alarm. With d = 0.05, trust of 80% drops to 76%.
- **95% range**: 95 out of 100 simulated histories land inside it.

## Why the simple answer is 5%

Acting costs 5. Being caught costs 100. If the flood chance is 5%, being caught costs 5% of 100 = 5 *on average*, the same as acting. Above 5% acting is cheaper, and below 5% it isn't. So with trust that never changes, the line is 5%. The code gives 5% too, which shows it works.

## What we found

- With trust that can change, the best line moves up to about **{{best}}**. Weak warnings are nearly worthless today, and they use up trust you need later.
- It is a **small** win: about {{saving_pct}} cheaper than the 5% rule.
- It does **not** make people much safer: {{unprot}} are unprotected in a flood, against {{unprot_simple}} with the 5% rule. The saving is mostly fewer needless evacuations. Say this openly. Judges like honesty.
- Anything from {{close_low}} to {{close_high}} is almost as good.
- If false alarms hardly hurt trust (d below about 0.02), the 5% rule is as good or better.

## The three charts

1. **Total cost:** find the lowest point of each line. That's the best threshold. The more false alarms hurt, the further right the lowest point moves.
2. **Trust over time:** a low threshold gives many false alarms and low trust. A high one keeps trust higher, but misses more floods.
3. **What matters most:** a long bar means that number changes the answer a lot. The two costs come first, then trust lost and trust regained. The white dots show that d, the number we are least sure about, can move the answer most of all.

## 5 questions a judge might ask

**1. Where did your numbers come from?**
They are assumptions. We say so everywhere. That's why we halved and doubled each one to see if the answer changes. The answer moved between about {{d0_best}} and {{dmax_best}}, and the trust number d moved it most over the range we tried.

**2. Why not just use 5%?**
5% is right for one single warning. But each false alarm lowers trust for the *next* warning. At a 5% chance, about 19 out of 20 warnings are false. Skipping the weakest ones protects trust for the big floods.

**3. How do you know your code is right?**
We worked out 3 events by hand and got the same 128.3 points. We proved that fixed trust must give 5%, and the code gives 5%. We also wrote the model twice, a slow simple version and a fast one, and they agree. *(Redo the 3 events on paper before you say this, so that it's true. The steps are in `report.md`, part 5.)*

**4. Isn't this already known?**
Partly. Roulston and Smith (2004) showed that false alarms can push the threshold above cost ÷ loss. We add trust that goes up and down over time, and we show when the advice stops working.

**5. When is your advice wrong?**
When false alarms hardly affect trust. With d = 0, our {{best}} threshold costs about {{loss_d0}} more than the 5% rule. Studies disagree about how big the effect is, so a real city should measure it first. It also matters less if there will only be a few events: with 20 events the best threshold is {{ev20}}.

## Try it yourself

Open `settings.py`, change `COST_ACT` from 5 to 10, and run `python run_all.py`. Before you look, guess: will the best threshold go up or down? (Up: if acting costs more, you should be surer before you ask people to do it.) Then change it back and run it again.
