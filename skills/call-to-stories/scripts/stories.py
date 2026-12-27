#!/usr/bin/env python3
"""Check user stories against the call they came from, then export approved ones.

  python stories.py number transcript.txt
  python stories.py check  stories.md transcript.txt
  python stories.py export stories.md transcript.txt -o stories.csv

Line references (L12) are the line numbers of the transcript file.
Exit code: 0 clean, 1 problems found, 2 a file could not be read.
Python 3.9 or newer, no extra packages.
"""
import argparse
import csv
import re
import sys

SECTIONS = {"open questions": "Q", "decisions": "D", "out of scope": "O", "not used": "N"}
PRIORITIES = {"must", "should", "could", "not agreed"}
VAGUE = ["quick", "quickly", "fast", "easy", "easily", "simple", "user-friendly", "soon", "asap",
         "as soon as possible", "appropriate", "reasonable", "timely", "seamless", "smooth",
         "efficient", "robust", "flexible", "normally", "as needed", "where possible", "if possible"]
# Words that usually mean somebody asked for something or ruled something out.
CUES = re.compile(r"\b(needs?|wants?|must|should|ha(?:s|ve) to|can we|could we|would like|i'd like|i'd love|"
                  r"make sure|can(?:'|no)t|never|always|only|no good|won't)\b", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"(?<![\w-])\+?\d(?:[\s().-]?\d){9,13}(?![\w-])")
UNITS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                                    "fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: (i + 2) * 10 for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}


