---
name: call-to-stories
description: Turns a client call, meeting transcript or workshop notes into user stories with acceptance criteria, where every story, number and quote traces to the line it came from and anything vague or disputed becomes a question for the client. Use when someone shares a transcript, call notes or meeting notes and asks for user stories, requirements, acceptance criteria, backlog items or Jira tickets, even if they only say "write this up for the dev team".
---

# Client call to user stories

A story is only as good as what the client said. The two costly mistakes are writing something nobody asked for, and missing something a person mentioned once in passing. This skill traces in both directions: each story back to a line, and each request line forward to a story, a question or a reason for leaving it out.

Line references such as L12 are the line numbers of the transcript file. `python scripts/stories.py number <transcript>` prints them. If the call was pasted into the chat, save it as a text file first, word for word.

## 1. Read the whole call before writing

Work out who has the authority to decide each topic. Then sort every line where someone asks for, rules out or limits something:

| What happened in the call | Where it goes |
|---|---|
| A clear need, from someone who can decide it | A story |
| A number or a rule nobody could give | An open question, addressed to the person who can answer |
| Two people gave different answers and nobody settled it | An open question that states both answers |
| The decision maker changed their mind and confirmed it | The later answer, recorded under Decisions |
| Something wanted for later | Out of scope |
| Someone asked for a screen part, such as a dropdown | A story about the job they do with it. Keep the screen idea as a note |
| Small talk, or a line that only repeats another | Not used |

Read asides twice. People raise billing, legal and safety points briefly, often on their way out of the call, and these cost the most when they are missed.

This step is done when every request line has a place in the table.

## 2. Write the draft

Save it as `stories.md` in this format. The script reads it, so keep the labels as they are.

```markdown
# User stories: <topic>

Status: Draft
Approved by:

## US-01 <short title>
- Priority: Must
- Source: L9, L13-L15
- Quote: "exact words from those lines"

As a <role>, I want <need>, so that <reason>.

Acceptance criteria
- AC1 [L9]: Given <situation>, when <event>, then <result someone can check>.
- AC2 [Q1]: Given ..., when ..., then <result, with "time limit to be confirmed" in place of the number>.

## Open questions
- Q1 [L10-L12]: For <name or role>: <question>

## Decisions
- D1 [L15-L17]: <what was decided, and by whom>

## Out of scope
- O1 [L35-L37]: <what, and when it might come back>

## Not used
- N1 [L5, L40]: <why>
```

- **Priority** is Must, Should or Could when the call supports it. Otherwise write "Not agreed" and let the client choose.
- **Numbers** come from the call. When the user asks you to fill the gaps, put your suggestion inside the open question ("Suggested: 5 working days"), then use it in a criterion tagged with that question. The reader can then see it is a suggestion.
- **Personal details** stay in the transcript. Write "a customer", and choose a quote that has no name, phone number or address in it.
- **Thin notes** give mostly questions. Two sound stories and nine questions are worth more than eleven guesses. Say so plainly and put the questions first in your reply. When the notes give no purpose for a story, write "so that <purpose to be confirmed>" and ask.

If the call is about ordering, installing or changing a telecom service, read [references/telecom-orders.md](references/telecom-orders.md) for the gaps that calls about orders usually leave. Use it to write questions. It is not a source for stories.

## 3. Run the check

```
python scripts/stories.py check stories.md <transcript>
```

Fix each problem at its cause and run it again until it is clean. When a line is flagged as an unused request, decide where it belongs. The script only knows the usual request words, such as "need" and "want", so a complaint like "too slow" is yours to catch. Send it to "Not used" only with a true reason.

## 4. Get a second reader

The script can prove that a quote exists. It cannot tell whether the story means what the client meant. Give the transcript and `stories.md` to the `story-reviewer` agent if it is available, or to a fresh agent with the instructions in [references/review.md](references/review.md). Send the two files only, without your reasoning, so that it reads the call for itself. If the call holds a customer's personal details, send a copy with those blanked out and the line numbers unchanged.

If no other agent is available, reread the call from the top against those instructions and say in your reply that you did the review yourself.

Fix what you agree with. Put real disagreements in front of the user.

## 5. Stop for approval

Show the user, in this order: the questions to send to the client, the decisions you recorded, anything the reviewer disputed, then the stories. Leave the status as Draft.

A person approves. When the user says the stories are approved, write their name after "Approved by", set the status to Approved and export:

```
python scripts/stories.py export stories.md <transcript> -o stories.csv
```

The export refuses a draft. The CSV has the columns Jira's importer asks for: Summary, Issue Type, Priority, Description and Labels. Criteria that still depend on a question are marked "not confirmed" and the question goes with them.
