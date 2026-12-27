#!/usr/bin/env python3
"""Work out a project's status from its dates, amounts and counts, and compare it with what was reported.

  python status.py <project folder> [--previous <last week's folder>] [--limits limits.json] [--json out.json]

The folder holds project.json, milestones.csv and raid.csv, and may hold changes.csv and evidence.csv.
Exit code: 0 worked out, 2 a needed file is missing or can't be read.
Python 3.9 or newer, no extra packages.
"""
import argparse
import csv
import json
import os
import sys
from datetime import date
from decimal import Decimal, InvalidOperation

LIMITS = {
    "days_late_amber_up_to": 14,       # later than this is Red
    "over_budget_amber_up_to_pct": 10,  # more than this is Red
    "risk_score_amber_from": 6,         # impact x likelihood, H=3 M=2 L=1
    "evidence_green_from_pct": 90,
    "evidence_amber_from_pct": 75,
}
AREAS = ["schedule", "budget", "scope", "resources", "risks and issues"]
RANK = {"Green": 0, "Amber": 1, "Not known": 2, "Red": 3}
SCORE = {"H": 3, "M": 2, "L": 1, "HIGH": 3, "MEDIUM": 2, "LOW": 1}


def rows(folder, name):
    path = os.path.join(folder, name)
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items() if not isinstance(v, list)}
                for r in csv.DictReader(f)]


def day(text):
    try:
        return date.fromisoformat((text or "").strip())
    except ValueError:
        return None


def amount(value):
    try:
        return Decimal(str(value).replace(",", "").strip()) if value not in (None, "") else None
    except InvalidOperation:
        return None


def days(n):
    return f"{n} day" + ("" if n == 1 else "s")


def is_open(row):
    return row.get("status", "").casefold() not in {"closed", "done", "resolved"}


def worst(colours):
    return max(colours, key=RANK.get) if colours else "Not known"


def approved_moves(changes):
    """IDs of milestones, or 'budget', that an approved change names in its 'affects' column."""
    out = {}
    for c in changes or []:
        if c.get("decision", "").casefold().startswith("approved") and c.get("decided_by"):
            for item in c.get("affects", "").replace(";", ",").split(","):
                if item.strip():
                    out[item.strip().casefold()] = c.get("id", "")
    return out


def schedule(now, before, moves, today, lim):
    colours, detail, gaps, quiet = [], [], [], []
    old = {r["id"]: r for r in before or [] if r.get("id")}
    for r in now:
        mid = r.get("id", "?")
        name = f"{mid} {r.get('milestone', '')}".strip()
        planned, forecast, actual = day(r.get("planned")), day(r.get("forecast")), day(r.get("actual"))
        was = old.get(mid, {})
        was_planned, was_forecast = day(was.get("planned")), day(was.get("forecast"))
        against = ""
        if was_planned and planned != was_planned:
            to = planned.isoformat() if planned else "blank"
            if mid.casefold() in moves:
                quiet.append(("approved", f"{name}: planned date moved from {was_planned} to {to} under {moves[mid.casefold()]}"))
            else:
                quiet.append(("check", f"{name}: planned date moved from {was_planned} to {to} with no approved change"))
                planned = was_planned
                against = f", measured against the last approved date, {planned}"
        if was_forecast and forecast and forecast > was_forecast and not actual:
            quiet.append(("info", f"{name}: forecast slipped {days((forecast - was_forecast).days)} since last week"))
        if r.get("actual"):
            if not actual:
                gaps.append(f"{name}: actual date '{r['actual']}' can't be read")
                colours.append("Not known")
            elif actual > today:
                gaps.append(f"{name}: actual date {actual} is after the report date")
                colours.append("Not known")
            continue
        if not planned or not forecast:
            missing = " and ".join(n for n, v in (("planned", planned), ("forecast", forecast)) if not v)
            gaps.append(f"{name}: no {missing} date")
            behind = (today - planned).days if planned else 0
            if behind > 0:
                detail.append(f"{name}: planned for {planned} and not done, so at least {days(behind)} late")
            colours.append("Red" if behind > lim["days_late_amber_up_to"] else "Not known")
            continue
        late = (forecast - planned).days
        if forecast < today:
            colours.append("Red")
            detail.append(f"{name}: forecast date {forecast} has passed and it isn't done")
        elif late > lim["days_late_amber_up_to"]:
            colours.append("Red")
            detail.append(f"{name}: {days(late)} late{against}")
        elif late > 0:
            colours.append("Amber")
            detail.append(f"{name}: {days(late)} late{against}")
        else:
            colours.append("Green")
    for mid, r in old.items():
        if mid not in {x.get("id") for x in now}:
            quiet.append(("check", f"{mid} {r.get('milestone', '')}: in last week's plan, gone from this one"))
    colour = worst(colours) if now else "Not known"
    if not now:
        gaps.append("There are no milestones")
    return colour, detail or (["Every milestone is done or on time"] if colour == "Green" else []), gaps, quiet


