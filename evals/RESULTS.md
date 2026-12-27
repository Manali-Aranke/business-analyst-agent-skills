# Test results, December 2026

Every case was run once with the skill and once without it, on the same model with the same request and files. The answers were then shuffled and marked against the points in each case's `graders` folder by another Claude session that wasn't told which was which.

| Skill | Without | With |
|---|---|---|
| `call-to-stories` | 19 of 20 | 20 of 20 |
| `process-review` | 16 of 20 | 19 of 20 |
| `project-status-check` | 17 of 20 | 20 of 20 |
| `metric-check` | 16 of 18 | 17 of 18 |
| `agent-brief` | 15 of 19 | 17 of 19 |
| `requirements-check` | 20 of 21 | 21 of 21 |
| **All** | **103 of 118** | **114 of 118** |

## What was missed without a skill

- **Status with missing facts:** the budget was given as Green because the project lead said money was fine. There were no figures.
- **The call-back in the bank detail process:** the new process was written with no check at all, and the same clerk entered and approved the change. The warning was only in the chat reply.
- **The stuck orders agent:** no list of cases to hand over, no test for handing over, and no way to switch it off.
- **The order tracking stories:** nothing showed which part of the call a story came from.
- **The instant transfer documents:** all the gaps the marking points ask for were found. Most of the decisions didn't say who should make them.

## What was missed with a skill

- **Stuck orders agent:** it noted that nobody has checked how often the right reason is picked today, and didn't ask for that to be measured.
- **Refund agent:** it said what would have to change before the agent gets more freedom, and gave no results that would support it.
- **Missed engineer visits:** the check on priority slots was kept, but the page didn't say what it is there to stop. The script now prints that for every control. The score is from before the fix.
- **Contactless limit:** no marking point was missed, but the page says US-05 has a £50 limit. That story only says "small amounts". Leaving it unchanged was still right.
- **Instant transfers:** no marking point was missed here either. The answer without the skill asked whether the fraud check fits inside the 7 seconds, and the answer with the skill didn't.
- **Repair service:** the answer says neither region got worse, where the marking point wanted "both improved". The rises are small enough to be chance, so the answer was more careful than the marking point.

## How far to trust this

- One run per case is a small test. Another run could move any score by a point or two.
- The marking points describe what the skills are meant to do, so they lean towards the skills.
- `requirements-check` made almost no difference to the score. Its cases are short documents that Claude can hold in one reading. What it adds is a line and an exact quote for every finding, both checked by a script, and the questions sorted by person. Whether it finds more in long documents hasn't been measured.
- The first five skills were corrected after a first round on these same cases, mostly where the scripts were awkward to use. The first versions of `call-to-stories`, `process-review`, `project-status-check` and `agent-brief` scored 78 of 79, the final versions 76 of 79, and Claude without them 67 of 79. The corrections made the skills easier to use and did not raise the score.
- Two `metric-check` cases were replaced after the first round, because the reference page gave their answers away. Its scores come from the new cases.
- `requirements-check` was marked once. After that its tables were tidied, a kind of finding was added for questions that no document answers, and a few sentences and one example in its instructions were changed. One marking point had a wrong detail about the £150 total, which was corrected. Both answers meet the corrected point.
- Claude did well without help on many of these. The bigger difference is in what comes with the answer: the line each story came from, the rule behind each colour, and a script that anyone can run again.

The cases are laid out for Claude Code's own test command:

```
claude plugin eval . --scaffold --allow-tools Bash Write Edit --runs 1 --no-publish
```

`--scaffold` copies each case's files into place and `--no-publish` keeps the report on your computer. The command uses your own Claude account and has a cost.
