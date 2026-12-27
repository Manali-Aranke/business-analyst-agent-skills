#!/usr/bin/env python3
"""Follow requirements from one document to the next and find where they stop, clash or change.

  python reqs.py scan   brd.docx frd.docx stories.xlsx      numbered items, repeated numbers, lines with figures
  python reqs.py lines  frd.docx                            the document with line numbers
  python reqs.py check  trace.json
  python reqs.py impact trace.json BR-04 --old 5,000        everything linked to one item, and where the old wording appears
  python reqs.py render trace.json -o requirements-check.md

Reads .md, .txt, .csv, .docx and .xlsx. Save a PDF as text first.
Exit code: 0 clean, 1 problems found, 2 a file could not be read.
Python 3.9 or newer, no extra packages.
"""
import argparse
import csv
import io
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
X = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
KINDS = {"conflict": "Documents disagree", "missing": "Not carried forward", "added": "No requirement behind it",
         "id": "Numbering or tracing", "unclear": "Can't be tested as written", "stale": "Not updated after a decision",
         "error": "Mistake in the text", "open": "No document answers this"}
GAPS, CLASHES = {"missing", "added", "id", "stale"}, {"conflict", "id", "stale", "error"}  # which findings answer which problem
GROUPS = [("settle", "Settle first"), ("fix", "Fix in the documents"), ("tidy", "Tidy up")]
ID = r"[A-Z]{1,6}(?:-[A-Z]{1,6})?-?\d{1,4}(?:\.\d+)*"
STANDARDS = {"UTF", "ISO", "SHA", "TLS", "AES", "RFC"}  # UTF-8 at the start of a line is not a requirement
WORDS = {w: str(i) for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
WORDS.update({w: str((i + 2) * 10) for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())})
MONEY = {"£": "pounds", "gbp": "pounds", "€": "euros", "eur": "euros", "$": "dollars", "usd": "dollars", "₹": "rupees", "inr": "rupees"}
SECONDS = {"second": 1, "sec": 1, "minute": 60, "min": 60, "hour": 3600, "hr": 3600}
FIGURE = re.compile(r"(?:(£|€|\$|₹|\b(?:gbp|eur|usd|inr))\s?)?(?<![\w.,-])(\d+(?:,\d{2,3})*(?:\.\d+)?)\s?(k\b|m\b|thousand|million)?\s?"
                    r"(%|percent\b|per cent\b|seconds?\b|secs?\b|minutes?\b|mins?\b|hours?\b|hrs?\b|(?:working |business )?days?\b"
                    r"|weeks?\b|months?\b|years?\b|pounds?\b|euros?\b|dollars?\b|rupees?\b|characters?\b)?", re.I)


# ---------- reading ----------
def xml(z, name):
    data = z.read(name)
    if b"<!DOCTYPE" in data[:2000]:
        raise ValueError(f"{name} has a DOCTYPE, which Office files never have")
    return ElementTree.fromstring(data)


def docx_lines(path):
    def text(node):
        return "".join(t.text or "" if t.tag == W + "t" else " " for t in node.iter() if t.tag in (W + "t", W + "tab", W + "br"))

    def walk(node):
        for child in node:
            if child.tag == W + "p":
                yield text(child)
            elif child.tag == W + "tbl":
                for row in child.iter(W + "tr"):
                    yield " | ".join(" ".join(text(p) for p in cell.iter(W + "p")).strip() for cell in row.findall(W + "tc"))
            elif child.tag == W + "sdt":
                yield from walk(child.find(W + "sdtContent") if child.find(W + "sdtContent") is not None else [])

    with zipfile.ZipFile(path) as z:
        return list(walk(xml(z, "word/document.xml").find(W + "body")))


def xlsx_lines(path):
    out = []
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        shared = []
        if "xl/sharedStrings.xml" in names:
            shared = ["".join(t.text or "" for t in si.iter(X + "t")) for si in xml(z, "xl/sharedStrings.xml").findall(X + "si")]
        titles = [s.get("name") for s in xml(z, "xl/workbook.xml").iter(X + "sheet")]
        sheets = sorted((n for n in names if re.match(r"xl/worksheets/sheet\d+\.xml$", n)), key=lambda n: int(re.findall(r"\d+", n)[0]))
        for i, name in enumerate(sheets):
            out.append(f"# Sheet: {titles[i] if i < len(titles) else i + 1}")
            for row in xml(z, name).iter(X + "row"):
                cells = []
                for c in row.findall(X + "c"):
                    v = c.find(X + "v")
                    if c.get("t") == "s" and v is not None:
                        cells.append(shared[int(v.text)])
                    elif c.get("t") == "inlineStr":
                        cells.append("".join(t.text or "" for t in c.iter(X + "t")))
                    else:
                        cells.append(v.text or "" if v is not None else "")
                out.append(" | ".join(cells))
    return out


