# process.json

```json
{
  "process": "Staff laptop requests",
  "owner": "IT Service Manager",
  "status": "Draft",
  "approved_by": "",
  "one_case": "one laptop request",
  "starts": "the request is sent",
  "ends": "the laptop is with the employee",
  "clock": "working hours",
  "summary": "Two or three sentences: where the time goes, the main change, what stays protected.",
  "as_is": [
    {"id": "A1", "step": "Fill in the request form", "who": "Employee", "wait_minutes": 0, "work_minutes": 10, "source": "Interview with two employees"},
    {"id": "A2", "step": "Approve the cost", "who": "Line manager", "wait_minutes": 960, "work_minutes": 2, "source": "Ticket report, May",
     "control": "Stops spending outside the team's budget"},
    {"id": "A3", "step": "Check stock and prepare the laptop", "who": "IT desk", "wait_minutes": 240, "work_minutes": 45, "source": "IT desk estimate",
     "sent_back": {"to": "A1", "share": 0.25}}
  ],
  "findings": [
    {"id": "F1", "steps": ["A2"], "kind": "wait", "what": "Requests sit in the manager's inbox for two days", "evidence": "Ticket report, May: 16 working hours on average", "decision": "fix"},
    {"id": "F2", "steps": ["A1", "A3"], "kind": "rework", "what": "The form doesn't ask for the job role, so IT can't choose a model", "evidence": "IT desk: one in four is sent back", "decision": "fix"},
    {"id": "F3", "steps": ["A3"], "kind": "no owner", "what": "Nobody reorders stock", "evidence": "IT desk interview", "decision": "ask"}
  ],
  "to_be": [
    {"id": "T1", "step": "Fill in the form, with job role required", "who": "Employee", "wait_minutes": 0, "work_minutes": 10, "source": "Same as today", "from": ["A1"], "fixes": ["F2"]},
    {"id": "T2", "step": "Approve standard models against the budget", "who": "Request system", "wait_minutes": 0, "work_minutes": 0, "source": "Automatic", "automatic": true,
     "control": "Stops spending outside the team's budget", "from": ["A2"], "fixes": ["F1"]},
    {"id": "T3", "step": "Approve anything above standard", "who": "Line manager", "share": 0.1, "wait_minutes": 960, "work_minutes": 2, "source": "Today's wait. One in ten is a guess, see questions",
     "control": "Stops spending outside the team's budget", "from": ["A2"]},
    {"id": "T4", "step": "Prepare the laptop", "who": "IT desk", "wait_minutes": 240, "work_minutes": 45, "source": "Same as today", "from": ["A3"]}
  ],
  "dropped": [],
  "measures": [{"measure": "Working hours from request to laptop", "today": "26", "target": "8 (proposed)"}],
  "open_questions": ["F3, for the IT Service Manager: who should reorder stock?", "For Finance: what share of requests is above standard?"]
}
```

## Fields worth explaining

| Field | Meaning |
|---|---|
| `clock` | "working hours" or "clock hours". Mixing the two is the most common way to get a wrong total. To turn working days into minutes, use the length of day in the source, or 8 hours, and say which: "working hours, 8 a day" |
| `wait_minutes` | Waiting before the step starts |
| `work_minutes` | Hands-on time in the step |
| `share` | The part of all cases that reaches this step, 0.1 for one in ten. Leave it out when every case does. Write "not known" when only some do and nobody can say how many |
| `next` | Where the case goes from here, when that isn't simply the next step: `[{"to": "A5", "when": "solved"}, {"to": "A3", "when": "not solved"}]`. Use `[]` for a step that ends the case |
| `sent_back` | `to` is the step it returns to and `share` is how often, or "not known". One repeat is counted, and it costs the time of every step from there to here. When the source gives the cost of a repeat, put it in `extra_minutes` (work and waiting together) and that is used instead |
| `control` | What the check is there to stop. Leave it out when the step isn't a control |
| `automatic` | `true` when a system does the step |
| `from` | The steps of today that this new step replaces. A step with no `from` is new and needs a `why` |
| `dropped` | `{"id": "A4", "why": "...", "control_kept_by": "T2"}`. The last part is needed when the dropped step was a control. If someone has accepted losing it, give `risk` and `accepted_by` (name and date) in its place |

`kind` is one of: wait, handoff, rework, duplicate work, no owner, missing control, workaround, unclear rule. `decision` is fix, accept or ask. An "ask" needs an open question that starts with the finding's id.

When two steps run at the same time, enter the longer one and mention the other in its name, because the script adds the steps up one after another.
