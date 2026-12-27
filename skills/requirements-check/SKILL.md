---
name: requirements-check
description: Compares requirement documents with each other, from business case or project brief to BRD, FRD, user stories and test cases, and finds what was dropped, what contradicts, what was added without a requirement and what a change affects. Use before a requirements sign-off or sprint planning, for traceability or an RTM, when someone asks whether the documents or stories line up or are complete, and when a requirement changes and someone asks what else has to change.
---

# Requirements check

Requirements get copied from one document to the next, and each copy is a chance to lose one or change it. Reading each document on its own doesn't show this, because each one makes sense by itself. This skill follows every requirement forward and back, then compares the wording at each step.

## 1. Line up the documents

Put them in order from the need to the test, such as business case, BRD, FRD, stories, tests. For each one note the version, the date and whether it was approved. Look for a decision log or change requests as well, because they settle which of two answers is current.

```
python scripts/reqs.py scan brd.docx frd.docx stories.xlsx
```

This lists the numbered items, numbers used more than once, tracing rows and every line with a figure. `python scripts/reqs.py lines <file>` prints a document with line numbers. The script sits in this skill's folder, so give its full path when you work from the documents' folder. It reads Word, Excel, CSV and text files. Save a PDF as text first.

Read every document from start to end as well. Requirements also sit in introductions, notes and exception lists, where they have no number.

## 2. Trace each requirement

Write `trace.json` beside the documents, using [references/trace-format.md](references/trace-format.md). There are two ways to do it, and one file can use both:

- **Links**, when both documents number their requirements: FR-04 comes from BR-02.
- **Topics**, when they don't: one row for each thing that could be built or tested on its own, with its place in every document. Fifteen to forty rows are enough for most projects.

Connect two items only when the later one delivers some of the earlier one, **and decide that by comparing what they say**. A weak link hides a gap. A tracing table in the documents is a claim to test: it may point at the wrong item, or at one that covers half of the requirement.

An item with nothing after it is either a gap or something left out on purpose. It is only on purpose when a document says so.

This step is done when every requirement in every document has a link or a topic, a finding, or a stated reason for stopping.

## 3. Compare the wording

Go along each chain and read the items side by side:

| Look for | Example |
|---|---|
| Different figures for the same thing | Delivery in 3 days in one document, 5 days in the next |
| A rule that got stricter or looser | "Returns within 30 days" turns into "within 30 days with a receipt" |
| Half a requirement | The rule covers phone and web, and the story covers web |
| The unhappy path missing | The parcel is delivered, and nothing says what happens when nobody is home |
| Order that changed | The address is checked before the order in one place and after it in another |
| One number used for two things | FR-12 is a report in one table and a statement in another |
| Something nobody asked for | A story with no requirement behind it |
| Words nobody can test | "Quickly", "where appropriate", "user-friendly" |

Before you call two figures a conflict, check that they measure the same thing. Time to answer and time to repair are different measures. A 2 hour limit for one team can be its share of an 8 hour total. When there is a good reason, record it with `differs_because`.

## 4. Decide what kind of problem each one is

| Group | When |
|---|---|
| `settle` | Somebody has to choose. Say what it could cause, and what to ask the person who can decide |
| `fix` | A decision, an approved change or an approved higher document already gives the full answer. Name it as the basis |
| `tidy` | Nobody would build the wrong thing because of it |

**A later date doesn't make a document right.** If nothing on file settles which answer is current, it goes in `settle`, even when one looks more likely. You can say which one you would expect and why.

**The page holds what the documents show.** A point that rests on your own knowledge, such as what a regulation says, goes in your reply as something to verify, with who could do it.

Keep small points few, and put points of the same kind in one finding. When the documents line up, say so in the first sentence and stop there. A long list of style points hides the finding that would have cost money.

## 5. Check and write it up

```
python scripts/reqs.py check trace.json
python scripts/reqs.py render trace.json -o requirements-check.md
```

Fix each problem at its cause until the check is clean. NOTE lines are for you: look at each, and either act on it or leave it. The page starts with your summary, then the findings by group, the questions by person and a table of how the requirements connect.

## When a requirement changes

Someone may ask what a change affects. First confirm that the change was approved, and by whom. A proposed or rejected change alters nothing yet. For this, `trace.json` only needs the documents and the links around the item that changes. Then:

```
python scripts/reqs.py impact trace.json BR-04 --old 5,000
```

This prints everything linked to the item, and every line that still has the old value, linked or not. A number is found in other forms too, so 30 also finds "30.00" and "thirty". Open each one and decide. The same figure can belong to a different rule. A test just above the old limit may need a new value even though it never states the limit. Report it like this:

```markdown
**<One sentence: the change, who approved it, and how much has to be updated.>**

| Item | Where | Now | Change to |
|---|---|---|---|

## Checked and unaffected
- <item, and why, when a reader could expect it to change>

## Questions
- For <who>: <question>
```

## 6. Stop for the owners

Leave the documents as they are. They have owners and versions, and a quiet correction in one of them starts the next mismatch. Edit one only when the user asks you to.

In your reply say whether the documents are ready for what the user wants to do next, the one or two things to settle first and who can settle them. Whether to sign off is their decision.