def money(project, before, moves, lim):
    b = project.get("budget") or {}
    plan, spent = amount(b.get("planned_to_date")), amount(b.get("actual_to_date"))
    cur, gaps, quiet, unapproved = b.get("currency", ""), [], [], []
    was, now = amount(((before or {}).get("budget") or {}).get("total")), amount(b.get("total"))
    if was is not None and now is not None and was != now:
        if "budget" in moves:
            quiet.append(("approved", f"Total budget changed from {cur}{was:,} to {cur}{now:,} under {moves['budget']}"))
        else:
            unapproved.append(f"Total budget changed from {cur}{was:,} to {cur}{now:,} with no approved change")
            quiet.append(("check", unapproved[0]))
    if plan is None or spent is None or plan <= 0:
        gaps.append("Budget: planned and actual spend to date are both needed")
        return "Not known", unapproved, gaps, quiet
    over = spent - plan
    pct = over / plan * 100
    colour = "Green" if over <= 0 else "Amber" if pct <= Decimal(str(lim["over_budget_amber_up_to_pct"])) else "Red"
    word = "over" if over > 0 else "under"
    line = "On plan to date" if over == 0 else f"{cur}{abs(over):,} {word} plan to date ({abs(pct):.1f}%)"
    if unapproved:
        colour = worst([colour, "Amber"])
    return colour, [line] + unapproved, gaps, quiet


def raid(now, before, today, lim):
    colours, detail, gaps, quiet = ["Green"], [], [], []
    here = {r.get("id"): r for r in now}
    # An open item that vanished still counts until someone says it was closed.
    gone = [r for r in before or [] if is_open(r) and r.get("id") not in here]
    for r in now + gone:
        if not is_open(r):
            continue
        rid, kind, impact = r.get("id", "?"), r.get("type", "").casefold(), r.get("impact", "").upper()
        due = day(r.get("due"))
        text = f"{rid} {r.get('description', '')}".strip() + (" (from last week's log)" if r in gone else "")
        overdue = bool(due and due < today)
        if not r.get("owner"):
            gaps.append(f"{rid}: no owner")
        if not due:
            gaps.append(f"{rid}: no due date" if not r.get("due") else f"{rid}: due date '{r['due']}' can't be read")
        if kind == "risk":
            i, l = SCORE.get(impact), SCORE.get(r.get("likelihood", "").upper())
            if not i or not l:
                gaps.append(f"{rid}: impact or likelihood is missing, so the risk has no score")
                colours.append("Not known")
            elif i * l >= lim["risk_score_amber_from"]:
                colours.append("Amber")
                detail.append(f"{text}: risk score {i * l}")
        elif kind == "issue":
            if impact not in SCORE:
                gaps.append(f"{rid}: impact is missing")
                colours.append("Not known")
            elif SCORE[impact] == 3:
                colours.append("Red" if overdue else "Amber")
                detail.append(f"{text}: high-impact issue, " + (f"overdue since {due}" if overdue else f"due {due or 'not set'}"))
                continue
        if overdue:
            detail.append(f"{text}: overdue since {due}")
    for r in before or []:
        rid = r.get("id")
        if not is_open(r):
            continue
        if rid not in here:
            quiet.append(("check", f"{rid} {r.get('description', '')}: open last week, gone from the log"))
            continue
        new = here[rid]
        a, b = day(r.get("due")), day(new.get("due"))
        if a and b and b > a and is_open(new):
            quiet.append(("check", f"{rid}: due date moved from {a} to {b}"))
        for field in ("impact", "likelihood"):
            x, y = SCORE.get(r.get(field, "").upper()), SCORE.get(new.get(field, "").upper())
            if x and y and y < x:
                quiet.append(("check", f"{rid}: {field} lowered from {r[field]} to {new[field]}"))
    colour = worst(colours)
    return colour, detail or (["No high risks or high-impact issues are open"] if colour == "Green" else []), gaps, quiet


