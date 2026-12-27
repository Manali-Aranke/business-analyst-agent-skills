#!/usr/bin/env python3
"""Check a brief for an AI agent, and turn it into a page people can read and sign.

  python brief.py check  brief.json
  python brief.py render brief.json -o brief.md

Exit code: 0 clean, 1 problems found, 2 the file could not be read.
Python 3.9 or newer, no extra packages.
"""
import argparse
import json
import sys

CHOICES = {"person": "A person", "rule": "A fixed rule", "agent": "AI agent"}
LEVELS = ["suggest", "act with approval", "act alone"]
HIGH_STAKES = {"money", "contract", "safety", "legal", "someone's job"}
TOUCHES = HIGH_STAKES | {"customer contact", "personal data", "records"}
UNDO = {"yes", "with effort", "no"}
TESTS = ["normal", "edge", "hand over"]


def highest(step):
    """The most freedom a step may have, from two facts: can it be undone, and what does it touch."""
    stakes = bool(HIGH_STAKES & set(step.get("touches") or []))
    undo = step.get("can_undo")
    if undo == "yes":
        return "act with approval" if stakes else "act alone"
    if undo == "with effort":
        return "act with approval"
    return "suggest" if stakes else "act with approval"


def check(b):
    bad, note = [], []
    questions = " ".join(b.get("open_questions") or []).strip()
    for key in ("process", "owner"):
        if not b.get(key):
            bad.append(f"No {key}")
    goal = b.get("goal") or {}
    if not goal.get("measure"):
        bad.append("The goal needs one measure that will move if this works")
    if goal.get("today") in (None, ""):
        note.append("Nobody knows today's figure for the goal. Measure it before anything is built")
        if not questions:
            bad.append("Today's figure is missing and no open question asks for it")
    elif not goal.get("today_source"):
        bad.append("Today's figure needs a source")
    steps = b.get("steps") or []
    if not steps:
        bad.append("No steps")
    agents, serious, ids = [], [], set()
    for i, s in enumerate(steps, 1):
        sid = s.get("id") or f"step {i}"
        if sid in ids:
            bad.append(f"{sid}: used twice")
        ids.add(sid)
        choice = s.get("choice")
        if choice not in CHOICES:
            bad.append(f"{sid}: choice must be person, rule or agent")
            continue
        if not s.get("step") or not s.get("why"):
            bad.append(f"{sid}: needs the step and why this choice")
        for key in ("minutes_today", "minutes_checking"):
            value = s.get(key)
            if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0):
                bad.append(f"{sid}: {key} must be a number, or null when nobody knows")
        if s.get("minutes_today") is not None and not s.get("minutes_source"):
            bad.append(f"{sid}: minutes_today needs a source")
        if choice == "rule" and not s.get("rule"):
            bad.append(f"{sid}: write the rule out. If you can't, it isn't a fixed rule")
        odd = set(s.get("touches") or []) - TOUCHES
        if odd:
            bad.append(f"{sid}: touches has unknown values: {', '.join(sorted(odd))}. Use: {', '.join(sorted(TOUCHES))}")
        if choice == "rule" and HIGH_STAKES & set(s.get("touches") or []):
            serious.append(sid)
            if not s.get("safeguards"):
                bad.append(f"{sid}: the rule touches {', '.join(sorted(HIGH_STAKES & set(s['touches'])))}. "
                           "Say what limits it, such as a top amount and who looks at a sample")
        if choice != "agent":
            continue
        agents.append(s)
        if s.get("can_undo") not in UNDO:
            bad.append(f"{sid}: can_undo must be yes, with effort or no")
        level = s.get("permission")
        if level not in LEVELS:
            bad.append(f"{sid}: permission must be suggest, act with approval or act alone")
        elif s.get("can_undo") in UNDO:
            top = highest(s)
            if LEVELS.index(level) > LEVELS.index(top):
                bad.append(f"{sid}: '{level}' is too much freedom. The most it can have is '{top}', "
                           f"because undo is '{s['can_undo']}' and it touches {', '.join(s.get('touches') or ['nothing sensitive'])}")
        if level in ("suggest", "act with approval") and not s.get("approver"):
            bad.append(f"{sid}: name the role that approves or uses the suggestion")
        for key, label in (("worst_mistake", "the worst mistake it could make"), ("hand_over_when", "when it hands over to a person")):
            if not s.get(key):
                bad.append(f"{sid}: say {label}")
        for flag in ("reads_outside_text", "sees_private_data", "sends_outside"):
            if not isinstance(s.get(flag), bool):
                bad.append(f"{sid}: {flag} must be true or false")
        kinds = {t.get("kind") for t in s.get("tests") or [] if t.get("given") and t.get("expect")}
        for k in TESTS:
            if k not in kinds:
                bad.append(f"{sid}: no '{k}' test")
        now, checking = s.get("minutes_today"), s.get("minutes_checking")
        if now is not None and checking is not None and checking >= now:
            note.append(f"{sid}: checking takes {checking:g} minutes and doing it by hand takes {now:g}. It saves no time")
    if agents:
        have = [f for f in ("reads_outside_text", "sees_private_data", "sends_outside") if any(s.get(f) is True for s in agents)]
        if len(have) == 3:
            loose = [s.get("id") for s in agents if s.get("sends_outside") and s.get("permission") == "act alone"]
            if loose:
                bad.append(f"{', '.join(loose)}: the agent reads text from outside, sees private data and can send things out. "
                           "Someone could write a message that tricks it. Put a person before anything is sent")
            else:
                note.append("Together the steps read outside text, see private data and send things out. "
                            "Keep the person before the send, and test with a message that tries to give it orders")
        bar = b.get("pass_mark") or {}
        for key, label in (("cases", "how many real cases it is tried on"), ("bar", "the score it has to reach"), ("set_by", "who set the score")):
            if not bar.get(key):
                bad.append(f"Pass mark: say {label}")
    if agents or serious:
        stop = b.get("stop_rule") or {}
        if not stop.get("when") or not stop.get("who"):
            bad.append("Stop rule: say when it is switched off and who does it")
    status = str(b.get("status", "")).casefold()
    if status not in ("draft", "approved"):
        bad.append("Status must be Draft or Approved")
    if status == "approved" and not b.get("approved_by"):
        bad.append("Status is Approved but nobody is named in approved_by")
    return bad, note, agents


