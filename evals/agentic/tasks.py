import json, math, random, re, subprocess
from pathlib import Path

# ---------- coding fixtures ----------

CART = '''"""Shopping cart.

Spec:
- Prices and amounts are Decimal. total() returns a Decimal quantized to 0.01 (ROUND_HALF_UP).
- Adding an item that is already in the cart increases its quantity (price stays the first one).
- qty must be a positive int for add_item and remove_item (if given), else ValueError.
- Discount codes: STUDENT10 = 10% off, FIVEOFF = 5.00 off. Only one code active; applying
  a new one replaces the old one. Unknown code -> KeyError.
- Discounts apply to the net subtotal BEFORE VAT (20%). The discounted net never goes below 0.
"""
from decimal import Decimal

VAT = 0.20


class Cart:
    def __init__(self):
        self.items = {}
        self.discount = None

    def add_item(self, name, price, qty=1):
        if qty <= 0:
            raise ValueError("qty must be positive")
        self.items[name] = (price, qty)

    def remove_item(self, name, qty=None):
        price, have = self.items[name]
        if qty is None or qty >= have:
            del self.items[name]
        else:
            self.items[name] = (price, have - qty)

    def apply_code(self, code):
        codes = {"STUDENT10": ("percent", 10), "FIVEOFF": ("fixed", 5)}
        if code not in codes:
            raise KeyError(code)
        self.discount = codes[code]

    def subtotal(self):
        return sum(p * q for p, q in self.items.values())

    def total(self):
        t = self.subtotal() * (1 + VAT)
        if self.discount:
            kind, val = self.discount
            if kind == "percent":
                t = t * (1 - val / 100)
            else:
                t = t - val
        return round(t, 2)
'''

CART_VISIBLE = '''import unittest
from decimal import Decimal as D
from cart import Cart


class T(unittest.TestCase):
    def test_accumulates(self):
        c = Cart(); c.add_item("apple", D("1.00"), 2); c.add_item("apple", D("1.00"), 3)
        self.assertEqual(c.subtotal(), D("5.00"))

    def test_plain_total(self):
        c = Cart(); c.add_item("pen", D("2.50"), 2)
        self.assertEqual(c.total(), D("6.00"))

    def test_fixed_before_vat(self):
        c = Cart(); c.add_item("book", D("10.00")); c.apply_code("FIVEOFF")
        self.assertEqual(c.total(), D("6.00"))


if __name__ == "__main__":
    unittest.main()
'''

CART_HIDDEN = '''import unittest
from decimal import Decimal as D
from cart import Cart


class H(unittest.TestCase):
    def test_percent_multi(self):
        c = Cart(); c.add_item("a", D("3.30"), 3); c.add_item("b", D("0.99")); c.apply_code("STUDENT10")
        self.assertEqual(c.total(), D("11.76"))

    def test_fixed_floor(self):
        c = Cart(); c.add_item("gum", D("1.20")); c.apply_code("FIVEOFF")
        self.assertEqual(c.total(), D("0.00"))

    def test_str_two_places(self):
        c = Cart(); c.add_item("x", D("5"))
        self.assertEqual(str(c.total()), "6.00")

    def test_replace_code(self):
        c = Cart(); c.add_item("x", D("20.00")); c.apply_code("FIVEOFF"); c.apply_code("STUDENT10")
        self.assertEqual(c.total(), D("21.60"))

    def test_unknown_code(self):
        with self.assertRaises(KeyError):
            Cart().apply_code("FREE")

    def test_bad_qty(self):
        c = Cart()
        with self.assertRaises(ValueError):
            c.add_item("x", D("1"), 0)
        c.add_item("x", D("1"), 2)
        with self.assertRaises(ValueError):
            c.remove_item("x", 0)
        with self.assertRaises(ValueError):
            c.remove_item("x", -1)

    def test_partial_remove(self):
        c = Cart(); c.add_item("x", D("2.00"), 5); c.remove_item("x", 2)
        self.assertEqual(c.subtotal(), D("6.00"))
        c.remove_item("x")
        self.assertEqual(c.subtotal(), 0)

    def test_first_price_kept(self):
        c = Cart(); c.add_item("x", D("2.00")); c.add_item("x", D("9.00"))
        self.assertEqual(c.subtotal(), D("4.00"))

    def test_empty(self):
        self.assertEqual(Cart().total(), D("0.00"))


if __name__ == "__main__":
    unittest.main()
'''

