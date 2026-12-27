#!/usr/bin/env python3
"""Check a process review, compare today's process with the proposed one, and write it up with maps.

  python process.py check  process.json
  python process.py render process.json -o process-review.md

Times are minutes for one case. A step that only some cases reach counts by its share.
Exit code: 0 clean, 1 problems found, 2 the file could not be read.
Python 3.9 or newer, no extra packages.
"""
import argparse
import json
import re
import sys

KINDS = {"wait", "handoff", "rework", "duplicate work", "no owner", "missing control", "workaround", "unclear rule"}
DECISIONS = {"fix", "accept", "ask"}
UNKNOWN = "not known"


def share(step):
    """The part of all cases that reaches the step. Every case when it isn't given, None when nobody knows."""
    value = step.get("share", 1)
    return None if value == UNKNOWN else value


def paths(steps):
    """Every arrow in the process as (from, to, label). Without 'next', a step leads to the one below it."""
    out = []
    for i, s in enumerate(steps):
        if "next" in s:
            out += [(s["id"], n.get("to"), n.get("when", "")) for n in s["next"] or []]
        elif i + 1 < len(steps):
            out.append((s["id"], steps[i + 1]["id"], ""))
    return out


def total(steps):
    """Average minutes for one case: work, waiting, repeats, and the steps with no time."""
    work = wait = again = 0
    unknown, known_work, known_wait = [], False, False
    place = {s.get("id"): i for i, s in enumerate(steps)}
    for i, s in enumerate(steps):
        w, q, part = s.get("work_minutes"), s.get("wait_minutes"), share(s)
        known_work, known_wait = known_work or w is not None, known_wait or q is not None
        if w is None:
            unknown.append(f"{s.get('id')} work")
        if q is None:
            unknown.append(f"{s.get('id')} waiting")
        if part is None:
            unknown.append(f"{s.get('id')} share of cases")
            continue
        work += part * (w or 0)
        wait += part * (q or 0)
        back = s.get("sent_back") or {}
        if back.get("to") in place:
            if back.get("share") in (None, UNKNOWN):
                unknown.append(f"{s.get('id')} how often it is sent back")
            elif back.get("extra_minutes") is not None:
                again += part * back["share"] * back["extra_minutes"]
            else:
                loop = steps[place[back["to"]]:i + 1]
                again += part * back["share"] * sum((x.get("work_minutes") or 0) + (x.get("wait_minutes") or 0) for x in loop)
    return {"work": work, "wait": wait, "again": again, "all": work + wait + again, "unknown": unknown,
            "known_work": known_work, "known_wait": known_wait}


def handoffs(steps):
    """How often a person receives the case from someone or something else. A system taking over isn't counted."""
    by_id = {s.get("id"): s for s in steps}
    return sum(by_id[a].get("who") != by_id[b].get("who") and not by_id[b].get("automatic")
               for a, b, _ in paths(steps) if b in by_id)