def evidence(now, before, lim):
    if not now:
        return None
    due = [r for r in now if r.get("status", "").casefold() != "not due"]
    gaps, quiet = [], []
    filed = [r for r in due if r.get("status", "").casefold() == "filed" and r.get("where_filed")]
    for r in due:
        if r.get("status", "").casefold() == "filed" and not r.get("where_filed"):
            gaps.append(f"{r.get('ref')}: marked Filed but no location is given, so it counts as missing")
    was = {r.get("ref"): r.get("status", "").casefold() for r in before or []}
    for r in now:
        if was.get(r.get("ref")) == "filed" and r.get("status", "").casefold() != "filed":
            quiet.append(("check", f"{r.get('ref')} {r.get('evidence', '')}: was Filed, now {r.get('status')}"))
    if not due:
        return {"colour": "Green", "pct": None, "missing": [], "gaps": gaps, "quiet": quiet, "line": "Nothing is due yet"}
    share = Decimal(len(filed)) / len(due) * 100
    colour = "Green" if share >= lim["evidence_green_from_pct"] else "Amber" if share >= lim["evidence_amber_from_pct"] else "Red"
    missing = [f"{r.get('ref')} {r.get('evidence', '')}".strip() for r in due if r not in filed]
    return {"colour": colour, "pct": round(float(share), 1), "missing": missing, "gaps": gaps, "quiet": quiet,
            "line": f"{len(filed)} of {len(due)} filed ({share:.0f}%)"}


