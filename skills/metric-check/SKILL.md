---
name: metric-check
description: Checks whether a number supports the decision someone wants to make with it, and rewrites the claim so it can be defended. Use before a KPI, dashboard, survey result, experiment result, model accuracy or percentage goes into a slide, a report or a product decision, and when someone asks why a metric moved, which group is worst, or whether a result is real.
---

# Metric check

A number can be correct and still point to the wrong decision. The check starts from the decision and works back to the number.

## 1. Write down the claims and the decision

List each claim word for word, with its source. Beside it write what someone will do if they believe it. "R&D has the most leavers" sounds like a fact, and "so the retention budget goes to R&D" is the part that costs money.

If the decision isn't stated, infer the likely one, say that you did, and carry on.

## 2. Test each claim

Go through every question for every claim. Most won't apply, and each takes a few seconds to rule out. [references/checks.md](references/checks.md) has a worked example for each one and says what to ask for when data is missing.

| Question | What goes wrong | Command |
|---|---|---|
| Is it a count where a rate is needed? | The biggest group looks like the worst group | `rates` |
| How many cases is it based on? | A percentage of 16 people is reported like one of 16,000 | `range` |
| Is the change real, and is it worded correctly? | Points are written as percent, or a swing is chance | `change`, `compare` |
| What would a simple rule score? | 96% accuracy when 96% of customers stay anyway | `baseline` |
| Was it scored on data it had already seen? | A model is judged on its own training data | none, ask how it was tested |
| Did the mix change? | Every region improves and the total falls | `mix` |
| Are the two things measured the same way? | Different dates, definitions or groups are compared | none, read the definitions |
| Does the source say this? | The figure is older, narrower or missing | none, open the source |

```
python scripts/metric.py rates    table.csv --group department --total staff --hits leavers
python scripts/metric.py range    3 16
python scripts/metric.py change   40 48 --percent
python scripts/metric.py compare  10 25 12 25
python scripts/metric.py baseline --total 5000 --positives 200 --accuracy 96
python scripts/metric.py mix      table.csv --period quarter --segment region --total repairs --hits on_time --first Q1 --last Q2
```

Use the script for the arithmetic, so that the working can be repeated by whoever challenges it.

This step is done when each claim has been put to all eight questions.

## 3. Give a verdict

| Verdict | Meaning |
|---|---|
| Holds | Use it as written |
| Holds with a limit | True, and the reader needs the condition beside it |
| Misleading | The number is right and the conclusion doesn't follow |
| Wrong | The number doesn't match its own data, or the words describe it incorrectly |
| Can't tell | Something is missing. Name it |

When two fit, give the more serious one.

Sound claims get "Holds" without a list of small caveats. A review that objects to everything gets ignored, and then the one that mattered is ignored with it.

## 4. Reply

When the user asked for a particular shape, such as three lines for the COO, write that and put the working in your chat reply. Otherwise use this page, with the claim that would change a decision first.

```markdown
**<One sentence: is it safe to use these numbers, and what has to change first?>**

| Claim | Verdict | Why |
|---|---|---|

## Say this instead
- <the replacement sentence, with the number, what it is out of, and the period>

## What this means for the decision
<What the numbers support doing now, and what they don't.>

## Ask for
- <missing data, and who is likely to have it>
```

Each replacement sentence has to survive the question "out of how many?". If the source doesn't give the period, write the sentence without it and put the period under "Ask for". Leave out a section that has nothing in it.

Give the replacement wording and leave the slide or dashboard as it is. Its owner decides what to publish. Edit it only when the user asks you to.