def is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def check(p):
    bad, note = [], []
    for key in ("process", "owner", "one_case", "starts", "ends", "clock"):
        if not p.get(key):
            bad.append(f"No {key}")
    now, new = p.get("as_is") or [], p.get("to_be") or []
    findings, dropped = p.get("findings") or [], {d.get("id"): d for d in p.get("dropped") or []}
    if not now:
        bad.append("No steps in as_is")
    seen = set()
    for s in now + new:
        sid = s.get("id") or "a step with no id"
        if sid in seen:
            bad.append(f"{sid}: used twice")
        seen.add(sid)
        for key, label in (("step", "what is done"), ("who", "who does it")):
            if not s.get(key):
                bad.append(f"{sid}: say {label}")
        timed = False
        for key in ("work_minutes", "wait_minutes"):
            v = s.get(key)
            if v is not None and (not is_number(v) or v < 0):
                bad.append(f"{sid}: {key} must be a number of minutes, or null when nobody knows")
            timed = timed or bool(v)
        if timed and not s.get("source"):
            bad.append(f"{sid}: say where the times come from")
        part = share(s)
        if part is not None and (not is_number(part) or not 0 < part <= 1):
            bad.append(f'{sid}: share must be above 0 and up to 1, or "{UNKNOWN}"')
        back = s.get("sent_back")
        if back:
            often = back.get("share")
            if not back.get("to") or (often not in (None, UNKNOWN) and (not is_number(often) or not 0 <= often < 1)):
                bad.append(f'{sid}: sent_back must be given a \'to\' and a share below 1, or "{UNKNOWN}"')
    for group in (now, new):
        ids = {s.get("id") for s in group}
        for s in group:
            for n in s.get("next") or []:
                if n.get("to") not in ids:
                    bad.append(f"{s.get('id')}: next goes to {n.get('to')}, which is not a step in the same process")
            to = (s.get("sent_back") or {}).get("to")
            if to and to not in ids:
                bad.append(f"{s.get('id')}: is sent back to {to}, which is not a step in the same process")
    if bad and any("must be" in b for b in bad):
        return bad, note
    old_ids, new_by_id = {s.get("id"): s for s in now}, {s.get("id"): s for s in new}
    fixed = {f for s in new for f in s.get("fixes") or []}
    for f in findings:
        fid = f.get("id") or "a finding with no id"
        if f.get("kind") not in KINDS:
            bad.append(f"{fid}: kind must be one of {', '.join(sorted(KINDS))}")
        if f.get("decision") not in DECISIONS:
            bad.append(f"{fid}: decision must be fix, accept or ask")
        if not f.get("evidence"):
            bad.append(f"{fid}: no evidence")
        for sid in f.get("steps") or []:
            if sid not in old_ids:
                bad.append(f"{fid}: {sid} is not a step in as_is")
        if f.get("decision") == "fix" and new and fid not in fixed:
            bad.append(f"{fid}: marked fix, and no new step fixes it")
        if f.get("decision") == "accept" and not f.get("why"):
            bad.append(f"{fid}: accepted without a reason")
        if f.get("decision") == "ask" and not any(re.search(rf"\b{re.escape(fid)}\b", q) for q in p.get("open_questions") or []):
            bad.append(f"{fid}: needs an open question that names it")
    known = {f.get("id") for f in findings}
    for x in sorted(fixed - known, key=str):
        bad.append(f"A new step fixes {x}, which is not a finding")
    if new:
        carried = {}
        for s in new:
            for sid in s.get("from") or []:
                carried.setdefault(sid, []).append(s)
                if sid not in old_ids:
                    bad.append(f"{s.get('id')}: comes from {sid}, which is not a step in as_is")
            if not s.get("from") and not s.get("why"):
                bad.append(f"{s.get('id')}: is new, so say why it is needed")
        for sid, s in old_ids.items():
            if sid not in carried and sid not in dropped:
                bad.append(f"{sid}: is in today's process and nobody said what happens to it")
            if sid in dropped and not dropped[sid].get("why"):
                bad.append(f"{sid}: dropped without a reason")
            if not s.get("control"):
                continue
            gone = dropped.get(sid) or {}
            keeper = new_by_id.get(gone.get("control_kept_by"))
            if any(x.get("control") for x in carried.get(sid, [])) or (keeper and keeper.get("control")):
                continue
            if gone.get("risk") and gone.get("accepted_by"):
                note.append(f"{sid}: is a control that goes with no replacement. {gone['accepted_by']} accepted the risk")
            else:
                bad.append(f"{sid}: is a control ({s.get('control')}) and nothing in the new process does that job")
        for a, b in zip(new, new[1:]):
            if b.get("control") and a.get("who") == b.get("who") and not b.get("automatic"):
                note.append(f"{b.get('id')}: the control is done by {b.get('who')}, who also does {a.get('id')}. "
                            "If it has to be independent, give it to someone else")
        old_t, new_t = total(now), total(new)
        waits = old_t["wait"] + old_t["again"]
        if old_t["all"] and waits > old_t["all"] / 2 and new_t["wait"] + new_t["again"] >= waits:
            note.append("Most of the time today is waiting, and the new process doesn't shorten it")
    t = total(now)
    if t["unknown"]:
        note.append(f"Not known: {', '.join(t['unknown'])}. The totals leave these out")
    status = str(p.get("status", "")).casefold()
    if status not in ("draft", "approved"):
        bad.append("Status must be Draft or Approved")
    if status == "approved" and not p.get("approved_by"):
        bad.append("Status is Approved but nobody is named in approved_by")
    return bad, note