def work_out(folder, previous=None, limits=None):
    lim = {**LIMITS, **(limits or {})}
    with open(os.path.join(folder, "project.json"), encoding="utf-8-sig") as f:
        project = json.load(f)
    today = day(project.get("report_date"))
    if not today:
        raise ValueError("project.json needs a report_date written as YYYY-MM-DD")
    plan, log = rows(folder, "milestones.csv"), rows(folder, "raid.csv")
    if plan is None or log is None:
        raise FileNotFoundError("milestones.csv and raid.csv are both needed")
    old_project = None
    if previous:
        with open(os.path.join(previous, "project.json"), encoding="utf-8-sig") as f:
            old_project = json.load(f)
    old = {n: rows(previous, n) if previous else None for n in ("milestones.csv", "raid.csv", "evidence.csv")}
    moves = approved_moves(rows(folder, "changes.csv"))

    areas, gaps, quiet = {}, [], []
    for name, result in (("schedule", schedule(plan, old["milestones.csv"], moves, today, lim)),
                         ("budget", money(project, old_project, moves, lim)),
                         ("risks and issues", raid(log, old["raid.csv"], today, lim))):
        areas[name] = {"colour": result[0], "why": result[1], "basis": "worked out"}
        gaps += result[2]
        quiet += result[3]
    for name in ("scope", "resources"):
        given = (project.get("set_by_hand") or {}).get(name) or {}
        colour = str(given.get("colour", "")).capitalize()
        ok = colour in ("Green", "Amber", "Red") and given.get("why")
        areas[name] = {"colour": colour if ok else "Not known", "why": [given["why"]] if ok else [], "basis": "set by hand"}
        if not ok:
            gaps.append(f"{name.capitalize()}: needs a colour and a reason from the project manager")
    files = evidence(rows(folder, "evidence.csv"), old["evidence.csv"], lim)
    if files:
        gaps += files.pop("gaps")
        quiet += files.pop("quiet")

    colours = [areas[a]["colour"] for a in AREAS]
    overall = worst(colours)
    known = worst([c for c in colours if c != "Not known"]) if any(c != "Not known" for c in colours) else None
    reported = {k.casefold(): str(v).capitalize() for k, v in (project.get("reported") or {}).items()}
    differ = []
    for name in ["overall"] + AREAS:
        said, found = reported.get(name), overall if name == "overall" else areas[name]["colour"]
        if said and said != found:
            differ.append({"area": name, "reported": said, "worked_out": found,
                           "better_than_data": RANK.get(said, 0) < RANK[found]})
    overrides, refused = [], []
    for o in project.get("overrides") or []:
        if all(o.get(k) for k in ("area", "colour", "reason", "by", "date")):
            overrides.append(o)
        else:
            refused.append(f"Override for {o.get('area', 'an unnamed area')}: needs a colour, a reason, a name and a date")
    return {"project": project.get("name", ""), "report_date": today.isoformat(), "overall": overall,
            "at_least": known if overall == "Not known" else None, "areas": areas, "evidence": files,
            "differences": differ, "changed_since_last_week": [{"kind": k, "text": t} for k, t in quiet],
            "gaps": gaps + refused, "overrides": overrides, "limits": lim, "compared_with_last_week": bool(previous)}


def show(r):
    out = [f"{r['project']}, {r['report_date']}", "",
           f"Overall: {r['overall']}" + (f" (at least {r['at_least']} on what is known)" if r["at_least"] else ""), ""]
    for a in AREAS:
        x = r["areas"][a]
        out.append(f"{a.capitalize()}: {x['colour']} ({x['basis']})")
        out += [f"  - {w}" for w in x["why"]]
    if r["evidence"]:
        e = r["evidence"]
        out.append(f"Audit evidence: {e['colour']}, {e['line']}. Not part of the overall colour")
        out += [f"  - missing: {m}" for m in e["missing"]]
    out += ["", "Reported and worked out differ:"]
    out += [f"  - {d['area']}: reported {d['reported']}, worked out {d['worked_out']}" for d in r["differences"]] or ["  - none"]
    out += ["", "Changed since last week:"]
    if r["compared_with_last_week"]:
        out += [f"  - [{c['kind']}] {c['text']}" for c in r["changed_since_last_week"]] or ["  - nothing found"]
    else:
        out.append("  - not checked, no earlier folder was given")
    out += ["", "Missing or unreadable:"]
    out += [f"  - {g}" for g in r["gaps"]] or ["  - none"]
    for o in r["overrides"]:
        out.append(f"Override: {o['area']} shown as {o['colour']} by {o['by']} on {o['date']}: {o['reason']}")
    return "\n".join(out)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder")
    p.add_argument("--previous")
    p.add_argument("--limits")
    p.add_argument("--json")
    a = p.parse_args()
    try:
        limits = json.load(open(a.limits, encoding="utf-8-sig")) if a.limits else None
        unknown = set(limits or {}) - set(LIMITS)
        if unknown:
            raise ValueError(f"unknown limits: {', '.join(sorted(unknown))}. Use: {', '.join(LIMITS)}")
        r = work_out(a.folder, a.previous, limits)
    except (OSError, ValueError) as e:
        print(f"Could not work out the status: {e}", file=sys.stderr)
        return 2
    print(show(r))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(r, f, indent=2, ensure_ascii=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
