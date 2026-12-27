# Requirements check: Instant transfers

The documents don't line up, so they aren't ready to sign off as they stand. The BRD lets a customer wait up to 24 hours when the other bank is unavailable, but the FRD and stories cancel after 10 seconds. The money-back request (BR-07) has no functional requirement or story, although the FRD traceability table shows it as covered.

## Documents compared

| | Document | Version | Numbered requirements |
|---|---|---|---|
| Brief | Project brief | 1.0, approved 2 March 2026 | 3 |
| BRD | Business requirements | 1.1, for sign-off | 8 |
| FRD | Functional requirements | 1.0, for sign-off | 7 |
| Stories | User stories | not stated | 10 |

## Settle first

| | Problem | Where | What it could cause |
|---|---|---|---|
| F1 | **Documents disagree.** When the other bank is unavailable, the BRD lets the customer choose to wait (up to 24 hours) or cancel. The FRD and US-06 cancel automatically after 10 seconds, with no choice and no waiting. | BRD L19: "the customer can choose to wait or to cancel"<br>FRD L16: "the transfer is cancelled, the money is released"<br>Stories L7: "Given no answer in 10 seconds" | The developers would build automatic cancelling. Waiting and resending would be missing altogether. |
| F2 | **Not carried forward.** Asking for money back after paying the wrong person has no functional requirement and no story. The traceability table points it at FR-06, which is only the transfer history. | BRD L21: "can ask for the money back in the app"<br>FRD L17: "The transfer history shows each transfer" | The feature would not be built, while the table says it is covered. |
| F3 | **Documents disagree.** The statuses differ. The BRD has sent, waiting or refused. The FRD and US-07 have sent, held or refused. 'Waiting' is gone and 'held' is new. | BRD L20: "was sent, is waiting or was refused"<br>FRD L17: "status: sent, held or refused"<br>Stories L8: "Given a sent, held or refused transfer" | A customer whose transfer is waiting for the other bank would have no status to see. |
| F4 | **Can't be tested as written.** A transfer that fails the fraud check is held and gets a case. Nothing says how it ends (released or refused), how long it can be held or whether the customer is told. | FRD L15: "A transfer that fails is held and the fraud team gets a case" | Held transfers could stay held with no way to release or refuse them. |
| F5 | **Can't be tested as written.** Nothing says what happens when the other bank returns no name. The Send button only works after the name is shown. | FRD L14: "Before the Send button works, the app shows the account name returned by the other bank" | The customer could be stuck on the Send screen, and would never reach the unavailable-bank handling. |
| F6 | **Not carried forward.** The BRD puts the website in scope. The FRD and stories only speak of the app and never mention the website. | BRD L7: "in the app and on the website"<br>FRD L14: "the app shows the account name" | The website could be left unbuilt or untested. |
| F7 | **Not carried forward.** Receiving instant transfers is in scope, but no requirement or story describes it. | BRD L7: "Sending, receiving and tracking instant transfers" | Incoming transfers may not be designed or built. |
| F8 | **No requirement behind it.** US-10 (split a bill) has no requirement behind it. | Stories L11: "I want to split a bill with friends" | Developers would spend time on something no document asks for. |
| F9 | **No requirement behind it.** US-08 gives agents a view of a customer's history. FR-06 and the BRD ask only for the customer to see it. | Stories L9: "when I open their history"<br>BRD L20: "The customer can see whether a transfer was sent" | An agent screen and its access rules would be built without being specified. |

## Fix in the documents

| | Problem | Where | Change |
|---|---|---|---|
| F10 | **Documents disagree.** The approved brief requires at least 99.9% of accepted transfers to succeed. The FRD target is 99.5%. The BRD states no figure. | Brief L12: "At least 99.9% of accepted transfers succeed"<br>FRD L7: "Transfers that succeed: 99.5%" | Change the FRD target to 99.9% of accepted transfers and add the figure to the BRD. A lower target would need the Head of Payments to change the brief. Basis: Project brief 1.0, approved by the Head of Payments on 2 March 2026 |

## Tidy up

| | Problem | Where | Change |
|---|---|---|---|
| F11 | **Can't be tested as written.** 'Fewer calls' has no starting figure or target, so it can't be shown to be met. | Brief L13: "Fewer calls that ask where a transfer is" | Record today's call volume and a target. |

## Questions to send

**Head of Payments**

- F1: Wait-or-cancel as in the BRD, or cancel after 10 seconds as in the FRD? If waiting stays, what happens after 24 hours?

**Business analyst and Solution analyst**

- F2: Is BR-07 in this release? If so, who writes its functional requirement and stories?

**Product owner**

- F3: Which statuses does the customer see, and what reason is shown for a held transfer?
- F5: If no name comes back, is the customer blocked, or warned and allowed to send?
- F6: Do FR-01 to FR-06 apply to the website too? If so, the FRD and stories need to say it.
- F7: What must happen when a transfer arrives, or is receiving out of this release?
- F8: Remove US-10 from this release, or add it as an approved requirement?
- F9: Is an agent view in this release? If so, add it to the BRD and FRD.

**Fraud team lead**

- F4: What can the fraud team do with a held transfer, by when, and what is the customer told?

## How the requirements connect

| Brief | BRD | FRD | Stories |
|---|---|---|---|
| G-1 | BR-01 An instant transfer reaches the other bank within 10 seconds of the customer pressing ... | FR-02 | US-02 |
| G-3 | BR-02 The customer sees the name on the receiving account before sending, and is warned if it ... | FR-03 | US-03, US-04 |
| G-1 | BR-03 One transfer can be up to £25,000. (G-1) | FR-01 | US-01 |
| G-2 | BR-04 Every transfer is checked for fraud before money leaves the account. (G-2) | FR-04 | US-05 |
| G-2 | BR-05 If the other bank isn't available, the customer can choose to wait or to cancel. A ... | FR-05 | US-06 |
| G-3 | BR-06 The customer can see whether a transfer was sent, is waiting or was refused, and why. ... | FR-06 | US-07, US-08 |
| G-3 | BR-07 A customer who paid the wrong person can ask for the money back in the app. The request ... | Nothing | Nothing |
| G-1 | BR-08 The service is up 99.95% of the time, measured each month. (G-1) | FR-07 | US-09 |
| Nothing | Receiving of instant transfers (in scope, no number) | Nothing | Nothing |
| Nothing | Website sending and tracking (in scope, no number) | Nothing | Nothing |

Not connected to anything in BRD: US-10.

## Figures that differ for a reason

- FR-02 and BR-01: 7 seconds to the network plus 3 seconds in the network makes the 10
