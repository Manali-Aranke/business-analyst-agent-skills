# User stories: credit for missed appointments

Status: Draft
Approved by:

## US-01 Credit a missed engineer appointment automatically
- Priority: Not agreed
- Source: L5-L7, L10-L11
- Quote: "If our engineer doesn't turn up, the customer should get a credit on the next bill."

As a customer whose engineer did not turn up, I want a credit on my next bill without asking for it, so that I am credited for the missed visit.

Acceptance criteria
- AC1 [L5, L11, L16-L17]: Given the job shows that our engineer did not turn up, when the next bill is produced, then it shows a credit and the customer has not had to request it.
- AC2 [Q1]: Given a credit is due, when it is added, then its amount is the missed appointment figure in the current price guide .
- AC3 [Q2]: Given the job shows that our engineer did not turn up, when 5 working days have passed since it was marked (suggested, to be confirmed), then the credit is on the customer's account, ready for the next bill.

## US-02 No credit when the customer was not home
- Priority: Not agreed
- Source: L14-L17
- Quote: "if the customer wasn't home, that's not on us. No credit."

As the billing lead, I want no credit given when the customer was not home, so that credits are only paid for visits we missed.

Acceptance criteria
- AC1 [L14-L15]: Given the customer was not home for the visit, when the next bill is produced, then it shows no missed appointment credit for that visit.
- AC2 [L17]: Given an engineer closes a job where the visit did not happen, when they record it, then the job shows whether it was the engineer or the customer.
- AC3 [Q3]: Given a job has no record of who was at fault, when the next bill is produced, then no credit is added automatically (suggested, to be confirmed).

## Open questions
- Q1 [L7-L9]: For Elena: what is the credit amount in the price guide? Elena said 25 pounds, Tom thought it is now 30. Suggested: take the price guide figure; 25 pounds until it is checked.
- Q2 [L12-L13]: For Elena: within how many days must the credit be applied? Nothing may be written down. Suggested: 5 working days from the visit being marked as missed, shown on the next bill. What should happen if the bill is produced sooner?
- Q3 [L16-L17]: For Elena: what happens when the job does not say who was at fault? Suggested: no automatic credit, and someone reviews the job. Who would that be?
- Q4 [L17-L20]: For Elena: can a customer challenge the engineer's marking, and who handles it? Elena wants a challenge route, Tom has no people for it, and Elena said they would think about it. Suggested: decide before build; if yes, the customer raises it with the contact centre within 30 days, only once an owner is agreed.

## Decisions
- D1 [L10-L11]: The credit is automatic; the customer does not have to ask (Elena).
- D2 [L14-L15]: No credit when the customer was not home (raised by Tom, confirmed by Elena).
- D3 [L8-L9]: The price guide is the source for the credit amount (Elena).

## Not used
- N1 [L1-L3]: Heading and attendees.