def decode(path):
    """Word and PDF tools on Windows often save text in the older Windows encoding."""
    data = Path(path).read_bytes()
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", "replace")


def read(path):
    path = Path(path)
    kind = path.suffix.lower()
    if kind == ".docx":
        lines = docx_lines(path)
    elif kind == ".xlsx":
        lines = xlsx_lines(path)
    elif kind == ".csv":
        lines = [" | ".join(r) for r in csv.reader(io.StringIO(decode(path), newline=""))]
    elif kind in (".md", ".txt"):
        lines = decode(path).splitlines()
    else:
        raise ValueError(f"{path.name}: save it as .docx, .xlsx, .csv, .md or .txt first")
    return [re.sub(r"\s+", " ", x.replace("\u00a0", " ")).strip() for x in lines]


# ---------- small helpers ----------
def plain(text):
    text = str(text).translate(str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"'}))
    return re.sub(r"[\s*_`]+", " ", text).strip().casefold()


def digits(text):
    """'thirty days' as '30 days'."""
    return re.sub(r"\b(" + "|".join(WORDS) + r")\b", lambda m: WORDS[m.group(1).lower()], text, flags=re.I)


def says(line, old):
    """True when the line has the old wording. A number is found in any form: 5,000 or 5000, 30 or 30.00 or thirty."""
    number = re.fullmatch(r"\D{0,3}(\d[\d,]*(?:\.\d+)?)", digits(old.strip()))
    if not number:
        return plain(old) in plain(line)
    value = float(number.group(1).replace(",", ""))
    text = re.sub(rf"\b{ID}\b", lambda m: " " if "-" in m.group(0) else m.group(0), line)
    return any(float(n.replace(",", "")) == value for n in re.findall(r"(?<![\w.,])\d[\d,]*(?:\.\d+)?", digits(text)))


def figures(text):
    """{'time': {10.0: '10 seconds'}, '%': {99.5: '99.5%'}}. Seconds, minutes and hours are compared with each other."""
    text = digits(text)
    out = {}
    for m in FIGURE.finditer(text):
        money, number, scale, unit = (g and g.lower() for g in m.groups())
        if not money and not unit:
            continue
        value = float(number.replace(",", "")) * {"k": 1e3, "thousand": 1e3, "m": 1e6, "million": 1e6}.get(scale, 1)
        name = MONEY[money] if money else unit.rstrip("s") if unit != "%" else unit
        if name in ("percent", "per cent"):
            name = "%"
        elif name in SECONDS:
            value, name = value * SECONDS[name], "time"
        elif name in ("working day", "business day"):
            name = "working days"
        elif not money and name != "%":
            name += "s"
        out.setdefault(name, {})[value] = m.group(0).strip()
    return out


def spread(spec):
    """'US-01 to US-04, US-09' or a list of those, as single numbers."""
    out = []
    for part in ([spec] if isinstance(spec, str) else spec or []):
        for bit in re.split(r"\s*,\s*", part.strip()):
            m = re.fullmatch(r"(.*?)(\d+)\s*(?:to|\.\.|\u2013)\s*(.*?)(\d+)", bit)
            if m and m.group(1) == m.group(3) and int(m.group(2)) <= int(m.group(4)):
                out += [f"{m.group(1)}{n:0{len(m.group(2))}d}" for n in range(int(m.group(2)), int(m.group(4)) + 1)]
            elif bit:
                out.append(bit)
    return out


def squeeze(ids):
    """The other way round: US-01, US-02, US-03 as 'US-01 to US-03'."""
    out, run = [], []

    def close():
        if run:
            out.extend([run[0]] if len(run) == 1 else run if len(run) == 2 else [f"{run[0]} to {run[-1]}"])
        run.clear()
    for i in ids:
        a = re.fullmatch(r"(.*?)(\d+)", i)
        b = re.fullmatch(r"(.*?)(\d+)", run[-1]) if run else None
        if not (a and b and a.group(1) == b.group(1) and int(a.group(2)) == int(b.group(2)) + 1):
            close()
        run.append(i)
    close()
    return ", ".join(out)


def alike(a, b):
    a, b = (set(re.findall(r"[a-z]{3,}", plain(x))) for x in (a, b))
    return not a or not b or len(a & b) / min(len(a), len(b)) >= 0.5


def numbered(lines, prefixes=None):
    """Lines that start with an item number: (number, line, words after it, other numbers on the line)."""
    out = []
    for no, line in enumerate(lines, 1):
        m = re.match(rf"[\s#>|*_+-]*({ID})\b[\s*_:|.)\u2013\u2014-]*(.*)", line)
        if not m or (prefixes and re.match(r"[A-Z-]*[A-Z]", m.group(1)).group(0) not in prefixes):
            continue
        if not prefixes and ("-" not in m.group(1) or m.group(1).split("-")[0] in STANDARDS):
            continue
        rest = m.group(2).strip()
        out.append((m.group(1), no, rest.strip("| *_"), [x for x in re.findall(rf"\b{ID}\b", rest) if "-" in x and x != m.group(1)]))
    return out


def definitions(found):
    """Split numbered lines into definitions and rows of a tracing table, which mostly hold other numbers."""
    defs, rows = {}, []
    for item in found:
        few_words = len(re.findall(r"[A-Za-z]{2,}", re.sub(rf"\b{ID}\b", "", item[2]))) < 4
        same = [f for f in found if f[0] == item[0]]
        if item[3] and few_words and any(f is not item and not (f[3] and few_words) for f in same):
            rows.append(item)
        else:
            defs.setdefault(item[0], []).append(item)
    return defs, rows


# ---------- the trace ----------
class Trace:
    def __init__(self, path):
        path = Path(path)
        self.data = d = json.loads(path.read_text(encoding="utf-8-sig"))
        self.docs = d.get("documents") or []
        self.order = {x["id"]: i for i, x in enumerate(self.docs)}
        self.lines = {x["id"]: read(path.parent / x["file"]) for x in self.docs}
        self.items, self.twice, self.rows, self.bad, self.notes = {}, [], [], [], []
        prefixes = {p for doc in self.docs for p in doc.get("ids") or []}
        for doc in self.docs:
            lines = self.lines[doc["id"]]
            defs, _ = definitions(numbered(lines, set(doc.get("ids") or ["-"])))
            # What the document itself says is linked: a tracing table, or a requirement that names another.
            self.rows += [(doc["id"], *r) for r in numbered(lines, prefixes or {"-"}) if r[3]]
            starts = sorted(x[1] for group in defs.values() for x in group)
            for key, group in defs.items():
                first = group[0]
                end = next((s for s in starts if s > first[1]), len(lines) + 1)
                titled = lines[first[1] - 1].startswith("#")
                stop = next((n for n in range(first[1] + 1, end) if lines[n - 1].startswith("#")
                             or re.match(r"\d+(\.\d+)*\.?\s+[A-Z]", lines[n - 1]) or not (lines[n - 1] or titled)), end)
                if key in self.items:
                    if not alike(self.items[key]["text"], first[2]):
                        self.twice.append((key, [(self.items[key]["doc"], self.items[key]["line"]), (doc["id"], first[1])]))
                    continue
                self.items[key] = {"doc": doc["id"], "line": first[1], "text": first[2], "body": " ".join(lines[first[1] - 1:stop - 1]), "numbered": True}
                other = [x for x in group[1:] if not alike(first[2], x[2])]
                if other:
                    self.twice.append((key, [(doc["id"], first[1])] + [(doc["id"], x[1]) for x in other]))
        for x in d.get("items") or []:
            where, body = self.at(x.get("at", ""), f"Item {x.get('id')}")
            if where:
                self.items[x["id"]] = {"doc": where[0], "line": where[1], "text": x.get("text") or body, "body": body}
        self.up, self.down, self.reason, self.topics = {}, {}, {}, {}
        for topic in d.get("topics") or []:
            name, before = topic.get("name") or "A topic without a name", []
            self.topics[name] = cells = {}
            for doc in self.order:
                for ref in spread((topic.get("where") or {}).get(doc)):
                    key = ref
                    if re.fullmatch(r"L\d+(\s*-\s*L?\d+)?", ref):
                        key = f"{doc} {ref}"
                        where, body = self.at(key, name)
                        if where:
                            self.items.setdefault(key, {"doc": doc, "line": where[1], "text": body, "body": body})
                    elif ref not in self.items or self.items[ref]["doc"] != doc:
                        self.bad.append(f"{name}: {ref} is not an item in {doc}")
                        continue
                    cells.setdefault(doc, []).append(key)
                for child in cells.get(doc, []):
                    for parent in before:
                        self.up.setdefault(child, []).append(parent)
                        self.down.setdefault(parent, []).append(child)
                before = cells.get(doc) or before
            for doc in set(topic.get("where") or {}) - set(self.order):
                self.bad.append(f"{name}: {doc} is not under documents")
            if topic.get("differs_because"):
                self.reason[name] = topic["differs_because"]
        self.in_topic = {k for cells in self.topics.values() for keys in cells.values() for k in keys}
        for link in d.get("links") or []:
            for child in spread(link.get("items")):
                for parent in spread(link.get("from")):
                    for i in (child, parent):
                        if i not in self.items:
                            self.bad.append(f"Link {child} from {parent}: {i} is not in the documents or under items")
                    self.up.setdefault(child, []).append(parent)
                    self.down.setdefault(parent, []).append(child)
                    if link.get("differs_because"):
                        self.reason[child, parent] = link["differs_because"]
        self.findings = d.get("findings") or []
        self.left_out = d.get("left_out") or []
        self.starts = d.get("starts_here") or []

    def named(self, spec):
        """Item numbers, ranges, places such as 'PID L30', or the name of a topic."""
        return [i for part in ([spec] if isinstance(spec, str) else spec or []) for i in ([part] if part in self.topics else spread(part))]

    def body(self, keys):
        return " ".join(self.items[k]["body"] for k in keys if k in self.items)

    def pairs(self):
        """What has to agree: (name, text) for the later item and the earlier one, and the ids that a finding can use for it."""
        for child, parents in self.up.items():
            for p in parents:
                if child in self.items and p in self.items and not {child, p} <= self.in_topic and (child, p) not in self.reason:
                    yield child, self.items[child]["body"], p, self.items[p]["body"], {child, p}
        for name, cells in self.topics.items():
            docs = list(cells)
            for a, b in zip(docs[1:], docs):
                if name not in self.reason:
                    yield f"'{name}' in {a}", self.body(cells[a]), f"in {b}", self.body(cells[b]), {name}

    def at(self, ref, who):
        """'FRD L12-L14' to (('FRD', 12), text). Records a problem when it doesn't exist."""
        m = re.fullmatch(r"(.+?)\s+L(\d+)(?:\s*-\s*L?(\d+))?", str(ref).strip())
        if not m or m.group(1) not in self.lines:
            self.bad.append(f"{who}: '{ref}' should be a document and a line, such as {self.docs[0]['id'] if self.docs else 'BRD'} L12")
            return None, ""
        doc, a, b = m.group(1), int(m.group(2)), int(m.group(3) or m.group(2))
        if not 1 <= a <= b <= len(self.lines[doc]):
            self.bad.append(f"{who}: {doc} has {len(self.lines[doc])} lines, so {ref} does not exist")
            return None, ""
        return (doc, a), " ".join(self.lines[doc][a - 1:b])

    def reach(self, key, way):
        seen, todo = [], [key]
        while todo:
            for n in way.get(todo.pop(0), []):
                if n not in seen and n != key:
                    seen.append(n)
                    todo.append(n)
        return seen

    def mismatches(self):
        """Linked items that give different figures for the same kind of thing."""
        for later, a, earlier, b, ids in self.pairs():
            a, b = figures(a), figures(b)
            for unit in a:
                if unit in b and not set(a[unit]) & set(b[unit]):
                    yield later, earlier, ", ".join(a[unit].values()), ", ".join(b[unit].values()), ids

    def check(self):
        bad, notes, items = self.bad, self.notes, self.items
        if len(self.docs) < 2:
            bad.append("Two or more documents are needed under documents")
            return
        for doc in self.docs:
            if not any(i["doc"] == doc["id"] for i in items.values()):
                bad.append(f"{doc['id']}: no items. Give the number prefixes under ids, or list the requirements under items")
        def told_by(kinds):
            return {i for f in self.findings if f.get("kind") in kinds for i in self.named(f.get("items"))}

        told, gaps, clashes = told_by(KINDS), told_by(GAPS), told_by(CLASHES)
        out = {i for x in self.left_out for i in self.named(x.get("items"))}
        begin = {i for x in self.starts for i in self.named(x.get("items"))}
        for i in sorted((told | out | begin) - set(items) - set(self.topics)):
            bad.append(f"{i} is in a finding, left_out or starts_here and is not in the documents, under items or a topic")
        for name, cells in self.topics.items():
            docs = [self.order[x] for x in cells]
            if not docs:
                bad.append(f"'{name}' has no place in any document")
                continue
            if docs[-1] < len(self.docs) - 1 and name not in gaps | out:
                bad.append(f"'{name}' stops at {self.docs[docs[-1]]['id']}, nothing later covers it")
            if docs[0] > 0 and name not in gaps | begin:
                bad.append(f"'{name}' starts at {self.docs[docs[0]]['id']}, with no requirement behind it")
            for n in range(docs[0], docs[-1]):
                if n not in docs:
                    notes.append(f"'{name}' skips {self.docs[n]['id']}. Check that it isn't needed there")
        last = len(self.docs) - 1
        for key, i in items.items():
            if key in self.in_topic:
                continue
            level = self.order[i["doc"]]
            if level < last and not self.down.get(key) and key not in gaps | out:
                bad.append(f"{key} ({i['doc']} L{i['line']}) stops here, nothing later covers it: {i['text'][:80]}")
            if level and not self.up.get(key) and key not in gaps | out | begin:
                bad.append(f"{key} ({i['doc']} L{i['line']}) has no requirement behind it: {i['text'][:80]}")
        for child, parents in self.up.items():
            for p in parents:
                if child in items and p in items and self.order[items[child]["doc"]] <= self.order[items[p]["doc"]]:
                    bad.append(f"Link {child} from {p}: {p} should be in an earlier document")
        for key, places in self.twice:
            if key not in clashes:
                bad.append(f"{key} is used for two different things: " + " and ".join(f"{d} L{n}" for d, n in places))
        for later, earlier, a, b, ids in self.mismatches():
            if not ids & clashes:
                bad.append(f"{later} says {a} and {earlier} says {b}. Make it a finding, or give differs_because")
        for doc, key, no, _, others in self.rows:
            for other in others:
                if key in items and other in items and items[key]["doc"] != items[other]["doc"] \
                        and other not in self.reach(key, self.down) + self.reach(key, self.up):
                    notes.append(f"{doc} L{no} says {key} and {other} are linked. Your links don't, so say which is right")
        seen = set()
        order = [[g for g, _ in GROUPS].index(f["group"]) for f in self.findings if f.get("group") in dict(GROUPS)]
        if order != sorted(order):
            notes.append("The page shows the findings as settle, fix, tidy. Number them in that order")
        for f in self.findings:
            who = f.get("id") or "A finding"
            if not f.get("id") or who in seen:
                bad.append(f"{who}: every finding needs its own id")
            seen.add(who)
            if f.get("kind") not in KINDS:
                bad.append(f"{who}: kind must be one of {', '.join(KINDS)}")
            if f.get("group") not in dict(GROUPS):
                bad.append(f"{who}: group must be settle, fix or tidy")
            if not f.get("what"):
                bad.append(f"{who}: say what is wrong")
            if f.get("group") == "settle" and not (f.get("ask") and f.get("for") and f.get("effect")):
                bad.append(f"{who}: something to settle needs effect, ask and for (who can answer)")
            if f.get("group") in ("fix", "tidy") and not f.get("fix"):
                bad.append(f"{who}: say what to change under fix, or move it to settle")
            if f.get("group") == "fix" and not f.get("basis"):
                bad.append(f"{who}: give the basis for the fix, such as a decision or a change request. Without one it is for its owner to settle")
            proof = f.get("evidence") or []
            if len(proof) < (2 if f.get("kind") in ("conflict", "stale") else 1):
                bad.append(f"{who}: needs {'two pieces' if f.get('kind') in ('conflict', 'stale') else 'a piece'} of evidence, each with at and quote")
            for e in proof:
                where, text = self.at(e.get("at", ""), who)
                if where and (not e.get("quote") or plain(e["quote"]) not in plain(text)):
                    bad.append(f"{who}: \"{str(e.get('quote'))[:60]}\" is not on {e['at']}")
        for x in self.left_out:
            if not x.get("reason"):
                bad.append(f"left_out {x.get('items')}: needs a reason")
            where, _ = self.at(x.get("at", ""), f"left_out {x.get('items')}")
        for x in self.starts:
            if not x.get("reason"):
                bad.append(f"starts_here {x.get('items')}: needs a reason")
        if self.data.get("rows") and self.data["rows"] not in self.order:
            bad.append("rows must be the id of a document")
        if not self.data.get("summary"):
            bad.append("summary is missing: say in one or two sentences whether these documents are ready, and what comes first")
        for key, i in items.items():
            parents = self.reach(key, self.up)
            if parents and key not in told:
                above = self.body(parents)
                extra = [t for u, v in figures(i["body"]).items() if u not in figures(above) for n, t in v.items()
                         if (u, n) != ("%", 100) and not says(above, f"{n:.10g}")]
                if extra:
                    notes.append(f"{key} gives {', '.join(extra)}, and nothing above it does. Check who agreed that")

    def render(self):
        d, items = self.data, self.items

        def cell(x):
            return str(x).replace("|", "\\|").replace("\n", " ").strip()

        def short(x):
            return x if len(x) <= 90 else x[:90].rsplit(" ", 1)[0] + " ..."

        def where(f):
            return "<br>".join(f"{e['at']}: \"{cell(e['quote'])}\"" for e in f["evidence"])

        out = [f"# Requirements check: {d.get('project', 'project')}", "", d["summary"], "", "## Documents compared", "",
               "| | Document | Version | Numbered requirements |", "|---|---|---|---|"]
        out += [f"| {x['id']} | {cell(x.get('name', x['file']))} | {cell(x.get('version') or 'Not stated')} | "
                f"{sum(i['doc'] == x['id'] and 'numbered' in i for i in items.values()) if x.get('ids') else 'Not numbered'} |" for x in self.docs]
        for group, title in GROUPS:
            rows = [f for f in self.findings if f["group"] == group]
            if not rows:
                continue
            last = "What it could cause" if group == "settle" else "Change"
            out += ["", f"## {title}", "", f"| | Problem | Where | {last} |", "|---|---|---|---|"]
            for f in rows:
                end = f["effect"] if group == "settle" else f["fix"] + (f" Basis: {f['basis']}" if f.get("basis") else "")
                out.append(f"| {f['id']} | **{KINDS[f['kind']]}.** {cell(f['what'])} | {where(f)} | {cell(end)} |")
        asks = {}
        for f in self.findings:
            if f.get("ask"):
                asks.setdefault(f.get("for") or "To be decided", []).append(f)
        if asks:
            out += ["", "## Questions to send"]
            for who, group in asks.items():
                out += ["", f"**{cell(who)}**", ""] + [f"- {f['id']}: {f['ask']}" for f in group]
        # A short brief with three goals is too coarse to be the rows, so the next document is used then.
        first, second = (sum(i["doc"] == x["id"] for i in items.values()) for x in self.docs[:2])
        base = d.get("rows") or self.docs[1 if first * 2 < second else 0]["id"]
        out += ["", "## How the requirements connect", "", "| " + " | ".join(x["id"] for x in self.docs) + " |", "|---" * len(self.docs) + "|"]
        shown = set(self.in_topic)
        for name, cells in self.topics.items():
            row = [squeeze(k.split(" ", 1)[-1] for k in cells.get(x["id"], [])) or "Nothing" for x in self.docs]
            out.append(f"| {cell(name)} | " + " | ".join(row) + " |")
        if self.topics:
            head = out.index("| " + " | ".join(x["id"] for x in self.docs) + " |")
            out[head:head + 2] = ["| Topic | " + " | ".join(x["id"] for x in self.docs) + " |", "|---" * (len(self.docs) + 1) + "|"]
        for key, i in items.items():
            if i["doc"] != base or key in self.in_topic:
                continue
            near = [key] + self.reach(key, self.up) + self.reach(key, self.down)
            shown |= set(near)
            row = []
            for x in self.docs:
                here = [n for n in items if n in near and items[n]["doc"] == x["id"]]
                row.append(f"{key} {cell(short(i['text']))}" if x["id"] == base else squeeze(here) or "Nothing")
            out.append(("|  | " if self.topics else "| ") + " | ".join(row) + " |")
        loose = [k for k in items if k not in shown]
        if loose:
            out += ["", f"Not connected to anything in {base}: {squeeze(loose)}."]
        if self.left_out:
            out += ["", "## Left out on purpose", ""] + [f"- {squeeze(self.named(x['items']))}: {x['reason']} ({x['at']})" for x in self.left_out]
        if self.starts:
            out += ["", "## Starts later for a reason", ""] + [f"- {squeeze(self.named(x['items']))}: {x['reason']}" for x in self.starts]
        if self.reason:
            out += ["", "## Figures that differ for a reason", ""] + [f"- {k if isinstance(k, str) else ' and '.join(k)}: {why}" for k, why in self.reason.items()]
        return "\n".join(out) + "\n"


# ---------- commands ----------
def scan(paths):
    for p in paths:
        lines = read(p)
        defs, rows = definitions(numbered(lines))
        by = {}
        for key in defs:
            by.setdefault(re.match(r"[A-Z-]*[A-Z]", key).group(0), []).append(key)
        print(f"\n== {Path(p).name}: {len(lines)} lines")
        print("Numbered items: " + ("; ".join(f"{k} ({len(v)}) {squeeze(v)}" for k, v in by.items()) or "none, so list the requirements yourself"))
        for key, group in defs.items():
            if len(group) > 1 and any(not alike(group[0][2], g[2]) for g in group[1:]):
                print(f"  Used more than once: {key} " + " / ".join(f"L{g[1]} {g[2][:60]}" for g in group))
        for key, no, _, others in rows:
            print(f"  Tracing row L{no}: {key} with {', '.join(others)}")
        print("Lines with figures:")
        for no, line in enumerate(lines, 1):
            if figures(line) or re.search(r"(?<![\w.,])\d{1,3}(?:,\d{2,3})+(?![\w,])", line):
                print(f"  L{no} {line[:170]}")


def impact(t, key, old):
    if key in t.topics:
        print(f"{key}:")
        for n in (k for cells in t.topics[key].values() for k in cells):
            print(f"  {n}: {t.items[n]['text'][:150]}")
    elif key not in t.items:
        print(f"{key} is not in the documents, under items or a topic")
        return 1
    for title, way in (("Comes from", t.up), ("Leads to", t.down)):
        print(title + ":")
        for n in t.reach(key, way) or []:
            i = t.items.get(n)
            print(f"  {n} {i['doc']} L{i['line']}: {i['text'][:150]}" if i else f"  {n} is not in the documents")
        if not way.get(key):
            print("  nothing" if key not in t.topics else "  see the list above")
    if old:
        print(f"Lines that say '{old}', linked or not:")
        for name in dict.fromkeys(x["file"] for x in t.docs):
            doc = next(x["id"] for x in t.docs if x["file"] == name)
            for no, line in enumerate(t.lines[doc], 1):
                if says(line, old):
                    print(f"  {doc} L{no} {line[:170]}")
    return 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("scan").add_argument("files", nargs="+")
    sub.add_parser("lines").add_argument("file")
    sub.add_parser("check").add_argument("trace")
    c = sub.add_parser("impact")
    c.add_argument("trace")
    c.add_argument("item")
    c.add_argument("--old", help="the old value or wording, to find mentions nobody linked")
    c = sub.add_parser("render")
    c.add_argument("trace")
    c.add_argument("-o", "--out", required=True)
    a = p.parse_args()
    try:
        if a.cmd == "scan":
            scan(a.files)
            return 0
        if a.cmd == "lines":
            print("\n".join(f"L{n}\t{x}" for n, x in enumerate(read(a.file), 1)))
            return 0
        t = Trace(a.trace)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, ElementTree.ParseError) as e:
        print(f"Could not read a file: {type(e).__name__}: {e}", file=sys.stderr)
        return 2
    if a.cmd == "impact":
        return impact(t, a.item, a.old)
    t.check()
    print(f"{len(t.items)} requirements in {len(t.docs)} documents, {len(t.topics)} topics, {sum(map(len, t.up.values()))} links, {len(t.findings)} findings")
    for b in t.bad:
        print("PROBLEM ", b)
    for n in t.notes:
        print("NOTE    ", n)
    if t.bad:
        print(f"{len(t.bad)} to fix")
        return 1
    if a.cmd == "render":
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(t.render())
        print(f"Wrote {a.out}")
        return 0
    print("Every listed requirement is traced, explained or in a finding, and every quote is on its line")
    loose = [x["id"] for x in t.docs if not x.get("ids")]
    if loose:
        print(f"{', '.join(loose)}: no numbered requirements, so anything you didn't list there has not been checked")
    return 0


if __name__ == "__main__":
    sys.exit(main())
