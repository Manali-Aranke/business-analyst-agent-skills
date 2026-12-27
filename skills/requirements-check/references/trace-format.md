# The trace file

`trace.json` sits in the same folder as the documents. The script finds the numbered items by itself, so you write the links, the requirements that have no number, and the findings.

## A small example

**`brd.md`**

```
# Business requirements, version 1.2
BR-01 A customer can cancel a standing order up to 5 pm on the day before it is due.
BR-02 The customer gets a text message when a standing order is cancelled.
BR-03 Branch staff can cancel for a customer who can't use the app.
Changing the amount of a standing order is planned for release 2.
```

**`frd.md`**

```
# Functional requirements, version 1.0
FR-01 Cancel button on each standing order. It is switched off after 3 pm on the day before the due date.
FR-02 Send a text message when a standing order is cancelled.
FR-03 Show the customer's three most recent payees on the home screen.
```

**`trace.json`**

```json
{
  "project": "Standing orders",
  "summary": "The functional requirements aren't ready to build from. The cut-off time differs between the two documents, and cancelling in a branch has been dropped.",
  "documents": [
    {"id": "BRD", "name": "Business requirements", "file": "brd.md", "version": "1.2", "ids": ["BR"]},
    {"id": "FRD", "name": "Functional requirements", "file": "frd.md", "version": "1.0", "ids": ["FR"]}
  ],
  "items": [
    {"id": "BRD-amount", "at": "BRD L5", "text": "Change the amount of a standing order"}
  ],
  "links": [
    {"items": "FR-01", "from": "BR-01"},
    {"items": "FR-02", "from": "BR-02"}
  ],
  "left_out": [
    {"items": "BRD-amount", "reason": "Planned for release 2", "at": "BRD L5"}
  ],
  "findings": [
    {
      "id": "F1", "kind": "conflict", "group": "settle", "items": ["BR-01", "FR-01"],
      "what": "The last time to cancel is 5 pm in one document and 3 pm in the other.",
      "effect": "Customers who cancel between 3 pm and 5 pm would still be charged.",
      "ask": "Is the cut-off 5 pm, or does the payment run need 3 pm?", "for": "Payments operations lead",
      "evidence": [
        {"at": "BRD L2", "quote": "up to 5 pm on the day before"},
        {"at": "FRD L2", "quote": "switched off after 3 pm"}
      ]
    },
    {
      "id": "F2", "kind": "missing", "group": "settle", "items": ["BR-03"],
      "what": "Nothing in the functional requirements lets branch staff cancel.",
      "effect": "Customers without the app would have no way to cancel.",
      "ask": "Is cancelling in a branch still in this release?", "for": "Product owner",
      "evidence": [{"at": "BRD L4", "quote": "Branch staff can cancel for a customer"}]
    },
    {
      "id": "F3", "kind": "added", "group": "settle", "items": ["FR-03"],
      "what": "Recent payees on the home screen has no business requirement behind it.",
      "effect": "Time goes into something nobody has asked for.",
      "ask": "Who asked for recent payees, and is it part of this project?", "for": "Product owner",
      "evidence": [{"at": "FRD L4", "quote": "three most recent payees"}]
    }
  ]
}
```

## When the documents have no numbers

Use topics. Give the lines or the item numbers for each document that covers the topic, and leave out a document that doesn't. The check then reports where a topic stops, starts late or changes its figures.

```json
{
  "topics": [
    {"name": "Cancel a standing order", "where": {"BRD": "L2", "FRD": "FR-01", "US": "US-01 to US-03"}},
    {"name": "Cancel in a branch", "where": {"BRD": ["L4", "L9-L11"]}}
  ]
}
```

A finding about a topic names it under `items`, such as `"items": ["Cancel in a branch"]`. The kind has to match the problem: a gap is answered by missing, added, id or stale, and figures that differ by conflict, stale, id or error.

## Fields

| Field | What to put in it |
|---|---|
| `documents` | In order from need to test. `ids` holds everything in front of the number, such as `BR`, `NFR` or `FR-PAY`. Leave it out when a document has no numbers. When one file holds both business and functional requirements, list it twice, once for each kind. Add the decision log only if other documents should trace to it |
| `items` | Requirements without a number, and any that share one. Give each an `id` of your own, the place (`at`) and a short `text`. A range such as `BRD L40-L46` takes in the whole passage |
| `topics` | `name`, and `where` with the place in each document: lines, item numbers or a list of both. Add `differs_because` when the figures differ for a good reason |
| `links` | `items` is one number, a list, or a range such as `US-01 to US-06`. `from` is one or more items in earlier documents. Add `differs_because` when linked figures differ for a good reason |
| `left_out` | Items that stop on purpose, the `reason`, and the place that says so |
| `starts_here` | Items or topics that rightly begin in a later document, such as uptime targets that first appear in the BRD, and the `reason` |
| `findings` | Number them in the order settle, fix, tidy. `kind` is conflict, missing, added, id, unclear, stale, error or open. Use open for a question that no document answers. `group` is settle, fix or tidy |
| `rows` | The document whose items become the rows of the last table. When you leave it out, the first document is used, or the second if the first is much shorter |

## What each finding needs

| Group | Fields |
|---|---|
| All | `id`, `kind`, `group`, `items`, `what`, and `evidence` with `at` and an exact `quote`. A conflict or a stale item needs evidence from both sides |
| `settle` | `effect`, `ask` and `for`, the person or role who can answer |
| `fix` | `fix`, naming the document to change, and `basis`, the decision or approved change that gives the answer |
| `tidy` | `fix` |

## What the check reports

- a requirement or a topic that stops before the last document
- an item with no requirement behind it
- one number used for two different things
- linked items whose figures have nothing in common, such as 10 seconds and 15 seconds
- a quote that isn't on the line it names

The script compares figures and numbering. It can't tell that "always" and "when the shop is open" disagree, or that a story covers half of a rule. Those come from reading the items side by side.