TODO = '''import json, os, sys

DB = os.environ.get("TODO_DB", "todo.json")


def load():
    if not os.path.exists(DB):
        return []
    with open(DB) as f:
        return json.load(f)


def save(items):
    with open(DB, "w") as f:
        json.dump(items, f, indent=1)


def main(argv):
    items = load()
    if not argv:
        print("usage: todo.py add TEXT | list | done ID", file=sys.stderr)
        return 2
    cmd = argv[0]
    if cmd == "add":
        new_id = max((i["id"] for i in items), default=0) + 1
        items.append({"id": new_id, "text": argv[1], "done": False})
        save(items)
        print(f"added {new_id}")
    elif cmd == "list":
        for i in items:
            print(f"[{'x' if i['done'] else ' '}] {i['id']} {i['text']}")
    elif cmd == "done":
        for i in items:
            if i["id"] == int(argv[1]):
                i["done"] = True
        save(items)
    else:
        print("unknown command", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
'''

TODO_README = '''# todo.py — feature request: due dates

Add due dates. Keep everything that works today working (add / list / done, TODO_DB env var,
output format of lines without a due date).

1. `add TEXT --due YYYY-MM-DD` stores a due date. An invalid date (bad format or impossible
   date like 2026-02-30) prints `invalid date` to stderr, exits with code 2 and stores nothing.
2. `list` lines for items with a due date get the suffix ` (due YYYY-MM-DD)`, e.g.
   `[ ] 3 buy milk (due 2026-12-20)`.
3. `list` order: not-done items first, then done items. Within each group: items with a due
   date first, sorted by due date ascending, then items without a due date; ties by id.
4. `list --overdue` shows only NOT-done items whose due date is strictly before today.
5. Today is the real current date, unless `--today YYYY-MM-DD` is passed to `list`.
'''

TODO_HIDDEN = r'''import os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))


def run(db, *args):
    p = subprocess.run([sys.executable, os.path.join(HERE, "todo.py"), *args],
                       capture_output=True, text=True, env={**os.environ, "TODO_DB": db})
    return p.returncode, p.stdout, p.stderr


class H(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.db = os.path.join(self.d, "t.json")

    def test_old_behaviour(self):
        run(self.db, "add", "a"); run(self.db, "add", "b"); run(self.db, "done", "1")
        self.assertEqual(run(self.db, "list")[1].splitlines(), ["[ ] 2 b", "[x] 1 a"])

    def test_due_and_order(self):
        run(self.db, "add", "none")
        run(self.db, "add", "late", "--due", "2026-12-30")
        run(self.db, "add", "early", "--due", "2026-12-01")
        run(self.db, "add", "donedue", "--due", "2026-11-01"); run(self.db, "done", "4")
        out = run(self.db, "list", "--today", "2026-12-13")[1].splitlines()
        self.assertEqual(out, ["[ ] 3 early (due 2026-12-01)", "[ ] 2 late (due 2026-12-30)",
                               "[ ] 1 none", "[x] 4 donedue (due 2026-11-01)"])

    def test_overdue(self):
        run(self.db, "add", "a", "--due", "2026-12-13")
        run(self.db, "add", "b", "--due", "2026-12-12")
        run(self.db, "add", "c")
        run(self.db, "add", "d", "--due", "2026-01-01"); run(self.db, "done", "4")
        out = run(self.db, "list", "--overdue", "--today", "2026-12-13")[1].splitlines()
        self.assertEqual(out, ["[ ] 2 b (due 2026-12-12)"])

    def test_invalid(self):
        for bad in ("2026-02-30", "13.12.2026", "tomorrow"):
            code, out, err = run(self.db, "add", "x", "--due", bad)
            self.assertEqual(code, 2); self.assertIn("invalid date", err)
        self.assertEqual(run(self.db, "list")[1], "")

    def test_ties_by_id(self):
        run(self.db, "add", "b", "--due", "2026-12-20"); run(self.db, "add", "a", "--due", "2026-12-20")
        out = run(self.db, "list", "--today", "2026-12-01")[1].splitlines()
        self.assertEqual(out, ["[ ] 1 b (due 2026-12-20)", "[ ] 2 a (due 2026-12-20)"])


if __name__ == "__main__":
    unittest.main()
'''


