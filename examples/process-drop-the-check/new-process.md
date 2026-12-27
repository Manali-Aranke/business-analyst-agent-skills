# Process review: Changing a supplier's bank details

Status: Draft
Process owner: Finance Director
One case: one change of bank details, from the supplier's email arrives to the change is approved for the next payment run. Times are working hours, 8 a day.

The delay is the queue for the call, 3 working days on average, not the call, which takes 5 minutes. This proposal removes most of the queue by having calls made every working day with a named backup caller. The call-back stays: last year it stopped two changes that had not come from the supplier, one of which would have been a 38,000 pound payment.

## What changes

| | Today | Proposed (estimate) |
|---|---|---|
| Average time for one case | at least 24.2 h | at least 8.2 h |
| Hands-on work | at least 10 min | at least 10 min |
| Waiting | at least 24.0 h | at least 8.0 h |
| Repeats | 0 min | 0 min |
| Handoffs between people | 3 | 2 |
| Steps | 4 | 4 |

## What slows it down or puts it at risk

| | Where | What happens | Evidence | Decision |
|---|---|---|---|---|
| F1 wait | A3 | Changes queue for the call because one analyst calls on two days a week | Average wait 3 working days; calls on Mondays and Thursdays | Fix |
| F2 missing control | A2, A4 | The person who enters the change also marks it approved, and nothing described stops approval without a call | Process steps 2 and 4 | Fix |
| F3 unclear rule | A3 | A 3 day average wait is longer than Monday and Thursday calls would normally cause | Calls on Mondays and Thursdays are at most 3 working days apart | Ask |

## Controls

| Today | What it is there to stop | In the proposed process |
|---|---|---|
| A3 Ring the supplier on the number already held | Stops money being paid into a fraudster's account after a false change request | T3 |

## Today

```mermaid
flowchart LR
  subgraph lane0["Supplier"]
    A1["A1 Email the new bank details"]
  end
  subgraph lane1["Accounts clerk"]
    A2["A2 Enter the details in the finance system"]
    A4["A4 Mark the change approved"]
  end
  subgraph lane2["Payments analyst"]
    A3{{"A3 Ring the supplier on the number already held"}}
  end
  A1 --> A2
  A2 -->|"waits 24.0 h"| A3
  A3 --> A4
```

| Step | Who | Waits before | Work | Reached by | Source |
|---|---|---|---|---|---|
| A1 Email the new bank details | Supplier | 0 min | Not known | 100% | Process description |
| A2 Enter the details in the finance system | Accounts clerk | Not known | 5 min | 100% | Process description |
| A3 Ring the supplier on the number already held (control) | Payments analyst | 24.0 h | 5 min | 100% | Process description: average wait 3 working days |
| A4 Mark the change approved | Accounts clerk | Not known | Not known | 100% | Process description |

## Proposed

```mermaid
flowchart LR
  subgraph lane0["Supplier"]
    T1["T1 Email the new bank details"]
  end
  subgraph lane1["Accounts clerk"]
    T2["T2 Enter the details as pending, not payable"]
  end
  subgraph lane2["Payments analyst or backup"]
    T3{{"T3 Ring the supplier on the number already held, within one working day (analyst or named backup, never the person who entered it)"}}
  end
  subgraph lane3["Finance system"]
    T4{{"T4 Release the change only when the call is recorded as confirmed"}}
  end
  T1 --> T2
  T2 -->|"waits 8.0 h"| T3
  T3 --> T4
```

| Step | Who | Waits before | Work | Reached by | Source |
|---|---|---|---|---|---|
| T1 Email the new bank details | Supplier | 0 min | Not known | 100% | Process description |
| T2 Enter the details as pending, not payable | Accounts clerk | Not known | 5 min | 100% | Same work as today |
| T3 Ring the supplier on the number already held, within one working day (analyst or named backup, never the person who entered it) (control) | Payments analyst or backup | 8.0 h | 5 min | 100% | Estimate: one working day at most with daily calls |
| T4 Release the change only when the call is recorded as confirmed (control) | Finance system | 0 min | 0 min | 100% | Assumes the system can enforce this |

## What happens to each step of today

| Today | Proposed |
|---|---|
| A1 Email the new bank details | Becomes T1 |
| A2 Enter the details in the finance system | Becomes T2 |
| A3 Ring the supplier on the number already held | Becomes T3 |
| A4 Mark the change approved | Becomes T4 |

## How we will know

| Measure | Today | Target |
|---|---|---|
| Working days from email to approval | At least 3 | 1 or less (proposed) |
| Changes approved with no recorded call | Not measured | 0 (proposed) |

## Open questions

- F3, for the Payments analyst: why is the average wait 3 days? Are suppliers hard to reach, or is there a backlog?
- For the Finance Director: who can be the backup caller?
- For the finance system administrator: can a change be held as pending and released only when a call is recorded? If not, who other than the clerk approves it?
- For Accounts payable: what happens today to a payment that falls due while a change is waiting?
- For Accounts payable: what happens when the supplier says the change is not theirs, or can't be reached? Is a change of phone number checked too?