def clock(m):
    if m < 60:
        return f"{m:.0f} min"
    return f"{m / 60:.1f} h"


def cell(v):
    return str(v if v not in (None, "") else "Not known").replace("|", "/").replace("\n", " ")


def minutes(v):
    return "Not known" if v is None else clock(v)


def diagram(steps):
    def safe(t):
        return re.sub(r'["\[\]{}<>|]', "", str(t))
    out, lanes = ["```mermaid", "flowchart LR"], {}
    for s in steps:
        lanes.setdefault(s["who"], []).append(s)
    for i, (who, items) in enumerate(lanes.items()):
        out.append(f'  subgraph lane{i}["{safe(who)}"]')
        for s in items:
            shape = ('{{"', '"}}') if s.get("control") else ('["', '"]')
            out.append(f"    {s['id']}{shape[0]}{s['id']} {safe(s['step'])}{shape[1]}")
        out.append("  end")
    by_id = {s["id"]: s for s in steps}
    for a, b, when in paths(steps):
        wait = by_id[b].get("wait_minutes")
        label = ", ".join(x for x in (safe(when), f"waits {clock(wait)}" if wait else "") if x)
        out.append(f"  {a} -->" + (f'|"{label}"|' if label else "") + f" {b}")
    for s in steps:
        back = s.get("sent_back") or {}
        if back.get("to"):
            often = back.get("share")
            text = f"sent back {often * 100:.0f}%" if is_number(often) else "sent back, how often is not known"
            out.append(f'  {s["id"]} -.->|"{text}"| {back["to"]}')
    return out + ["```"]


def table(steps):
    out = ["| Step | Who | Waits before | Work | Reached by | Source |", "|---|---|---|---|---|---|"]
    for s in steps:
        name = f"{s['id']} {s['step']}" + (" (control)" if s.get("control") else "")
        out.append(f"| {cell(name)} | {cell(s['who'])} | {minutes(s.get('wait_minutes'))} | {minutes(s.get('work_minutes'))} "
                   f"| {'Not known' if share(s) is None else f'{share(s) * 100:.0f}%'} | {cell(s.get('source'))} |")
    return out


def amount(t, key):
    """A total for the table. It is a minimum when some of it is unknown, and "Not known" when all of it is."""
    known = {"work": t["known_work"], "wait": t["known_wait"]}.get(key, t["known_work"] and t["known_wait"])
    if not known:
        return "Not known"
    part = {"work": " work", "wait": " waiting", "again": " how often"}.get(key, "")
    missing = [u for u in t["unknown"] if part in u or "share of cases" in u]
    if missing and not t[key]:
        return "Not known"
    return ("at least " if missing else "") + clock(t[key])


def compare(now, new):
    a, b = total(now), total(new)
    rows = [(label, amount(a, key), amount(b, key)) for label, key in
            (("Average time for one case", "all"), ("Hands-on work", "work"), ("Waiting", "wait"), ("Repeats", "again"))]
    timed = [r for r in rows if r[1:] != ("Not known", "Not known")]
    rows = timed + [("Handoffs between people", handoffs(now), handoffs(new)), ("Steps", len(now), len(new))]
    out = ["| | Today | Proposed (estimate) |", "|---|---|---|"] + [f"| {x} | {y} | {z} |" for x, y, z in rows]
    if not (a["known_work"] or a["known_wait"]):
        out += ["", "Nobody has timed today's process, so there is no saving to report yet."]
    return out