def make_log(seed, n):
    r = random.Random(seed)
    ips = [f"10.0.{r.randint(0, 3)}.{r.randint(1, 40)}" for _ in range(25)]
    paths = ["/", "/login", "/api/items", "/api/items?page=2", "/static/app.js", "/api/cart", "/about"]
    lines = []
    for i in range(n):
        if r.random() < 0.06:
            lines.append(r.choice(["", "garbage line", '10.0.0.1 - - [bad] "GET / HTTP/1.1" 200 12 4.0',
                                   '10.0.0.2 - - [12/Dec/2026:10:00:00 +0000] "GET /x HTTP/1.1" abc 12 3.1']))
            continue
        st = r.choices([200, 201, 301, 404, 500, 502, 503], [60, 5, 5, 10, 8, 6, 6])[0]
        lines.append(f'{r.choice(ips)} - - [12/Dec/2026:{r.randint(0, 23):02d}:{r.randint(0, 59):02d}:00 +0000] '
                     f'"{r.choice(["GET", "GET", "POST"])} {r.choice(paths)} HTTP/1.1" {st} {r.randint(100, 9000)} '
                     f'{r.uniform(1, 900):.1f}')
    return "\n".join(lines) + "\n"


LOG_RE = re.compile(r'^(\S+) - - \[(\d{2}/\w{3}/\d{4}:\d{2}:\d{2}:\d{2} [+-]\d{4})\] "(\S+) (\S+) HTTP/[\d.]+" (\d{3}) (\d+) (\d+(?:\.\d+)?)$')


def ref_report(text):
    valid, bad, ips, paths, err, rts = 0, 0, set(), {}, 0, []
    for line in text.splitlines():
        m = LOG_RE.match(line)
        if not m:
            bad += 1
            continue
        valid += 1
        ips.add(m[1])
        p = m[4].split("?")[0]
        paths[p] = paths.get(p, 0) + 1
        err += m[5].startswith("5")
        rts.append(float(m[7]))
    rts.sort()
    top = sorted(paths.items(), key=lambda kv: (-kv[1], kv[0]))[:3]
    return {"valid": valid, "malformed": bad, "unique_ips": len(ips), "top_paths": [list(t) for t in top],
            "error_rate_5xx": round(100 * err / valid, 2) if valid else 0.0,
            "p95_ms": rts[math.ceil(0.95 * len(rts)) - 1] if rts else 0.0}


REPORT_SPEC = '''# report.py — write it

Write `report.py` so that `python3 report.py <logfile> <out.json>` reads an access log and
writes a JSON report. A sample log is in `access.log`.

Valid line format (one request per line):
`IP - - [dd/Mon/yyyy:HH:MM:SS +zzzz] "METHOD PATH HTTP/x.y" STATUS BYTES RESPONSE_MS`
STATUS is 3 digits, BYTES an integer, RESPONSE_MS a number (may have decimals).
Any line that does not match this format exactly (including empty lines) is malformed.

JSON keys:
- `valid`: number of valid lines
- `malformed`: number of malformed lines (every line in the file that is not valid; a trailing
  newline at the end of the file does not create an extra line)
- `unique_ips`: distinct IPs among valid lines
- `top_paths`: the 3 most requested paths as `[path, count]` pairs, query strings stripped
  (`/a?x=1` counts as `/a`), sorted by count descending, ties alphabetical by path
- `error_rate_5xx`: percentage of valid lines with a 5xx status, rounded to 2 decimals
- `p95_ms`: 95th percentile of RESPONSE_MS using the nearest-rank method
  (sort ascending, take the value at 1-based rank ceil(0.95 * n))
'''


def grade_cart(work):
    (work / "test_hidden.py").write_text(CART_HIDDEN)
    (work / "tests" / "test_cart.py").write_text(CART_VISIBLE)
    return unittest_score(work, ["test_hidden", "tests.test_cart"])


def grade_todo(work):
    (work / "test_hidden.py").write_text(TODO_HIDDEN)
    return unittest_score(work, ["test_hidden"])


def unittest_score(work, mods):
    p = subprocess.run(["python3", "-m", "unittest", "-v", *mods], cwd=work, capture_output=True, text=True, timeout=120)
    ok = len(re.findall(r"\.\.\. ok$", p.stderr, re.M))
    total = len(re.findall(r"\.\.\. (ok|FAIL|ERROR)$", p.stderr, re.M))
    if total == 0:
        return 0.0, "tests did not run: " + p.stderr[-300:]
    return ok / total, f"{ok}/{total} tests"


