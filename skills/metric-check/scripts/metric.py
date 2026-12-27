#!/usr/bin/env python3
"""Small calculations for checking a number before someone acts on it.

  python metric.py rates    table.csv --group department --total staff --hits leavers
  python metric.py rates    rows.csv  --group department --outcome left --yes Yes
  python metric.py range    3 16
  python metric.py change   40 48 --percent
  python metric.py compare  10 25 12 25
  python metric.py baseline --total 5000 --positives 200 --accuracy 96
  python metric.py mix      table.csv --period quarter --segment region --total repairs --hits on_time --first Q1 --last Q2

Ranges are 95% (Wilson for one share, Newcombe for the gap between two).
Exit code: 0 worked out, 2 the input could not be used.
Python 3.9 or newer, no extra packages.
"""
import argparse
import csv
import math
import sys

Z = 1.959963984540054


def wilson(k, n):
    if not 0 <= k <= n or n <= 0:
        raise ValueError(f"{k:g} out of {n:g} is not a share")
    p = k / n
    mid = p + Z * Z / (2 * n)
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n))
    d = 1 + Z * Z / n
    return max(0.0, (mid - half) / d), min(1.0, (mid + half) / d)


def gap(k1, n1, k2, n2):
    """Second share minus first, with its 95% range."""
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1)
    l2, u2 = wilson(k2, n2)
    d = p2 - p1
    return d, d - math.hypot(p2 - l2, u1 - p1), d + math.hypot(u2 - p2, p1 - l1)


def pc(x):
    return f"{x * 100:.1f}%"


def load(path, needed):
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        data = list(reader)
        missing = [c for c in needed if c not in (reader.fieldnames or [])]
    if missing:
        raise ValueError(f"no column called {', '.join(missing)}. The file has: {', '.join(reader.fieldnames or [])}")
    if not data:
        raise ValueError("the file has no rows")
    return data


def num(text):
    return float(str(text).replace(",", "").strip())


def rates(a):
    data = load(a.file, [a.group] + ([a.outcome] if a.outcome else [a.total, a.hits]))
    groups = {}
    for r in data:
        g = groups.setdefault(r[a.group], [0, 0])
        if a.outcome:
            g[0] += r[a.outcome].strip().casefold() == a.yes.casefold()
            g[1] += 1
        else:
            g[0] += num(r[a.hits])
            g[1] += num(r[a.total])
    empty = [name for name, (k, n) in groups.items() if n <= 0]
    table = [(name, k, n, k / n, *wilson(k, n)) for name, (k, n) in groups.items() if n > 0]
    by_count = sorted(table, key=lambda t: -t[1])
    by_rate = sorted(table, key=lambda t: -t[3])
    K, N = sum(t[1] for t in table), sum(t[2] for t in table)
    print(f"{'group':<32}{'count':>8}{'of':>9}{'rate':>8}   95% range         share of all")
    for name, k, n, p, lo, hi in by_rate:
        small = f"   under {a.small} in the group" if n < a.small else ""
        print(f"{name[:31]:<32}{k:>8g}{n:>9g}{pc(p):>8}   {pc(lo):>5} to {pc(hi):<6}   {pc(k / K) if K else '-':>6}{small}")
    print(f"{'All':<32}{K:>8g}{N:>9g}{pc(K / N):>8}")
    top_c, top_r = by_count[0], by_rate[0]

    def between(title, x, y):
        d, lo, hi = gap(y[1], y[2], x[1], x[2])
        verdict = "clear" if lo > 0 else "too close to call"
        print(f"{title}, {x[0]} and {y[0]}: {d * 100:.1f} points ({lo * 100:.1f} to {hi * 100:.1f}), {verdict}")

    if top_c[0] == top_r[0]:
        print(f"\n{top_c[0]} is highest by count and by rate")
    else:
        print(f"\nHighest count: {top_c[0]} ({top_c[1]:g}). Highest rate: {top_r[0]} ({pc(top_r[3])}). They are different groups")
    if len(by_rate) > 1:
        between("Gap between the two highest rates", by_rate[0], by_rate[1])
        if top_c[0] not in (by_rate[0][0], by_rate[1][0]):
            between("Gap between the highest rate and the highest count", top_r, top_c)
    for name in empty:
        print(f"{name}: nobody in the group, so it has no rate")


def one_range(a):
    lo, hi = wilson(a.hits, a.total)
    print(f"{a.hits:g} of {a.total:g} is {pc(a.hits / a.total)}. 95% range {pc(lo)} to {pc(hi)}")


def change(a):
    d = a.after - a.before
    unit = " percentage points" if a.percent else ""
    word = "rise" if d > 0 else "fall" if d < 0 else "change"
    print(f"{a.before:g} to {a.after:g}: a {word} of {abs(d):g}{unit}")
    if a.before:
        print(f"Relative to where it started: {abs(d / a.before) * 100:.1f}%")
    else:
        print("It started at zero, so there is no percentage change")