def plain(text):
    text = text.translate(str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u00a0": " "}))
    return re.sub(r"\s+", " ", text).strip().casefold()


def numbers(text):
    """Every number in the text as a string, with number words turned into digits. 'One' is skipped: it is rarely a count."""
    text = re.sub(r"\b(?:US-|AC|Q|L|D|O|N)\d+\b", " ", text)
    text = re.sub(r"(?<=\d),(?=\d{3})", "", text)
    found = {n.rstrip("0").rstrip(".") if "." in n else str(int(n)) for n in re.findall(r"\d+(?:\.\d+)?", text)}
    words = re.findall(r"[a-z]+", plain(text))
    i = 0
    while i < len(words):
        w = words[i]
        if w in TENS:
            value = TENS[w]
            if i + 1 < len(words) and 0 < UNITS.get(words[i + 1], 0) < 10:
                value += UNITS[words[i + 1]]
                i += 1
            found.add(str(value))
        elif w in UNITS and w != "one":
            found.add(str(UNITS[w]))
        i += 1
    return found


def refs(text):
    """L12, L14-L16 or L14-16 as a set of line numbers."""
    out = set()
    for a, b in re.findall(r"\bL(\d+)(?:\s*(?:-|\u2013|to)\s*L?(\d+))?", text):
        out.update(range(int(a), int(b or a) + 1))
    return out


def parse(text):
    doc = {"status": "", "approved_by": "", "stories": [], "items": {}}
    story = section = None
    for no, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        bare = re.sub(r"[*_`]", "", line)
        head = re.match(r"##\s+(.*)", bare)
        if head:
            title = head.group(1).strip()
            s = re.match(r"(US-\d+)\s*[:.\u2013-]?\s*(.*)", title)
            story = section = None
            if s:
                story = {"id": s.group(1), "title": s.group(2), "line": no, "priority": "", "source": set(),
                         "quotes": [], "text": "", "acs": []}
                doc["stories"].append(story)
            else:
                section = SECTIONS.get(title.casefold())
            continue
        if not story and not section:
            m = re.match(r"(Status|Approved by)\s*:\s*(.*)", bare, re.I)
            if m:
                doc["status" if m.group(1).lower() == "status" else "approved_by"] = m.group(2).strip()
            continue
        body = re.sub(r"^[-+]\s+", "", bare)
        if section:
            m = re.match(rf"({section}\d+)\s*(?:\[([^\]]*)\])?\s*:?\s*(.*)", body)
            if m:
                doc["items"][m.group(1)] = {"lines": refs(m.group(2) or ""), "text": m.group(3), "kind": section}
            continue
        m = re.match(r"(Priority|Source|Quote)\s*:\s*(.*)", body, re.I)
        ac = re.match(r"(AC\d+)\s*(?:\[([^\]]*)\])?\s*:?\s*(.*)", body)
        if m and m.group(1).lower() == "priority":
            story["priority"] = m.group(2).strip()
        elif m and m.group(1).lower() == "source":
            story["source"] |= refs(m.group(2))
        elif m:
            story["quotes"].append(m.group(2).strip().strip('"\u201c\u201d'))
        elif ac:
            story["acs"].append({"id": ac.group(1), "tag": ac.group(2) or "", "text": ac.group(3)})
        elif body and not re.match(r"acceptance criteria", body, re.I):
            story["text"] += " " + body
    return doc


def check(stories_text, transcript_text):
    lines = transcript_text.splitlines()
    doc = parse(stories_text)
    bad, note = [], []
    used = set()

    def said(nums):
        return " ".join(lines[n - 1] for n in sorted(nums) if 0 < n <= len(lines))

    def known(nums, where):
        for n in sorted(nums):
            if not 0 < n <= len(lines) or not lines[n - 1].strip():
                bad.append(f"{where}: L{n} is not a line in the call")

    if not doc["stories"] and not any(i["kind"] == "Q" for i in doc["items"].values()):
        bad.append("No stories and no open questions found. Check the headings against the format in SKILL.md")
    for key, item in doc["items"].items():
        if not item["lines"]:
            bad.append(f"{key}: no line reference")
        known(item["lines"], key)
        used |= item["lines"]
    seen = set()
    for s in doc["stories"]:
        sid = s["id"]
        if sid in seen:
            bad.append(f"{sid}: used twice")
        seen.add(sid)
        if s["priority"].casefold() not in PRIORITIES:
            bad.append(f"{sid}: priority must be Must, Should, Could or Not agreed")
        if not re.search(r"\bas (?:an?|the)\b.+\bi want\b.+\bso that\b", s["text"], re.I):
            bad.append(f"{sid}: needs 'As a ..., I want ..., so that ...'")
        if not s["source"]:
            bad.append(f"{sid}: no source line")
        known(s["source"], sid)
        used |= s["source"]
        if not s["quotes"]:
            bad.append(f"{sid}: no quote from the call")
        spoken = plain(said(s["source"]))
        for q in s["quotes"]:
            if plain(q) not in spoken:
                bad.append(f'{sid}: the quote "{q[:60]}" is not on the lines it cites')
        for n in sorted(numbers(s["title"] + " " + s["text"]) - numbers(said(s["source"]))):
            bad.append(f"{sid}: the number {n} is not on the lines it cites")
        if not s["acs"]:
            bad.append(f"{sid}: no acceptance criteria")
        if len(s["acs"]) > 8:
            note.append(f"{sid}: {len(s['acs'])} acceptance criteria. It may be two stories")
        for ac in s["acs"]:
            where = f"{sid} {ac['id']}"
            own = refs(ac["tag"])
            asks = re.findall(r"\bQ\d+\b", ac["tag"])
            if not own and not asks:
                bad.append(f"{where}: needs a line [L12] or an open question [Q1]")
            known(own, where)
            used |= own
            allowed = said(own | s["source"])
            for q in asks:
                if q not in doc["items"]:
                    bad.append(f"{where}: {q} is not under Open questions")
                else:
                    allowed += " " + doc["items"][q]["text"] + " " + said(doc["items"][q]["lines"])
            for n in sorted(numbers(ac["text"]) - numbers(allowed)):
                bad.append(f"{where}: the number {n} was not said in the call. Ask, or tag it to an open question")
            for w in VAGUE:
                if not asks and re.search(rf"\b{re.escape(w)}\b", ac["text"], re.I):
                    bad.append(f"{where}: '{w}' can't be tested. Ask what it means and tag the question")
    for n, text in enumerate(lines, 1):
        if n not in used and CUES.search(plain(text)) and not re.match(r"\s*analyst\s*:", text, re.I):
            bad.append(f"L{n} may be a request and is not used anywhere: {text.strip()[:90]}")
    for label, rx in (("an email address", EMAIL), ("a phone number", PHONE)):
        if rx.search(stories_text):
            bad.append(f"The stories hold {label}. Take personal details out")
    if doc["status"].casefold() == "approved" and not doc["approved_by"]:
        bad.append("Status is Approved but nobody is named under 'Approved by'")
    if doc["status"].casefold() not in {"draft", "approved"}:
        bad.append("Status must be Draft or Approved")
    return doc, bad, note


def export(doc, path):
    order = {"must": "High", "should": "Medium", "could": "Low", "not agreed": ""}
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Summary", "Issue Type", "Priority", "Description", "Labels"])
        for s in doc["stories"]:
            source = ", ".join(f"L{n}" for n in sorted(s["source"]))
            body = [s["text"].strip(), "", "Acceptance criteria"]
            asks = []
            for a in s["acs"]:
                own = re.findall(r"\bQ\d+\b", a["tag"])
                asks += [q for q in own if q not in asks]
                body.append(f"- {a['text']}" + (f" (not confirmed, see {', '.join(own)})" if own else ""))
            if asks:
                body += ["", "Still open"] + [f"- {q}: {doc['items'][q]['text']}" for q in asks]
            w.writerow([s["title"], "Story", order[s["priority"].casefold()],
                        "\n".join(body + ["", f"Source: {source}"]), s["id"]])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("number").add_argument("transcript")
    for name in ("check", "export"):
        c = sub.add_parser(name)
        c.add_argument("stories")
        c.add_argument("transcript")
        if name == "export":
            c.add_argument("-o", "--out", required=True)
    a = p.parse_args()
    try:
        transcript = open(a.transcript, encoding="utf-8-sig").read()
        stories = "" if a.cmd == "number" else open(a.stories, encoding="utf-8-sig").read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"Could not read a file: {e}", file=sys.stderr)
        return 2
    if a.cmd == "number":
        for n, text in enumerate(transcript.splitlines(), 1):
            print(f"L{n}\t{text}")
        return 0
    doc, bad, note = check(stories, transcript)
    asks = sum(i["kind"] == "Q" for i in doc["items"].values())
    print(f"{len(doc['stories'])} stories, {asks} open questions, status {doc['status'] or 'missing'}")
    for b in bad:
        print("PROBLEM ", b)
    for n in note:
        print("NOTE    ", n)
    if bad:
        print(f"{len(bad)} to fix")
        return 1
    if a.cmd == "export":
        if doc["status"].casefold() != "approved":
            print("Not exported: the stories are still a draft. A person has to approve them first")
            return 1
        export(doc, a.out)
        print(f"Exported {len(doc['stories'])} stories, approved by {doc['approved_by']}, to {a.out}")
        return 0
    print("Every story, number and quote traces to the call, and every request line is accounted for")
    return 0


if __name__ == "__main__":
    sys.exit(main())
