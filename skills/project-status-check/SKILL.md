---
name: project-status-check
description: Works out a project's red, amber or green status from milestone dates, spend, the RAID log and audit evidence, compares it with the status people reported, and shows what changed quietly since last week. Use for weekly or monthly status reports, steering group packs, RAG ratings, RAID log reviews, PMO or audit-readiness checks, and whenever someone asks whether a project is really on track.
---

# Project status check

A status colour is a claim, and claims in status reports drift towards Green. Here each colour comes from a date, an amount or a count, so two people with the same files get the same answer. A person can still overrule a colour, with a name and a reason beside it.

## 1. Put the project's facts into files

The script reads one folder. [references/files.md](references/files.md) gives the columns and a template for each file.

| File | Needed | Holds |
|---|---|---|
| `project.json` | Yes | Report date, budget, colours set by hand, colours that were reported |
| `milestones.csv` | Yes | Planned, forecast and actual dates |
| `raid.csv` | Yes | Risks, assumptions, issues, dependencies |
| `changes.csv` | If there is one | Change requests and who decided them |
| `evidence.csv` | If there is one | What an auditor would ask for, and where it is filed |

When the facts arrive as an email, a slide or a spreadsheet, copy them into these files. Leave a cell blank when the source doesn't give the value, and work on copies so the originals stay as they were sent.

Put the colours people reported under `reported`. If last week's files exist, keep them in a separate folder.

## 2. Work out the colours

```
python scripts/status.py <folder> --previous <last week's folder> --json status.json
```

The limits are in the script (14 days late, 10% over budget, risk score 6, evidence 90% and 75%). If the organisation has its own, pass them with `--limits limits.json` and say in the report which ones were used.

Read the result with these three ideas in mind:

- **Not known is an answer.** A missing date or amount gives "Not known", and it stops the overall colour from being Green. Report it as it is and ask the owner for the value.
- **A planned date that moves without an approved change** hides a delay. The script measures against the earlier date until a change is approved.
- **An open item that vanishes** from the RAID log keeps counting until someone confirms that it was closed.

## 3. Ask before you conclude

Each line marked `check`, each gap and each difference is a question for a named owner. There is often an ordinary reason: a risk was merged into another, or an approval is sitting in someone's inbox. Write the question neutrally, for example: "R03 was open last week and isn't in this week's log. Was it closed, and who agreed?"

When the user can answer, ask them now. Otherwise the questions go into the report.

## 4. Write one page

```markdown
# <Project>: status at <report date>

**<Overall colour>.** <One or two sentences: what decides the colour, and what it means for the end date or the money.>

| Area | Status | Why |
|---|---|---|

## Where this differs from what was reported
## What changed since last week
## Decisions needed
| Decision | From whom | By when | If we wait |
|---|---|---|---|
## Questions for owners
## Audit evidence
```

- Keep every colour exactly as the script gave it. If one looks wrong, the cause is in the files or the limits, so fix it there and run the script again.
- Leave out a section that has nothing in it, except "What changed since last week". If there were no earlier files, say that it wasn't checked.
- A reason set by hand can go stale. If scope says "no change this week" and the change log has one, ask about it.
- When the page goes to a sponsor or a steering group, move "Questions for owners" into your reply. Those are for the project manager to chase first.
- The files rarely list decisions. Work them out from what is late, over budget or unapproved, and mark each one as proposed.
- "If we wait" is the cost of not deciding. Take it from the files. When they don't say, write "to be confirmed with <owner>".

## 5. Stop for the project manager

Give the project manager the file and a short summary: the overall colour, what differs from the reported one, and what you need confirmed before it goes out. They decide.

When they overrule a colour, add an entry to `overrides` in `project.json` with the area, colour, reason, name and date, then run the script again. The report shows both colours: the one worked out, and the one they chose with their reason. An override without a name and a reason is refused.
