# Functional requirements: instant transfers

Version 1.0, 20 April 2026. Owner: Solution analyst. Status: for sign-off.

## Service targets

- Transfers that succeed: 99.5%
- Service uptime: 99.95%

## Requirements

- FR-01 The Send screen accepts an amount from £0.01 to £25,000. A higher amount shows the limit and stops.
- FR-02 The transfer engine passes the transfer to the payment network within 7 seconds. The network has the remaining 3 seconds of the 10.
- FR-03 Before the Send button works, the app shows the account name returned by the other bank. It shows a warning if the name is a close match or no match.
- FR-04 The fraud check runs before the account is debited. A transfer that fails is held and the fraud team gets a case.
- FR-05 If the other bank doesn't answer within 10 seconds, the transfer is cancelled, the money is released and the customer is told.
- FR-06 The transfer history shows each transfer with its date, amount, receiver and status: sent, held or refused, with the reason.
- FR-07 Monitoring records uptime each minute and reports it each month.

## Traceability

| Business requirement | Functional requirement |
|---|---|
| BR-01 | FR-02 |
| BR-02 | FR-03 |
| BR-03 | FR-01 |
| BR-04 | FR-04 |
| BR-05 | FR-05 |
| BR-06 | FR-06 |
| BR-07 | FR-06 |
| BR-08 | FR-07 |
