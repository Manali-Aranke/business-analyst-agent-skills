# Process review: Customer complaints

Status: Draft
Process owner: Not yet named
One case: one complaint, from the customer gets in touch to the complaint is closed and counted. Times are working hours.

Nothing has been timed, so no time saving can be stated. The biggest problem visible is that a complaint passed to billing or the field team has no visible owner or reply, so customers chase and a second complaint is logged. The proposal is one record per complaint, with a named owner and a due date, and one rule for closing. To get a baseline, record for each new complaint over two weeks when it was received, passed on, answered and closed, whether it was passed on and whether the customer chased, and follow each one until it closes.

## What changes

| | Today | Proposed (estimate) |
|---|---|---|
| Handoffs between people | 4 | 4 |
| Steps | 6 | 6 |

Nobody has timed today's process, so there is no saving to report yet.

## What slows it down or puts it at risk

| | Where | What happens | Evidence | Decision |
|---|---|---|---|---|
| F1 workaround | A1 | Complaints are recorded in two places | Sometimes the spreadsheet, sometimes the CRM | Fix |
| F2 handoff | A3, A4 | Cases leave by email and replies don't reliably come back | Agents say they 'don't really hear back' | Fix |
| F3 no owner | A4 | Nobody is named as watching a passed-on complaint | No owner or follow-up step appears in the notes | Fix |
| F4 rework | A4, A1 | Customers ring to chase and a new complaint is logged | Notes: customers ring again, then a new complaint is logged | Fix |
| F5 unclear rule | A6 | Agents close at different points | Agent A closes when a reply is sent, agent B when the customer is happy | Fix |
| F6 unclear rule | A7 | The board's count is likely to be wrong, with two records and repeat logs | Follows from F1 and F4; the count itself has not been checked | Fix |

## Controls

| Today | What it is there to stop | In the proposed process |
|---|---|---|
| A6 Close the complaint | Stops a complaint being closed before it is dealt with | T5 |

## Today

```mermaid
flowchart LR
  subgraph lane0["Whoever receives it"]
    A1["A1 Log the complaint, in the spreadsheet or the CRM"]
  end
  subgraph lane1["Agent"]
    A2["A2 Try to solve it"]
    A3["A3 Pass it to billing or field team by email"]
    A6{{"A6 Close the complaint"}}
  end
  subgraph lane2["Billing or field team"]
    A4["A4 Deal with it; agents don't really hear back, customers chase"]
  end
  subgraph lane3["Manager"]
    A7["A7 Count complaints monthly for the board"]
  end
  A1 --> A2
  A2 -->|"solved"| A6
  A2 -->|"not solved"| A3
  A3 --> A4
  A4 -->|"assumed"| A6
  A6 --> A7
  A4 -.->|"sent back, how often is not known"| A1
```

| Step | Who | Waits before | Work | Reached by | Source |
|---|---|---|---|---|---|
| A1 Log the complaint, in the spreadsheet or the CRM | Whoever receives it | Not known | Not known | 100% | Notes from three people; not timed |
| A2 Try to solve it | Agent | Not known | Not known | 100% | Notes from three people; not timed |
| A3 Pass it to billing or field team by email | Agent | Not known | Not known | Not known | Notes from three people; not timed |
| A4 Deal with it; agents don't really hear back, customers chase | Billing or field team | Not known | Not known | Not known | Notes from three people; not timed |
| A6 Close the complaint (control) | Agent | Not known | Not known | 100% | Notes from three people; not timed |
| A7 Count complaints monthly for the board | Manager | Not known | Not known | 100% | Notes from three people; not timed |

## Proposed

```mermaid
flowchart LR
  subgraph lane0["Whoever receives it"]
    T1["T1 Check for an open complaint, then log or update one CRM record"]
  end
  subgraph lane1["Agent"]
    T2["T2 Try to solve it"]
    T3["T3 Assign in the CRM to a named owner with a due date, and tell the customer when they will hear"]
    T5{{"T5 Send the answer and close by one agreed rule; reopen the same record if the customer comes back"}}
  end
  subgraph lane2["Billing or field team"]
    T4["T4 Resolve it and record the answer on the same record; overdue cases are flagged to a team lead"]
  end
  subgraph lane3["Manager"]
    T6["T6 Report monthly from the CRM"]
  end
  T1 --> T2
  T2 -->|"solved"| T5
  T2 -->|"not solved"| T3
  T3 --> T4
  T4 --> T5
  T5 --> T6
```

| Step | Who | Waits before | Work | Reached by | Source |
|---|---|---|---|---|---|
| T1 Check for an open complaint, then log or update one CRM record | Whoever receives it | Not known | Not known | 100% | Estimate not possible yet |
| T2 Try to solve it | Agent | Not known | Not known | 100% | Notes from three people; not timed |
| T3 Assign in the CRM to a named owner with a due date, and tell the customer when they will hear | Agent | Not known | Not known | Not known | Not timed |
| T4 Resolve it and record the answer on the same record; overdue cases are flagged to a team lead | Billing or field team | Not known | Not known | Not known | Not timed |
| T5 Send the answer and close by one agreed rule; reopen the same record if the customer comes back (control) | Agent | Not known | Not known | 100% | Not timed |
| T6 Report monthly from the CRM | Manager | Not known | Not known | 100% | Not timed |

## What happens to each step of today

| Today | Proposed |
|---|---|
| A1 Log the complaint, in the spreadsheet or the CRM | Becomes T1 |
| A2 Try to solve it | Becomes T2 |
| A3 Pass it to billing or field team by email | Becomes T3 |
| A4 Deal with it; agents don't really hear back, customers chase | Becomes T4 |
| A6 Close the complaint | Becomes T5 |
| A7 Count complaints monthly for the board | Becomes T6 |

## How we will know

| Measure | Today | Target |
|---|---|---|
| Working hours from first contact to closed | Not known | Set after the baseline |
| Share of complaints where the customer chases | Not known | Set after the baseline |
| Share passed to billing or field team | Not known | Baseline only |

## Open questions

- For the complaints manager: which closing rule applies? Proposed: close when the answer is sent and any promised action is done, and reopen if the customer comes back within an agreed number of days.
- For billing and field team leads: what happens after the email arrives, how does a case get back to the agent, and can your teams use the CRM?
- For the agents: when a complaint is solved first time, is it closed straight away?
- For the complaints manager: are there regulatory or contractual deadlines for complaints?
- For the manager: who owns the complaints process from end to end?
