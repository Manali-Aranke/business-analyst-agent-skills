# Process review: Rebooking a missed engineer visit

Status: Draft
Process owner: Not yet named
One case: one missed visit, from the engineer visit is missed to the customer has confirmation of the new slot. Times are working hours, 8 a day.

An average rebooking takes at least 28 working hours, about three and a half working days, of which about 21 minutes is timed hands-on work. The rest is waiting: a once-a-day list, approval of every rebooking and the planner's queue, plus repeat calls. The main change is to send only priority slots to the manager. The manager still approves every priority slot. Proposed times are estimates and depend on the assumptions in the tables.

## What changes

| | Today | Proposed (estimate) |
|---|---|---|
| Average time for one case | at least 28.4 h | at least 8.0 h |
| Hands-on work | at least 21 min | at least 13 min |
| Waiting | at least 24.0 h | 5.8 h |
| Repeats | at least 4.0 h | 2.0 h |
| Handoffs between people | 4 | 4 |
| Steps | 6 | 7 |

## What slows it down or puts it at risk

| | Where | What happens | Evidence | Decision |
|---|---|---|---|---|
| F1 wait | A1, A2 | Missed visits are sent once a day and picked up the next morning | Field team lead: 8 working hours on average | Fix |
| F2 duplicate work | A2 | Job details already in the field system are typed again | Field lead: details are in the field system. Order desk: 6 minutes each to copy | Fix |
| F3 wait | A4 | Every rebooking waits for approval, though the written procedure asks for it only for priority slots, about 1 in 5 | Ticket report: 12 working hours. Order desk: all go to the manager. Written procedure step 3 | Fix |
| F4 rework | A3 | Half of customers don't answer the first call and are tried the next day | Order desk interview | Fix |
| F5 wait | A5 | Approved rebookings wait about half a day to be booked | Planner: about 4 working hours for a 3 minute booking | Ask |
| F6 no owner | A6 | The confirmation is sent only if there is time, and nobody is sure whether the system sends one | Order desk: by hand if there's time. Field lead: goes out from the system, 'I think'. Written procedure step 5 expects one | Fix |

## Controls

| Today | What it is there to stop | In the proposed process |
|---|---|---|
| A4 Approve the rebooking (all of them) | Stops priority slots (45 pounds overtime each) being given to people who shouldn't have them | T4, T5 |

## Today

```mermaid
flowchart LR
  subgraph lane0["Field team"]
    A1["A1 Mark the visit missed and add it to the 5pm list"]
  end
  subgraph lane1["Order desk"]
    A2["A2 Copy job details from the list into the order system"]
    A3["A3 Ring the customer and agree a slot"]
    A6["A6 Send a confirmation by hand, if there is time"]
  end
  subgraph lane2["Team manager"]
    A4{{"A4 Approve the rebooking (all of them)"}}
  end
  subgraph lane3["Planner"]
    A5["A5 Book the slot"]
  end
  A1 -->|"waits 8.0 h"| A2
  A2 --> A3
  A3 -->|"waits 12.0 h"| A4
  A4 -->|"waits 4.0 h"| A5
  A5 --> A6
  A3 -.->|"sent back 50%"| A3
```

| Step | Who | Waits before | Work | Reached by | Source |
|---|---|---|---|---|---|
| A1 Mark the visit missed and add it to the 5pm list | Field team | 0 min | Not known | 100% | Field team lead; work not timed |
| A2 Copy job details from the list into the order system | Order desk | 8.0 h | 6 min | 100% | Wait: field team lead's estimate. Work: order desk estimate |
| A3 Ring the customer and agree a slot | Order desk | 0 min | 10 min | 100% | Work: order desk estimate. Wait assumed nil (rung straight after copying) |
| A4 Approve the rebooking (all of them) (control) | Team manager | 12.0 h | 2 min | 100% | Wait: ticket report. Work: manager estimate |
| A5 Book the slot | Planner | 4.0 h | 3 min | 100% | Planner estimate |
| A6 Send a confirmation by hand, if there is time | Order desk | Not known | Not known | Not known | Not timed |

## Proposed

```mermaid
flowchart LR
  subgraph lane0["Field team"]
    T1["T1 Mark the visit missed in the field system"]
  end
  subgraph lane1["System link"]
    T2["T2 Pass job details to the order desk as each visit is marked"]
  end
  subgraph lane2["Order desk"]
    T3["T3 Ring the customer and agree a slot; if no answer, text a call-back number and retry the same day"]
  end
  subgraph lane3["Order system"]
    T4{{"T4 Route by slot type; block priority bookings without manager approval"}}
    T7["T7 Send the confirmation when the slot is booked"]
  end
  subgraph lane4["Team manager"]
    T5{{"T5 Approve priority slots, checking the queue twice a day"}}
  end
  subgraph lane5["Planner"]
    T6["T6 Book the slot"]
  end
  T1 --> T2
  T2 -->|"waits 1.0 h"| T3
  T3 --> T4
  T4 -->|"priority, waits 4.0 h"| T5
  T4 -->|"standard, waits 4.0 h"| T6
  T5 -->|"waits 4.0 h"| T6
  T6 --> T7
  T3 -.->|"sent back 50%"| T3
```

| Step | Who | Waits before | Work | Reached by | Source |
|---|---|---|---|---|---|
| T1 Mark the visit missed in the field system | Field team | 0 min | Not known | 100% | Same as today |
| T2 Pass job details to the order desk as each visit is marked | System link | 0 min | 0 min | 100% | Assumes the two systems can be linked |
| T3 Ring the customer and agree a slot; if no answer, text a call-back number and retry the same day | Order desk | 1.0 h | 10 min | 100% | Estimate: picked up within 1 hour, retry within 4 hours |
| T4 Route by slot type; block priority bookings without manager approval (control) | Order system | 0 min | 0 min | 100% | Automatic rule, to be built |
| T5 Approve priority slots, checking the queue twice a day (control) | Team manager | 4.0 h | 2 min | 20% | Estimate: assumes two checks a day |
| T6 Book the slot | Planner | 4.0 h | 3 min | 100% | Same as today |
| T7 Send the confirmation when the slot is booked | Order system | 0 min | 0 min | 100% | Automatic |

## What happens to each step of today

| Today | Proposed |
|---|---|
| A1 Mark the visit missed and add it to the 5pm list | Becomes T1 |
| A2 Copy job details from the list into the order system | Becomes T2 |
| A3 Ring the customer and agree a slot | Becomes T3 |
| A4 Approve the rebooking (all of them) | Becomes T4, T5 |
| A5 Book the slot | Becomes T6 |
| A6 Send a confirmation by hand, if there is time | Becomes T7 |

## How we will know

| Measure | Today | Target |
|---|---|---|
| Working hours from missed visit to booked slot | About 28 (mostly estimates) | About 8 (proposed) |
| Priority slots booked without manager approval | Not measured | 0 (proposed) |
| Customers reached on the first call | About 50% | Set after a month |

## Open questions

- F5, for the Planner: why does booking wait half a day, and could the order desk book standard slots during the call?
- For IT: can the field system pass missed visits to the order system, and can the order system block unapproved priority slots and send confirmations? Until then, would sending the list several times a day help?
- For the Team manager: what makes a slot priority, and who can stand in when you are away?
- For IT and the Order desk: does the system already send a confirmation? If so, customers may be getting two.
- For the Order desk: how long after copying is the first call made, and how long does an unanswered call take?
- For the Director: who owns this process from end to end?