def compare(a):
    d, lo, hi = gap(a.hits1, a.total1, a.hits2, a.total2)
    print(f"First:  {a.hits1:g} of {a.total1:g}, {pc(a.hits1 / a.total1)}")
    print(f"Second: {a.hits2:g} of {a.total2:g}, {pc(a.hits2 / a.total2)}")
    print(f"Gap: {d * 100:+.1f} percentage points. 95% range {lo * 100:+.1f} to {hi * 100:+.1f}")
    print("The range includes zero, so this could be chance" if lo <= 0 <= hi else "The range leaves out zero, so there is a real gap")


def baseline(a):
    if not 0 <= a.positives <= a.total or a.total <= 0:
        raise ValueError("positives must be between zero and the total")
    share = a.positives / a.total
    lazy = max(share, 1 - share)
    says = "yes" if share > 0.5 else "no"
    print(f"{a.positives:g} of {a.total:g} are yes ({pc(share)})")
    print(f'Answering "{says}" every time is right {pc(lazy)} of the time')
    if a.accuracy is not None:
        diff = a.accuracy - lazy * 100
        place = "the same as" if abs(diff) < 0.05 else f"{abs(diff):.1f} points {'above' if diff > 0 else 'below'}"
        print(f"The reported {a.accuracy:g}% is {place} that")
        print("Ask how many of the yes cases it finds, and how many it flags by mistake")


def mix(a):
    data = load(a.file, [a.period, a.segment, a.total, a.hits])
    periods, segments, cell = [], [], {}
    for r in data:
        p, s = r[a.period], r[a.segment]
        if p not in periods:
            periods.append(p)
        if s not in segments:
            segments.append(s)
        k, n = cell.get((p, s), (0, 0))
        cell[p, s] = (k + num(r[a.hits]), n + num(r[a.total]))
    first, last = a.first or periods[0], a.last or periods[-1]
    for p in (first, last):
        if p not in periods:
            raise ValueError(f"no period called {p}. The file has: {', '.join(periods)}")
    if first == last:
        raise ValueError("two periods are needed")
    if not (a.first and a.last):
        print(f"Comparing {first} with {last}, in the order of the file. Use --first and --last to change that\n")

    def total(p):
        k = sum(cell.get((p, s), (0, 0))[0] for s in segments)
        n = sum(cell.get((p, s), (0, 0))[1] for s in segments)
        return k, n, k / n

    moves = []
    print(f"{'':<24}{first:>12}{last:>12}{'change':>12}   share of volume")
    for s in segments:
        (k1, n1), (k2, n2) = cell.get((first, s), (0, 0)), cell.get((last, s), (0, 0))
        w1, w2 = n1 / total(first)[1], n2 / total(last)[1]
        if n1 and n2:
            d = k2 / n2 - k1 / n1
            moves.append((s, d, w1, w2))
            print(f"{s[:23]:<24}{pc(k1 / n1):>12}{pc(k2 / n2):>12}{d * 100:>+9.1f} pt   {pc(w1)} to {pc(w2)}")
        else:
            print(f"{s[:23]:<24} only in one of the two periods")
    a1, a2 = total(first)[2], total(last)[2]
    print(f"{'All':<24}{pc(a1):>12}{pc(a2):>12}{(a2 - a1) * 100:>+9.1f} pt")
    if len(moves) == len(segments) and moves:
        steady = sum((w1 * (cell[last, s][0] / cell[last, s][1])) for s, _, w1, _ in moves)
        print(f"\nWith {first}'s mix kept the same, {last} would be {pc(steady)}")
        if (a2 - a1) and all(d * (a2 - a1) < 0 for _, d, _, _ in moves):
            print("Every group moved the opposite way to the total. The change in the total comes from the mix, not the groups")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("rates")
    c.add_argument("file")
    c.add_argument("--group", required=True)
    c.add_argument("--total")
    c.add_argument("--hits")
    c.add_argument("--outcome")
    c.add_argument("--yes", default="Yes")
    c.add_argument("--small", type=int, default=30)
    c.set_defaults(run=rates)
    c = sub.add_parser("range")
    c.add_argument("hits", type=float)
    c.add_argument("total", type=float)
    c.set_defaults(run=one_range)
    c = sub.add_parser("change")
    c.add_argument("before", type=float)
    c.add_argument("after", type=float)
    c.add_argument("--percent", action="store_true", help="the two values are percentages")
    c.set_defaults(run=change)
    c = sub.add_parser("compare")
    for n in ("hits1", "total1", "hits2", "total2"):
        c.add_argument(n, type=float)
    c.set_defaults(run=compare)
    c = sub.add_parser("baseline")
    c.add_argument("--total", type=float, required=True)
    c.add_argument("--positives", type=float, required=True)
    c.add_argument("--accuracy", type=float, help="the reported accuracy, as a percentage")
    c.set_defaults(run=baseline)
    c = sub.add_parser("mix")
    c.add_argument("file")
    for n in ("--period", "--segment", "--total", "--hits"):
        c.add_argument(n, required=True)
    c.add_argument("--first", help="the earlier period")
    c.add_argument("--last", help="the later period")
    c.set_defaults(run=mix)
    a = p.parse_args()
    if a.cmd == "rates" and not a.outcome and not (a.total and a.hits):
        p.error("rates needs --total and --hits, or --outcome")
    try:
        a.run(a)
    except (OSError, ValueError, ZeroDivisionError) as e:
        print(f"Could not work it out: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
