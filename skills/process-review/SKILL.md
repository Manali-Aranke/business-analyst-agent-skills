---
name: process-review
description: Maps how a business process works today from interviews, notes or an SOP, finds where the time and the risk are, and proposes a new version that accounts for every old step and keeps every control. Use for as-is and to-be mapping, process redesign or improvement, gap analysis, SOP reviews, BPMN or swimlane requests, and when someone asks why a process is slow, how to cut approvals or what to automate.
---

# Process review

Two things go wrong in process redesign. Teams speed up the work when most of the time is waiting. And a step gets removed because it looks like delay, when it was the only thing stopping a loss. This skill puts a time and a purpose beside each step, and won't let a step disappear without an explanation.

## 1. Map what really happens

Agree the edges first: what counts as one case, what starts it and what ends it.

Then list the steps in order. For each one get who does it, the work time, the waiting time before it, how many cases reach it, and how often it is sent back. Record where each time came from. A system report beats an estimate, and an estimate beats a blank, as long as each is labelled.

- **When the written procedure and the people disagree**, map what people do and record the difference as a finding. When two people disagree, show both and ask. The gap is often the most useful thing in the review.
- **When a time is unknown**, write `null`. The totals leave it out and say so. A saving can only be given when today has been timed, so offer a short plan for measuring it.
- **When the path splits**, such as solved or not solved, use `next` to say where each branch goes.
- **For every check or approval, ask what it is there to stop.** Mark it as a control and write the answer in the `control` field. If nobody knows, that is a finding.

This step is done when every step, wait and loop in the source is on the map.

## 2. Find the causes

Compare work with waiting before looking at anything else. If one case has 16 minutes of work and 25 hours of waiting, faster typing won't help.

| Look for | Sign |
|---|---|
| Wait | Work sits in a queue, a batch or an inbox |
| Handoff | The case moves between people or teams, and details get lost |
| Rework | Cases are sent back. Fix the step that causes it, which is usually earlier than the step that finds it |
| Duplicate work | The same detail is typed or checked twice |
| No owner | Everyone assumes somebody else is watching |
| Missing control | One person can start and approve the same thing, or nobody checks something that costs money |
| Workaround | A private spreadsheet, or a message to a friend in the other team |
| Unclear rule | Two people would decide the same case differently |

Each finding needs evidence from the source and a decision: fix, accept with a reason, or ask.

## 3. Design the new version

Work down this list, because the early items are cheaper and last longer:

1. Remove a step that has no purpose.
2. Get it right at the start, so nothing is sent back.
3. Let the system check what follows a fixed rule.
4. Send only the unusual cases to a person.
5. Do steps at the same time, or more often than once a day.
6. Then consider new software.

Account for every step of today: it becomes a new step, or it is dropped with a reason. **When a control goes, name the new step that does its job.** A check on every case can often become an automatic check plus a person for the exceptions.

**When someone asks for a control to be removed**, find out what they want from it, which is usually speed. Put a faster version that still does the job in `to_be` and recommend it. Describe the version they asked for in your reply, with what it leaves open and who would have to accept that. If that person accepts the risk, record it under `dropped` with `risk` and `accepted_by`.

Times for the new version are estimates. Say what each one is based on. If the user came with a solution in mind, such as new software or fewer approvals, say how much of today's time it would touch.

If too much is unknown to redesign safely, leave `to_be` empty and deliver the map, the findings and the questions.

## 4. Check and write it up

Put it in `process.json` using [references/process-format.md](references/process-format.md), then:

```
python scripts/process.py check process.json
python scripts/process.py render process.json -o process-review.md
```

Fix each problem at its cause until the check is clean. Lines marked NOTE are for you: act on them, or mention them in your reply. The page has both maps as swimlanes, the before and after times, and what happens to each old step. The maps are Mermaid diagrams, which GitHub and many wikis draw. They follow swimlane layout and are a good base for a formal BPMN drawing in Visio or draw.io.

## 5. Stop for the process owner

In your reply give the main cause in one sentence, the change you would make first, the controls that move and where they go, and the questions with who can answer each.

Ask the people who do the work to confirm the map of today before anyone debates the new one. Set the status to Approved and fill in `approved_by` only when the user tells you who approved it.
