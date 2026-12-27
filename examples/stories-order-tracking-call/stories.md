# User stories: fibre order tracking

Status: Draft
Approved by:

## US-01 See the stage of my order
- Priority: Not agreed
- Source: L6, L9-L12
- Quote: "The stage the order is at. Placed, survey booked, engineer booked, live."

As a customer who has ordered fibre, I want to see the stage my order is at, so that I don't have to ring to ask where it is.

Acceptance criteria
- AC1 [L9]: Given an order, when the customer views it, then it shows the current stage as one of: placed, survey booked, engineer booked, live.
- AC2 [L9]: Given an order moves to a new stage, when the customer views it again, then the new stage is shown.
- AC3 [Q1]: Given the customer opens the order view, when it loads, then the stage is displayed within a time limit to be confirmed.

## US-02 Text me when my order changes stage
- Priority: Not agreed
- Source: L13-L17
- Quote: "then just text for the first release"

As a customer who has ordered fibre, I want a text when my order changes stage, so that I know about progress without ringing.

Acceptance criteria
- AC1 [L13, L17]: Given an order, when its stage changes, then the customer is sent a text message.
- AC2 [L15-L17]: Given release one, when a stage changes, then no email is sent.

## US-03 Tell me when my engineer visit moves
- Priority: Must
- Source: L19-L22
- Quote: "They need to be told at least 24 hours before if the visit moves."

As a customer with an engineer visit booked, I want to be told in advance if the visit moves, so that I don't take a day off and have nobody come.

Acceptance criteria
- AC1 [Q2]: Given a booked visit, when it is moved, then the customer is told at least the minimum notice period (to be confirmed) before the originally booked visit.

## US-04 Find a caller's order
- Priority: Not agreed
- Source: L6, L24-L26
- Quote: "Find the customer's order while they're on the phone."

As a contact centre agent, I want to find a caller's order by order number or postcode, so that I can tell them where it is while they're on the phone.

Screen idea from the call: a dropdown of all orders. The job behind it is finding one order.

Acceptance criteria
- AC1 [L26]: Given an existing order, when the agent searches by its order number, then that order is shown.
- AC2 [L26, Q5]: Given a postcode with an order, when the agent searches by that postcode, then the matching order is shown; handling of several matches to be confirmed.
- AC3 [L6, L9]: Given a found order, when the agent opens it, then its current stage is shown.

## US-05 Bring up orders that are stuck
- Priority: Not agreed
- Source: L27-L29
- Quote: "Orders that sit in one stage too long should come up by themselves."

As the head of orders, I want orders that sit too long in a stage to be flagged without anyone searching, so that stuck orders get noticed.

Acceptance criteria
- AC1 [L29, Q6]: Given an order has been at survey booked for more than 5 working days, when the limit is passed, then the order is brought to attention without anyone searching for it (how and to whom to be confirmed).
- AC2 [Q7]: Given an order at placed or engineer booked, when it passes that stage's time limit (to be confirmed), then it is brought to attention the same way.

## US-06 Start billing only when the line is live and tested
- Priority: Must
- Source: L31-L33
- Quote: "When the line is live and tested, yes. The engineer's test result is what we go by."

As the billing lead, I want billing to start only when the line is live and tested, so that customers are not billed for a line that isn't on.

Acceptance criteria
- AC1 [L33]: Given the line is live and the engineer's test result is a pass, when billing runs, then the order is eligible for its first bill in that run.
- AC2 [L31, L33]: Given there is no passing engineer's test result, when billing runs, then no first bill is produced.
- AC3 [L31, L33]: Given the line is not live, when billing runs, then no first bill is produced.

## Open questions
- Q1 [L10-L12]: For Tom: how many seconds may the order view take to load, and on what kind of connection or device?
- Q2 [L20-L22]: For Priya: what is the minimum notice when a visit moves? Priya said 24 hours, Tom said 48 hours.
- Q3 [L13, L17, L20]: For Priya: is a moved visit told by text, by a call, or both?
- Q4 [L19-L21]: For Priya: what happens if a visit has to move with less than the minimum notice?
- Q5 [L26]: For Tom: what should the agent see if a postcode matches more than one order?
- Q6 [L27]: For Priya: where should stuck orders come up, who is told, and what should that person do?
- Q7 [L29, L39]: For Priya: what are the time limits for the other stages, and does live need one? Priya offered to send them by Friday after checking with the field team.
- Q8 [L6, L9, L12]: For Priya: how does a customer get to the order view (web page, sign-in, link), and how is their identity checked?
- Q9 [L31-L33]: For Elena: what should happen if the line test fails, or its result is recorded late?
- Q10 [L34]: For Elena: a double bill was also mentioned. Is preventing duplicate bills part of this work?
- Q11 [L6, L9]: For Priya: does this cover new orders only, or also moves, changes and disconnections?
- Q12 [L6]: For Priya: does the orders team need the same order lookup as contact centre agents?
- Q13 [L26]: For Tom: how should an agent find the order when the caller has neither the order number nor the postcode?
- Q14 [L13-L17]: For Priya: how soon after a stage change should the text go, what should it say, and is one sent when the order is placed?

## Decisions
- D1 [L13-L17]: Stage-change messages are by text only in release one (Priya).
- D2 [L9]: The stages shown to customers are placed, survey booked, engineer booked and live (Priya). No field team sign-off is recorded yet.
- D3 [L38-L39]: Priya signs off the stages with the field team.

## Out of scope
- O1 [L15]: Email messages. Can come after the first release.
- O2 [L35-L37]: A customer app. Not this release; maybe next year.

## Not used
- N1 [L5, L7-L8]: Introductions and background on call volumes.
- N2 [L30, L40-L41]: Housekeeping and small talk.
