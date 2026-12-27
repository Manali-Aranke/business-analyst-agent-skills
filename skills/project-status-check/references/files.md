# The files the script reads

Dates are written as YYYY-MM-DD. Leave a cell blank when the value isn't known.

## project.json

```json
{
  "name": "New visitor sign-in for the head office",
  "report_date": "2026-09-11",
  "budget": {"currency": "£", "total": 24000, "planned_to_date": 9000, "actual_to_date": 8700},
  "set_by_hand": {
    "scope": {"colour": "Green", "why": "No change requests are open"},
    "resources": {"colour": "Amber", "why": "The receptionist who tests it is away for a week"}
  },
  "reported": {"overall": "Green", "schedule": "Green"},
  "overrides": []
}
```

Scope and resources have no date or amount behind them, so the project manager sets them and gives a reason. Without a reason they count as "Not known".

An override looks like this:

```json
{"area": "schedule", "colour": "Green", "reason": "Facilities agreed the new date on 10 September", "by": "Name", "date": "2026-09-11"}
```

## milestones.csv

`id,milestone,owner,planned,forecast,actual`

`planned` is the approved date. `forecast` is today's best guess. `actual` stays blank until the milestone is done.

## raid.csv

`id,type,description,impact,likelihood,owner,due,status`

`type` is Risk, Assumption, Issue or Dependency. `impact` and `likelihood` are H, M or L, and only risks need a likelihood. Anything that isn't Closed, Done or Resolved counts as open.

## changes.csv

`id,change,affects,decision,decided_by,date_decided`

`affects` lists the milestone ids the change moves, or the word budget, separated by commas. A change counts only when the decision is Approved and `decided_by` has a name or a group.

## evidence.csv

`ref,evidence,owner,where_filed,status`

`status` is Filed, Missing or Not due. An item marked Filed with no location counts as missing, because an auditor won't be able to find it either.

## How each colour is worked out

| Area | Green | Amber | Red |
|---|---|---|---|
| Schedule | Every open milestone is forecast on or before its planned date | Up to 14 days late | More than 14 days late, the forecast date has passed, or it is that late with no forecast |
| Budget | At or under plan to date | Up to 10% over, or the total changed with no approved change | More than 10% over |
| Risks and issues | Neither of these | An open risk scores 6 or more, or a high-impact issue is open | A high-impact issue is overdue |
| Audit evidence | 90% or more of what is due is filed | From 75% | Under 75% |

Overall is the worst of schedule, budget, scope, resources, and risks and issues. Audit evidence is shown beside it. "Not known" ranks above Amber and below Red, so a gap can never produce a Green. An open milestone with no forecast is "Not known" until it is more than 14 days past its planned date.

## limits.json

Only list the limits you want to change:

```json
{"days_late_amber_up_to": 7, "over_budget_amber_up_to_pct": 5}
```

The others are `risk_score_amber_from`, `evidence_green_from_pct` and `evidence_amber_from_pct`.