def render(p):
    now, new = p["as_is"], p.get("to_be") or []
    out = [f"# Process review: {p['process']}", "",
           f"Status: {p['status']}" + (f", approved by {p['approved_by']}" if p.get("approved_by") else ""),
           f"Process owner: {p['owner']}", f"One case: {p['one_case']}, from {p['starts']} to {p['ends']}. Times are {p['clock']}.", ""]
    if p.get("summary"):
        out += [p["summary"], ""]
    if new:
        out += ["## What changes", ""] + compare(now, new) + [""]
    else:
        t = total(now)
        out += ["## Time today", "", "| | Today |", "|---|---|"]
        out += [f"| {label} | {amount(t, key)} |" for label, key in
                (("Average time for one case", "all"), ("Hands-on work", "work"), ("Waiting", "wait"), ("Repeats", "again"))] + [""]
    if p.get("findings"):
        out += ["## What slows it down or puts it at risk", "", "| | Where | What happens | Evidence | Decision |", "|---|---|---|---|---|"]
        for f in p["findings"]:
            why = f" ({f['why']})" if f.get("why") else ""
            out.append(f"| {f['id']} {f['kind']} | {', '.join(f.get('steps') or [])} | {cell(f.get('what'))} | {cell(f['evidence'])} | {f['decision'].capitalize()}{cell(why) if why else ''} |")
    controls = [s for s in now if s.get("control")]
    if controls:
        out += ["", "## Controls", "", "| Today | What it is there to stop |" + (" In the proposed process |" if new else ""), "|---|---|" + ("---|" if new else "")]
        dropped = {d["id"]: d for d in p.get("dropped") or []}
        for s in controls:
            row = f"| {s['id']} {cell(s['step'])} | {cell(s['control'])} |"
            if new:
                kept = [x["id"] for x in new if s["id"] in (x.get("from") or []) and x.get("control")]
                d = dropped.get(s["id"], {})
                row += f" {', '.join(kept) or d.get('control_kept_by') or 'No longer checked. Risk accepted by ' + cell(d.get('accepted_by'))} |"
            out.append(row)
    out += ["", "## Today", ""] + diagram(now) + [""] + table(now)
    if new:
        out += ["", "## Proposed", ""] + diagram(new) + [""] + table(new)
        out += ["", "## What happens to each step of today", "", "| Today | Proposed |", "|---|---|"]
        gone = {d["id"]: d for d in p.get("dropped") or []}
        for s in now:
            to = [x["id"] for x in new if s["id"] in (x.get("from") or [])]
            if to:
                text = "Becomes " + ", ".join(to)
            else:
                d = gone[s["id"]]
                text = f"Dropped: {d['why']}"
                if d.get("control_kept_by"):
                    text += f". {d['control_kept_by']} does the checking"
                elif d.get("accepted_by"):
                    text += f". Risk: {d['risk']}. Accepted by {d['accepted_by']}"
            out.append(f"| {s['id']} {cell(s['step'])} | {cell(text)} |")
    if p.get("measures"):
        out += ["", "## How we will know", "", "| Measure | Today | Target |", "|---|---|---|"]
        out += [f"| {cell(m.get('measure'))} | {cell(m.get('today'))} | {cell(m.get('target'))} |" for m in p["measures"]]
    if p.get("open_questions"):
        out += ["", "## Open questions", ""] + [f"- {q}" for q in p["open_questions"]]
    return "\n".join(out) + "\n"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = a.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").add_argument("file")
    r = sub.add_parser("render")
    r.add_argument("file")
    r.add_argument("-o", "--out", required=True)
    a = a.parse_args()
    try:
        with open(a.file, encoding="utf-8-sig") as f:
            p = json.load(f)
        if not isinstance(p, dict):
            raise ValueError("the review must be one JSON object")
    except (OSError, ValueError) as e:
        print(f"Could not read the review: {e}", file=sys.stderr)
        return 2
    bad, note = check(p)
    for x in bad:
        print("PROBLEM ", x)
    for x in note:
        print("NOTE    ", x)
    if bad:
        print(f"{len(bad)} to fix")
        return 1
    now, new = p["as_is"], p.get("to_be") or []
    print("\n".join(compare(now, new)) if new else f"Today: {amount(total(now), 'all')} for an average case")
    if a.cmd == "render":
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(render(p))
        print(f"Wrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