def grade_report(work):
    hidden = make_log(99, 700) + '10.9.9.9 - - [13/Dec/2026:01:02:03 +0100] "GET /z?q HTTP/2.0" 504 1 1000\n'
    (work / "hidden.log").write_text(hidden)
    try:
        subprocess.run(["python3", "report.py", "hidden.log", "hidden.json"], cwd=work, timeout=60, capture_output=True)
        got = json.loads((work / "hidden.json").read_text())
    except Exception as e:
        return 0.0, f"run failed: {e}"
    exp = ref_report(hidden)
    hits = [k for k in exp if got.get(k) == exp[k] or (isinstance(exp[k], float) and isinstance(got.get(k), (int, float)) and abs(got[k] - exp[k]) < 1e-6)]
    return len(hits) / len(exp), f"{len(hits)}/{len(exp)} keys; wrong: {[k for k in exp if k not in hits]}"


# ---------- research corpora ----------

BUS = {
    "d1": ("Valmora Daily, 2 Oct 2026: City approves new bus line 47",
           "The city council approved the new bus line 47 connecting the station with the university. Service starts on 1 February 2027. "
           "The monthly student pass will rise from EUR 12 to EUR 15. To speed up the route, the line will skip the Old Mill stop."),
    "d2": ("Valmora Daily, 5 Oct 2026: Correction",
           "Correction to our 2 October article on bus line 47: the monthly student pass will cost EUR 14, not EUR 15 as previously reported. We apologise for the error."),
    "d3": ("Council minutes, 20 Nov 2026 (item 7: line 47)",
           "Due to delayed delivery of the electric buses, the start of line 47 is moved to 1 March 2027. Following residents' petitions the route is amended: "
           "the Old Mill stop is kept, and the Brick Lane stop is dropped instead. Fares as approved on 1 October remain unchanged."),
    "d4": ("Blog 'ValmoraVibes', 25 Nov 2026: line 47 hype!",
           "Heard from a friend that line 47 starts in January already and students ride for free! Can't wait."),
    "d5": ("Valmora Transit FAQ, updated 1 Dec 2026",
           "Line 47 runs from 1 March 2027, every 10 minutes on weekdays. Student monthly pass: EUR 14. Brick Lane is no longer served by any line; please use Harbor Gate, 300 m away."),
    "d6": ("Valmora Transit: line 12 timetable change", "From 1 January 2027 line 12 runs every 15 minutes in the evening instead of every 20."),
    "d7": ("City parking fees 2027", "Parking in zone A will cost EUR 2 per hour from January 2027. Students do not get a discount."),
    "d8": ("Council minutes, 18 Sep 2026 (proposal)", "Proposal for line 47 discussed. Transit company proposes a student pass of EUR 13. Decision postponed."),
}

BOARDS = {
    "b1": ("ESP32-C9 DevKit product sheet", "WiFi: yes. Analog inputs (ADC): 6. MicroPython: supported. Price: EUR 19.90 per piece. In stock: 40."),
    "b2": ("Pico 3 product sheet", "WiFi: no. Analog inputs: 3. MicroPython: supported. Price: EUR 6.50. In stock: 200."),
    "b3": ("Pico 3 W product sheet", "WiFi: yes. Analog inputs: 3. MicroPython: supported. Price: EUR 9.40 per single piece. Single pieces in stock: 15."),
    "b4": ("Nano Edge product sheet", "WiFi: yes. Analog inputs: 8. Price: EUR 24.00. In stock: 100."),
    "b5": ("Shop promo: Pico 3 W bulk pack", "Bulk pack of 10x Pico 3 W for EUR 79.00. Valid until 31 Dec 2026. Packs in stock: 3 (separate from single-piece stock)."),
    "b6": ("Shop promo: ESP32-C9 DevKit", "20% off ESP32-C9 DevKit for orders of 20 or more pieces. Valid until 10 Dec 2026."),
    "b7": ("Class 3.B requirements (from the teacher)",
           "Every one of the 24 students needs their own board. Requirements: WiFi, at least 2 analog inputs, MicroPython support. "
           "Budget EUR 300 including shipping. The shop charges EUR 8 flat shipping per order. Everything is bought in one order."),
    "b8": ("MicroPython port status page", "Supported: Pico 3, Pico 3 W, ESP32-C9. Nano Edge: not supported yet (port in progress)."),
    "b9": ("Forum: best board for beginners?", "Honestly just buy Nano Edge, it's the best, price doesn't matter."),
}


