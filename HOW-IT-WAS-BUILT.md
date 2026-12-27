# How the skills were built

These six skills were built in December 2026 with Claude Code. This page covers the idea behind them, one skill from start to finish, the decisions, the tests, and what went wrong on the way.

## The idea

AI writes well, so a wrong answer looks as good as a right one. A story can carry a time limit that nobody asked for. A status can say Green because someone said the money was fine.

So every skill follows the same path. Claude does the work, a script checks what can be counted, and a person decides.

```mermaid
flowchart LR
    A[Read the source] --> B[Do the work]
    B --> C{Script checks it}
    C -->|Problem found| B
    C -->|Clean| D[A person decides]
```

## What a skill is made of

A skill is a folder. Claude reads the short description of every skill it has, and opens the one that fits the request.

| Part | What it does | In `call-to-stories` |
|---|---|---|
| `SKILL.md` | The working method in plain English, with a point where each step counts as done | How to sort a call, the format for a story, when to stop |
| Script | Checks what can be counted | Looks for every number and quote in the call |
| Reference pages | Extra knowledge, opened only when it's needed | The gaps that calls about telecom orders usually leave |

Writing a `SKILL.md` is close to writing a procedure for a new colleague. It says what to do, what a finished step looks like, and what to do when a fact is missing.

## One skill, from start to finish

The example is [a made-up call about tracking fibre orders](evals/stories-order-tracking-call/files/transcript.txt). Tom runs the contact centre and wants the page to load quickly:

> **Analyst:** How quickly?
> **Tom:** I don't know. Quick. Like any normal website.

1. **Sort.** Tom gave a need and no number, so the number becomes a question for Tom.
2. **Write.** The story says the stage is shown "within a time limit to be confirmed", and points to that question.
3. **Check.** Suppose the story had said "within 3 seconds". The script looks for that number in the call, doesn't find it, and stops:

   ```
   PROBLEM  US-01 AC3: the number 3 was not said in the call. Ask, or tag it to an open question
   ```

4. **Read again.** A quote can be exact and still not support the story, and a script can't see that. So a second agent gets the call and the stories, without the first one's reasoning. It looks for anything missed, invented, settled too early, answered by the wrong person or impossible to test.
5. **Stop.** The stories stay a draft until a person approves them. Exporting them for Jira before that is refused:

   ```
   Not exported: the stories are still a draft. A person has to approve them first
   ```

The same call has a disagreement. Priya wants 24 hours' notice when a visit moves, Tom wants 48, and nobody settles it. The skill writes one question with both answers in it. [The finished stories are here](examples/stories-order-tracking-call/stories.md).

## The steps

1. **Look at what already exists.** Public collections cover templates and frameworks well, so these skills concentrate on checking the work. [CREDITS.md](CREDITS.md) lists what each collection contributed.
2. **Start from an expensive mistake.** Each skill is built around one or two:

   | Skill | The mistake |
   |---|---|
   | `call-to-stories` | A story nobody asked for, or a request that was mentioned once and missed |
   | `requirements-check` | A requirement that gets lost or changed between one document and the next |
   | `process-review` | A step removed because it looked like delay, when it was the only thing stopping a loss |
   | `project-status-check` | A Green that the dates and the money don't support |
   | `metric-check` | A correct number used for the wrong decision |
   | `agent-brief` | An AI agent with more freedom than anyone agreed to |

3. **Split judgement from counting.** If two people with the same files should get the same answer, it goes in the script. Everything else goes in the instructions.
4. **Test the scripts.** 94 tests run on every upload.
5. **Try each skill on realistic work.** 18 test cases were each run twice, once with the skill and once without.
6. **Mark the answers blind.** They were shuffled and marked by a separate Claude session that wasn't told which was which. With the skills, 114 of 118 points were met. Without them, 103.
7. **Correct and run again.**

This way of working is called agentic coding. Claude Code wrote the instructions, the scripts and the tests from requests in plain English, ran them, and fixed what failed. People decided which roles and tasks to cover and when to publish.

## Decisions, and the reasons

| Decision | Reason |
|---|---|
| A script does the checking | It gives the same answer every time, and anyone can run it again |
| "Not known" is an allowed answer | A missing budget figure would otherwise turn into a Green |
| Questions are shown before stories | They are what the client has to answer, and they are easy to miss under a page of finished text |
| The limits can be changed in one file | 14 days late is reasonable for one organisation and far too much for another |
| Overruling a colour needs a name and a reason | The report then shows both colours and who decided |
| "No agent needed" is a good result | A fixed rule costs less and is easier to explain to an auditor |

## What went wrong

- **Two test cases gave away their own answers.** The answers were in a reference page of `metric-check`. Both cases were replaced, and the scores come from the new ones.
- **Correcting the skills didn't raise the score.** Four of them met 78 of 79 points at first and 76 of 79 after the corrections. Claude without them met 67. The corrections made the scripts easier to use.
- **One skill barely beat plain Claude.** `requirements-check` met 21 of 21 points, against 20 of 21 without it. What it adds is the line and the exact words behind every finding.
- **A control was kept with no reason given.** In the case about missed engineer visits, the new process kept a check without saying what it stops. The script now prints the reason for every control.
- **The tests failed on GitHub at first.** Its newest machine doesn't offer Python 3.9, so the tests now run on the version before it.

[The results page](evals/RESULTS.md) has every score and how far it can be trusted. One run per case is a small test.

## Try it yourself

You need Python 3.9 or newer. Download this repository and open a terminal in its folder.

**See a Green turn Amber.** The project was reported as Green. The script works out Amber from the dates, the spend and the risks:

```
python skills/project-status-check/scripts/status.py evals/status-reported-green/files/week-08
```

**Make the limits stricter.** Save this as `limits.json`:

```json
{"days_late_amber_up_to": 5, "over_budget_amber_up_to_pct": 5}
```

Run the command again with `--limits limits.json` at the end. The same project is now Red, because it is 7 days late and 5.5% over budget.

**Plant a mistake.** In `examples/stories-order-tracking-call/stories.md`, change "within a time limit to be confirmed" to "within 3 seconds". Then run:

```
python skills/call-to-stories/scripts/stories.py check examples/stories-order-tracking-call/stories.md evals/stories-order-tracking-call/files/transcript.txt
```

The script names the story, the line and the number that nobody said.