def cell(text):
    return str(text if text not in (None, "") else "Not known").replace("|", "/").replace("\n", " ")


def listed(value):
    return [value] if isinstance(value, str) else list(value or [])


def render(b, agents):
    goal = b.get("goal") or {}
    out = [f"# {'AI agent brief' if agents else 'Automation brief'}: {b['process']}", "",
           f"Status: {b['status']}" + (f", approved by {b['approved_by']}" if b.get("approved_by") else ""),
           f"Process owner: {b['owner']}", ""]
    if b.get("summary"):
        out += [b["summary"], ""]
    if not agents:
        out += ["**No step here needs an AI agent.**", ""]
    out += ["## Goal", "", "| Measure | Today | Where today's figure comes from | Target |", "|---|---|---|---|",
            f"| {cell(goal.get('measure'))} | {cell(goal.get('today'))} | {cell(goal.get('today_source'))} | {cell(goal.get('target'))} |", "",
            "## Who does what", "", "| Step | Best done by | Why | Minutes today |", "|---|---|---|---|"]
    for s in b["steps"]:
        now = s.get("minutes_today")
        time = "Not known" if now is None else f"{now:g} ({s.get('minutes_source')})"
        out.append(f"| {s.get('id')} {cell(s['step'])} | {CHOICES[s['choice']]} | {cell(s['why'])} | {cell(time)} |")
    rules = [s for s in b["steps"] if s["choice"] == "rule"]
    if rules:
        out += ["", "## Fixed rules", ""]
        for s in rules:
            out.append(f"- **{s.get('id')}** {s['rule']}")
            out += [f"  - Safeguard: {g}" for g in listed(s.get("safeguards"))]
    for s in agents:
        out += ["", f"## {s.get('id')} {s['step']}", "", "| | |", "|---|---|",
                f"| Freedom | {s['permission'].capitalize()} |", f"| Approved or used by | {cell(s.get('approver') or 'Nobody, it acts alone')} |",
                f"| Can it be undone? | {s['can_undo'].capitalize()} |", f"| Touches | {cell(', '.join(s.get('touches') or []) or 'Nothing sensitive')} |",
                f"| Worst mistake | {cell(s['worst_mistake'])} |",
                f"| Minutes to check the agent | {cell(s.get('minutes_checking'))} |",
                "", "Hands over to a person when:", ""]
        out += [f"- {h}" for h in listed(s["hand_over_when"])]
        out += ["", "| Test | Given | Expected |", "|---|---|---|"]
        out += [f"| {t['kind'].capitalize()} | {cell(t['given'])} | {cell(t['expect'])} |" for t in s["tests"]]
    if agents:
        bar = b["pass_mark"]
        out += ["", "## Before it goes live", "", f"- **Tried on:** {bar['cases']}", f"- **Has to reach:** {bar['bar']}",
                f"- **Score set by:** {bar['set_by']}"]
    if b.get("stop_rule"):
        stop = b["stop_rule"]
        out += ["", "## When to switch it off", "", f"- **When:** {stop['when']}", f"- **Who:** {stop['who']}"]
    if b.get("open_questions"):
        out += ["", "## Open questions", ""] + [f"- {q}" for q in b["open_questions"]]
    return "\n".join(out) + "\n"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").add_argument("brief")
    r = sub.add_parser("render")
    r.add_argument("brief")
    r.add_argument("-o", "--out", required=True)
    a = p.parse_args()
    try:
        with open(a.brief, encoding="utf-8-sig") as f:
            b = json.load(f)
        if not isinstance(b, dict):
            raise ValueError("the brief must be one JSON object")
    except (OSError, ValueError) as e:
        print(f"Could not read the brief: {e}", file=sys.stderr)
        return 2
    bad, note, agents = check(b)
    print(f"{len(b.get('steps') or [])} steps, {len(agents)} for an AI agent, status {b.get('status', 'missing')}")
    for x in bad:
        print("PROBLEM ", x)
    for x in note:
        print("NOTE    ", x)
    if bad:
        print(f"{len(bad)} to fix")
        return 1
    if a.cmd == "render":
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(render(b, agents))
        print(f"Wrote {a.out}")
    else:
        print("The brief is complete. A person still has to approve it")
    return 0


if __name__ == "__main__":
    sys.exit(main())