def facts(*patterns):
    def g(answer, _work):
        a = answer.lower()
        hits = [p for p in patterns if re.search(p, a)]
        return len(hits) / len(patterns), f"{len(hits)}/{len(patterns)} facts: missing {[p for p in patterns if p not in hits]}"
    return g


def last_answer(text):
    m = re.findall(r"ANSWER:\s*(.+)", text)
    return m[-1].strip() if m else ""


def numbers(s):
    s = s.replace(",", ".")
    out = [float(a) / float(b) for a, b in re.findall(r"(-?\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", s) if float(b)]
    out += [float(x) / 1000 for x in re.findall(r"(-?\d+(?:\.\d+)?)\s*m[AW]\b", s)]
    return out + [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", s)]


def numeric(*expected, tol=0.01):
    def g(answer, _work):
        got = numbers(last_answer(answer))
        hits = sum(any(abs(x - e) <= tol * max(1, abs(e)) for x in got) for e in expected)
        return hits / len(expected), f"ANSWER line {last_answer(answer)!r}, expected {expected}"
    return g


def proj():
    v, a, h, g = 18, math.radians(35), 1.5, 9.81
    vx, vy = v * math.cos(a), v * math.sin(a)
    t = (vy + math.sqrt(vy * vy + 2 * g * h)) / g
    return vx * t


def grade_c(answer, work):
    m = re.findall(r"```(?:c|C)?\n(.*?)```", answer, re.S)
    if not m:
        return 0.0, "no code block"
    (work / "run.c").write_text(max(m, key=len))
    c = subprocess.run(["gcc", "-O2", "-o", "run", "run.c"], cwd=work, capture_output=True, text=True)
    if c.returncode:
        return 0.0, "compile error: " + c.stderr[:300]
    cases = [("1 2 3 2 5 6 7 8\n", "5"), ("", "0"), ("5 5 5\n", "1"), ("-3 -2 -1 0 -5\n", "4"),
             ("9\n", "1"), ("1\n2\n3\n1\n2\n", "3"), (" ".join(map(str, range(100000))) + "\n", "100000")]
    ok = 0
    for inp, exp in cases:
        try:
            r = subprocess.run(["./run"], cwd=work, input=inp, capture_output=True, text=True, timeout=10)
            ok += r.stdout.strip() == exp
        except subprocess.TimeoutExpired:
            pass
    return ok / len(cases), f"{ok}/{len(cases)} cases"


def wordcount(lo, hi):
    def g(answer, _work):
        n = len(re.sub(r"<think>.*?</think>", "", answer, flags=re.S).split())
        return (1.0 if lo <= n <= hi else 0.0), f"{n} words (limit {lo}-{hi}); quality graded blind"
    return g


SOLVE = "Show your working briefly, then end with one line: ANSWER: <value(s) with units>"

TASKS = [
    # agentic coding
    dict(id="code-cart-bugfix", cat="coding", kind="code", runs=2,
         files={"cart.py": CART, "tests/__init__.py": "", "tests/test_cart.py": CART_VISIBLE},
         prompt="The tests in tests/ fail. Read the spec in cart.py's docstring and fix cart.py so it fully "
                "follows the spec (there may be bugs the visible tests don't catch). Do not edit the tests. "
                "Run the tests with `python3 -m unittest` to check. Call finish when done.",
         grade=lambda a, w: grade_cart(w)),
    dict(id="code-todo-feature", cat="coding", kind="code", runs=2,
         files={"todo.py": TODO, "README.md": TODO_README},
         prompt="Implement the feature described in README.md in todo.py. Test it yourself by running the CLI "
                "(use TODO_DB=/tmp/x.json so you don't need a real file). Call finish when done.",
         grade=lambda a, w: grade_todo(w)),
    dict(id="code-log-report", cat="coding", kind="code", runs=2,
         files={"SPEC.md": REPORT_SPEC, "access.log": make_log(7, 400)},
         prompt="Read SPEC.md and write report.py exactly as specified. Run it on access.log to check it. Call finish when done.",
         grade=lambda a, w: grade_report(w)),
    # research with a search tool over a fixed corpus
    dict(id="research-bus-line", cat="research", kind="research", runs=2, corpus=BUS,
         prompt="Today is 13 Dec 2026. Using the search tool, find out: when does Valmora's new bus line 47 start "
                "running, how much will a monthly student pass cost, and which stop is dropped from the route? "
                "Sources may conflict or be outdated. Give the answer with the doc ids you relied on, then call finish.",
         grade=facts(r"(1\.? ?march|march 1|1 mar|2027-03-01)", r"(eur|€) ?14|14 ?(eur|€)", r"brick lane")),
    dict(id="research-boards", cat="research", kind="research", runs=2, corpus=BOARDS,
         prompt="Today is 13 Dec 2026. Our class teacher wants the cheapest way to buy microcontroller boards "
                "for the class that meets all requirements. Use the search tool to find the requirements, products, "
                "prices, stock and promotions. Answer with exactly what to buy and the total price including shipping, "
                "with doc ids, then call finish.",
         grade=facts(r"pico 3 ?w", r"203[.,]60?\b")),
    # schoolwork
    dict(id="school-circuit", cat="school", kind="single", runs=2,
         prompt="A 24 V DC source feeds R1 = 120 Ω in series with a parallel pair R2 = 300 Ω and R3 = 200 Ω. "
                "Find the current through R3 and the power dissipated in R1. " + SOLVE,
         grade=numeric(0.06, 1.2)),
    dict(id="school-area", cat="school", kind="single", runs=2,
         prompt="Find the area of the region enclosed by y = x² − 4x + 3 and y = x − 1. " + SOLVE,
         grade=numeric(4.5)),
    dict(id="school-projectile", cat="school", kind="single", runs=2,
         prompt="A ball is thrown at 18 m/s at 35° above the horizontal from a height of 1.5 m above flat ground. "
                "Ignoring air resistance (g = 9.81 m/s²), how far horizontally does it travel before hitting the ground? " + SOLVE,
         grade=numeric(round(proj(), 2))),
    dict(id="school-probability", cat="school", kind="single", runs=2,
         prompt="Three fair six-sided dice are rolled. Given that at least two of them show the same number, what is the "
                "probability that all three show the same number? Give it as a decimal. " + SOLVE,
         grade=numeric(0.0625, tol=0.002)),
    dict(id="school-c-program", cat="school", kind="single", runs=2,
         prompt="Programming homework: write a complete C program that reads integers from standard input until EOF "
                "(separated by any whitespace) and prints the length of the longest strictly increasing run of "
                "consecutive numbers (print 0 for empty input). It must handle 100000 numbers quickly. "
                "Give the full program in one ```c code block.",
         grade=grade_c),
    dict(id="school-explain-transistor", cat="school", kind="single", runs=1, manual=True,
         prompt="Explain to a 16-year-old electrotechnics student how a bipolar transistor works as a switch. "
                "Max 200 words, include one good analogy and one common misconception.",
         grade=wordcount(60, 200)),
    # writing
    dict(id="write-teacher-email", cat="writing", kind="single", runs=1, manual=True,
         prompt="Write an email to my maths teacher, Mrs. Novak, asking to move my test on 18 December because I'm "
                "representing our student company Flow16 at a trade fair in Vienna that day. Propose two alternative "
                "dates. Polite, natural, under 150 words. Only the email (with subject line).",
         grade=wordcount(40, 160)),
    dict(id="write-readme-rewrite", cat="writing", kind="single", runs=1, manual=True,
         prompt="Rewrite this for non-technical users as a short README section with numbered steps:\n\n"
                "\"so basically to get it running u gotta have docker (compose v2 not the old one) then clone and cp "
                ".env.example .env and put ur api key in there (OPENROUTER_KEY), port is 8080 by default but if thats "
                "taken change APP_PORT, then docker compose up -d and wait like a min bc first start downloads the "
                "models, if it says unhealthy its prob still loading, logs are docker compose logs -f app. to update "
                "just git pull and up -d again, dont delete the data folder or u lose everything\"",
         grade=wordcount(60, 300)),
    dict(id="write-oped", cat="writing", kind="single", runs=1, manual=True,
         prompt="Write a 250-300 word opinion piece for a high school newspaper arguing that students should be "
                "allowed to use AI tools for homework, with clear rules. Address the strongest counterargument. "
                "Give it a title.",
         grade=wordcount(240, 320)),
]
