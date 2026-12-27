# Six Claude skills for business analysts, process consultants and program managers

A skill is a folder of instructions and scripts that Claude reads when a task calls for it. These six cover everyday work in these roles: writing stories after a client call, comparing requirement documents before sign-off, reviewing a process, reporting project status, checking a number before it goes on a slide, and deciding what an AI agent should be allowed to do.

In each one Claude does the work, runs a script that checks it, fixes what the script finds, and then stops for a person to approve.

| Skill | Ask for it when | What the check catches | Useful to |
|---|---|---|---|
| [`call-to-stories`](skills/call-to-stories/SKILL.md) | You have a call transcript or meeting notes and need user stories | Numbers nobody said, quotes that were changed, requests that were missed | Business analyst |
| [`requirements-check`](skills/requirements-check/SKILL.md) | Requirements are about to be signed off, or one of them has changed | Requirements that were dropped on the way, documents that disagree, stories nobody asked for | Business analyst, program manager |
| [`process-review`](skills/process-review/SKILL.md) | A process is slow, or someone wants to change it | Steps that disappear without a reason, controls that nobody took over | Process consultant, business analyst |
| [`project-status-check`](skills/project-status-check/SKILL.md) | You need a red, amber or green status | A Green the dates don't support, and dates, risks or budgets that changed quietly since last week | Program manager |
| [`metric-check`](skills/metric-check/SKILL.md) | A number is about to go on a slide or into a decision | Counts used as rates, samples that are too small, totals that moved because the mix changed | Associate product manager, business analyst |
| [`agent-brief`](skills/agent-brief/SKILL.md) | Someone wants to automate work with AI | Too much freedom for the agent, no test for handing over, no way to switch it off | Associate product manager, process consultant |

## Try one

In Claude Code:

```
/plugin marketplace add Manali-Aranke/business-analyst-agent-skills
/plugin install business-analyst-skills@manali-aranke
```

Then download this repository, open the folder `evals/status-reported-green/files` in Claude Code and ask:

> Here's our project folder for week 8. The PM has us at Green overall. Can you write the one-page status for Tuesday's steering group?

The files say Amber. [This is the page Claude wrote](examples/status-reported-green/status.md).

In the Claude app, zip one folder from `skills` and upload it as a custom skill. The scripts need Python 3.9 or newer and no extra packages.

## What happens inside

Here is `call-to-stories` on [a made-up call about fibre orders](evals/stories-order-tracking-call/files/transcript.txt):

1. Claude reads the whole call and sorts every request into a story, a question, a decision, or out of scope.
2. It writes the stories. Each one carries the line it came from and the words that were said.
3. A script compares the stories with the call. If a story says "within 3 seconds" and nobody said 3 seconds, the script stops there.
4. A second agent reads the call without seeing the first one's reasoning, and looks for what was missed or misread.
5. Claude shows the questions first, then the stories. They stay a draft until a person approves them, and only then can they be exported for Jira.

The others follow the same order: read, do the work, check it with a script, stop for a person.

## Do they help?

Each of the 18 test cases was run once with the skill and once without it. A separate Claude session marked the shuffled answers without being told which was which.

| | Without | With |
|---|---|---|
| Points met | 103 of 118 | 114 of 118 |

Claude did well on many cases without help. The skills made the most difference where a mistake is expensive: a budget called Green with no figures behind it, a fraud check that dropped out of a process, an AI agent with no way to switch it off. They made the least difference on short requirement documents, where Claude found nearly everything by itself. It was a small test, and [the results page](evals/RESULTS.md) lists what each side missed and how far the scores can be trusted.

## Limits

- The scripts check what can be counted: dates, sums, quotes, missing steps. They can't tell whether a story is what the client meant, whether two sentences contradict each other or whether a risk was rated fairly. That is why each skill ends with a person.
- The limits for amber and red (14 days, 10% over budget and so on) are defaults. Change them in `limits.json` to match your organisation.
- Read a transcript for personal details before you share it with any AI tool, and follow your company's rules on what may be shared.
- Every company, person and project in the test cases is made up.

## What is in the folders

| Folder | Contents |
|---|---|
| `skills` | The six skills. Each has a `SKILL.md`, a script and reference pages |
| `agents` | The second reader for `call-to-stories` |
| `evals` | 18 test cases with their files and the points each answer is marked on |
| `examples` | What Claude wrote for each test case with the skill. Nothing was edited by hand. The three process pages were printed again from the same data after the controls section was added, and two of the requirements pages after their tables were tidied |
| `tests` | Tests for the six scripts. Run them with `python -m unittest discover -s tests` |

## How it was made

The skills were built with Claude Code. [How the skills were built](HOW-IT-WAS-BUILT.md) follows one of them from start to finish, with the decisions, the tests and what went wrong.

Other public skill collections were studied first, and [CREDITS.md](CREDITS.md) says what each one contributed. No text or code was copied.

MIT licence. More of my work: [manaliaranke.vercel.app](https://manaliaranke.vercel.app)
