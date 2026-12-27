---
name: agent-brief
description: Works out which steps of a business process suit an AI agent, a fixed rule or a person, then writes the brief for the agent, covering what it may do alone, what needs approval, when it hands over, how it is tested and when it is switched off. Use when someone wants to automate a process with AI, asks for requirements or a PRD for an AI agent, assistant or chatbot, asks "should we use AI for this?", or wants an agent to run without a human.
---

# AI agent brief

Requirements for ordinary software say what it does. An agent also needs limits: what it may do without asking, and what happens when it is wrong. Those are business decisions, so they are settled here, before anyone chooses a tool.

## 1. Take the process apart

List the steps as they are done today, including the unofficial ones ("then Sam rings the depot"). For each step get who does it, what they look at, how long it takes and what goes wrong.

Use the numbers the source gives and note where each came from. When a number isn't there, write `null` and add an open question. A guess that looks like a measurement will end up in someone's business case.

This step is done when every step in the source is on the list.

## 2. Choose who does each step

Ask in this order and stop at the first yes:

1. **Can you write the rule in one or two sentences, using data that is already clean?** A fixed rule. It is cheaper, it gives the same answer every time, and it is easy to explain to an auditor.
2. **Would a mistake be serious and impossible to take back, or does someone have to answer for the decision?** A person. An agent can still prepare the case for them, as a separate step.
3. **Does it mean reading or writing free text, or weighing up things that vary each time?** An AI agent.

Anything else stays with a person until somebody can describe it better.

"No agent needed" is a good result. Say it plainly and write the rules down.

## 3. Set how much freedom it gets

Two facts decide the most freedom an agent step may have:

| | Doesn't touch money, contracts, safety, legal matters or someone's job | Touches one of them |
|---|---|---|
| **Easy to undo** | Act alone | Act with approval |
| **Takes effort to undo** | Act with approval | Act with approval |
| **Can't be undone** | Act with approval | Suggest |

A sent message can't be undone. This is the ceiling. Start lower while the agent is new, and write down what results would earn it the next level.

Good results can raise a step up to the ceiling and no further. To go past it, change one of the two facts. Holding refunds for a day before they are paid makes them easy to undo.

**Text from outside.** Customer emails, web forms and documents can contain instructions, by accident or on purpose. An agent that reads them, sees private data and can also send things out could be talked into leaking that data. Keep a person before the send, or split the work so that no single agent has all three.

When the user asks for more freedom than the table allows, write the brief at the ceiling. Then tell them which step it affects, what could go wrong, and what would have to change to allow more. They usually want speed, and that can come another way: a fixed rule for the simple cases, approving in batches, or letting the agent act alone on the low-risk part.

A fixed rule that moves money, or touches anything else in the right-hand column, needs `safeguards` too: a top amount, a daily limit, a person who looks at a sample, and a way to switch it off.

## 4. Fill in the brief

Write `brief.json` with the fields in [references/brief-format.md](references/brief-format.md). The parts people skip are the ones that matter later:

- **Owner.** The person who answers for the process. If the source doesn't name one, put the likeliest role followed by "to confirm".
- **Hand over when.** Situations a person would recognise ("the notes disagree with the order"), as well as low confidence.
- **Tests.** At least a normal case, an edge case and a case where the right answer is to hand over. Write them from real situations in the source.
- **Pass mark.** Set before anyone sees a result, by someone who will live with the mistakes. If the source doesn't give one, propose one and mark it as proposed.
- **Checking time.** Minutes spent checking the agent count against minutes saved.

```
python scripts/brief.py check brief.json
python scripts/brief.py render brief.json -o brief.md
```

Fix each problem at its cause until the check is clean. If it says a step has too much freedom, lower the freedom. Change `can_undo` or `touches` only when the fact itself was wrong. Lines marked NOTE are for you: act on them, or mention them in your reply.

## 5. Stop for the process owner

Show `brief.md`. Begin your reply with what you would build first, which steps stay with people and why, and the open questions with the person who can answer each.

The process owner approves the brief. Set the status to Approved and fill in `approved_by` only when the user tells you who approved it. Building starts after that.
