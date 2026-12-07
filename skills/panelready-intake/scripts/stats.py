#!/usr/bin/env python3
"""Recompute the p-value of each reported test result, and each Slovin sample size, and say whether the reported value fits.

Usage: python3 stats.py "Table 4.3: t(58) = 2.10, p = .04" "p. 41: F(2, 57) = 3.40, p < .05"
       python3 stats.py "p. 23: Slovin N = 168, e = 5%, n = 118"
       python3 stats.py -f results.txt        (one result per line)
       python3 stats.py --alpha .01 ...       (default alpha: .05)
(Windows: py -3 stats.py ...)

Reads t(df), F(df1, df2), r(df), chi2(df) or χ²(df), and z, each followed by p =, < or >.
Text before the statistic (a locator such as "Table 4.3:") is kept as a label.
t, r and z are two-tailed; F and chi-square use the upper tail. The rounding of the
reported statistic and p is allowed for. Verdicts:
  OK              the reported p fits the statistic
  ONE-TAILED?     it fits only as a one-tailed p
  INCONSISTENT    it does not fit, but it is on the same side of alpha
  DECISION FLIPS  it does not fit, and the recomputed p is on the other side of alpha
  IMPOSSIBLE      a value no test can give (r beyond 1, a negative F or chi-square, p above 1)
  UNREADABLE      no test result found, or the degrees of freedom are missing

A line that names Slovin's (or Yamane's) formula is read as a sample size instead: the
population N, the margin of error e (5%, .05 or 5) and the sample size n the thesis reports
(N and n are case-sensitive). It recomputes n = N / (1 + N e²). Verdicts:
  OK              n is the formula's result, rounded down, to the nearest or up
  BELOW FORMULA   n is smaller than the formula gives
  ABOVE FORMULA   n is larger: right only if the thesis took the formula's result as a minimum
  IMPOSSIBLE      e not between 0 and 100%, or n above N
  UNREADABLE      N, e or n is missing
Needs only the Python standard library.
"""
import argparse
import math
import re
import sys

NUM = r"[-−–]?\s*(?:\d+(?:\.\d*)?|\.\d+)"
RESULT = re.compile(
    r"(?<![A-Za-z])(?P<test>chi-?square|chi2|chi\^2|χ²|χ2|x2|t|F|r|z)\s*"
    r"(?:\(\s*(?P<df1>\d+(?:\.\d+)?)\s*(?:[,;]\s*(?P<df2>\d+(?:\.\d+)?))?\s*(?:,\s*N\s*=\s*[\d,]+\s*)?\))?"
    r"\s*=\s*(?P<stat>" + NUM + r")"
    r".*?(?<![A-Za-z])(?:p|sig\.?)\s*(?:-?value)?\s*(?P<op><=|>=|[=<>≤≥])\s*(?P<p>\d*\.\d+|\d+)",
    re.I)
DF = re.compile(r"(?<![A-Za-z])df\s*=?\s*(\d+(?:\.\d+)?)(?:\s*[,;]\s*(\d+(?:\.\d+)?)(?!\s*[.\d]))?", re.I)
SLOVIN = re.compile(r"slovin|yamane", re.I)
COUNT = r"\s*=\s*(\d{1,3}(?:,\d{3})+(?!\d)|\d+)(\.\d+)?"  # 1,250 or 1250, then any decimals
POP, SAMPLE = re.compile(r"(?<![A-Za-z])N" + COUNT), re.compile(r"(?<![A-Za-z])n" + COUNT)
MARGIN = re.compile(r"(?<![A-Za-z])e\s*=\s*(\d*\.?\d+)\s*(%?)", re.I)


def betacf(a, b, x):
    """Continued fraction for the incomplete beta function (Lentz's method)."""
    tiny = 1e-300
    c, d = 1.0, 1.0 - (a + b) * x / (a + 1)
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 500):
        for aa in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)),
                   -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1.0 + aa * d
            d = 1.0 / (d if abs(d) > tiny else tiny)
            c = 1.0 + aa / c
            c = c if abs(c) > tiny else tiny
            h *= d * c
        if abs(d * c - 1.0) < 1e-15:
            break
    return h


def betainc(a, b, x):
    """Regularized incomplete beta function I_x(a, b)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1) / (a + b + 2):
        return front * betacf(a, b, x) / a
    return 1.0 - front * betacf(b, a, 1 - x) / b


def gammaincc(a, x):
    """Regularized upper incomplete gamma function Q(a, x)."""
    if x <= 0:
        return 1.0
    front = math.exp(-x + a * math.log(x) - math.lgamma(a))
    if x < a + 1:  # series for P(a, x)
        term = total = 1.0 / a
        n = a
        for _ in range(1000):
            n += 1
            term *= x / n
            total += term
            if abs(term) < abs(total) * 1e-15:
                break
        return max(0.0, 1.0 - total * front)
    tiny = 1e-300  # continued fraction for Q(a, x)
    b = x + 1 - a
    c, d = 1.0 / tiny, 1.0 / b
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = b + an / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        if abs(d * c - 1.0) < 1e-15:
            break
    return front * h


def p_value(test, stat, df1, df2):
    """Two-tailed p for t, r and z; upper-tail p for F and chi-square. stat is >= 0."""
    if test == "z":
        return math.erfc(stat / math.sqrt(2))
    if test == "r":
        if stat >= 1:
            return 0.0
        test, stat = "t", stat * math.sqrt(df1 / (1 - stat * stat))
    if test == "t":
        return betainc(df1 / 2, 0.5, df1 / (df1 + stat * stat))
    if test == "F":
        return betainc(df2 / 2, df1 / 2, df2 / (df2 + df1 * stat))
    return gammaincc(df1 / 2, stat / 2)  # chi-square


def half_unit(number):
    """Half of the last reported decimal place: the rounding a reported value allows."""
    decimals = len(number.split(".")[1]) if "." in number else 0
    return 0.5 * 10 ** -decimals


def fmt(p):
    return "<.0001" if p < 0.0001 else ("%.4f" % p).lstrip("0")


def significant(op, p, alpha):
    """True or False if the reported p says which side of alpha it is on, else None."""
    if op == "=":
        return p <= alpha
    if op == "<":
        return True if p <= alpha else None
    return False if p >= alpha else None


def fits(op, p, half, low, high):
    """Whether a reported p (allowing for its rounding) fits the recomputed range low..high."""
    if op == "=":
        return low <= p + half and high >= p - half
    if op == "<":
        return low < p
    return high > p


def count(match):
    """The number a POP or SAMPLE match holds, and its text (for its rounding)."""
    text = match.group(1).replace(",", "") + (match.group(2) or "")
    return float(text), text


def slovin(line):
    """(verdict, label, detail) for a sample size from Slovin's formula, n = N / (1 + N e^2)."""
    label = line.strip()
    pop, sample, margin = POP.search(line), SAMPLE.search(line), MARGIN.search(line)
    if not (pop and sample and margin):
        missing = [name for name, m in (("N", pop), ("e", margin), ("n", sample)) if not m]
        return "UNREADABLE", label, "give %s, e.g. Slovin N = 168, e = 5%%, n = 118" % " and ".join(missing)
    big, _ = count(pop)
    n, n_text = count(sample)
    e = float(margin.group(1))
    if margin.group(2) or e >= 1:  # "5%" or "5" means 5 percent
        e /= 100
    if not 0 < e < 1:
        return "IMPOSSIBLE", label, "the margin of error must be between 0 and 100%"
    if big <= 0 or n <= 0:
        return "IMPOSSIBLE", label, "N and n must be above 0"
    if n > big:
        return "IMPOSSIBLE", label, "the sample n is larger than the population N"
    exact = round(big / (1 + big * e * e), 6)  # 400 at 5% is 200, not 200.00000000000003
    low, high = math.floor(exact), math.ceil(exact)
    shown = "%g" % exact if low == high else "%.2f (%d or %d)" % (exact, low, high)
    detail = "N / (1 + N e²) = %g / (1 + %g × %g²) = %s" % (big, big, e, shown)
    if "." in n_text:  # a sample given with decimals, e.g. 118.31: compare it as rounded
        fits = abs(n - exact) <= half_unit(n_text) + 1e-9
    else:
        fits = low <= n <= high
    if fits:
        return "OK", label, detail
    if n < exact:
        return "BELOW FORMULA", label, detail + "; the reported %s is smaller" % n_text
    return "ABOVE FORMULA", label, (detail + "; the reported %s is larger: right only if the thesis took the formula's "
                                    "result as a minimum and surveyed more" % n_text)


def check(line, alpha):
    """(verdict, label, detail) for one reported result."""
    if SLOVIN.search(line):
        return slovin(line)
    m = RESULT.search(line)
    if not m:
        return "UNREADABLE", line, "no test result with a p-value found"
    label = line.strip()
    test = m.group("test").lower()
    test = {"f": "F"}.get(test, test)
    if test not in ("t", "F", "r", "z"):
        test = "chi2"
    df1 = float(m.group("df1")) if m.group("df1") else None
    df2 = float(m.group("df2")) if m.group("df2") else None
    d = DF.search(line) if df1 is None else None
    if d:  # "t = 2.10, df = 58, p = .04", as thesis tables often put it
        df1, df2 = float(d.group(1)), float(d.group(2)) if d.group(2) else None
    if test != "z" and df1 is None or test == "F" and df2 is None:
        return "UNREADABLE", label, "give the degrees of freedom, e.g. t(58) or F(2, 57)"
    if df1 is not None and df1 <= 0 or df2 is not None and df2 <= 0:
        return "IMPOSSIBLE", label, "degrees of freedom must be above 0"
    raw = re.sub(r"\s", "", m.group("stat")).replace("−", "-").replace("–", "-")
    stat, p_text, op = float(raw), m.group("p"), m.group("op").replace("≤", "<").replace("≥", ">")
    op = op[0] if op in ("<=", ">=") else op
    p = float(p_text)
    if p > 1:
        return "IMPOSSIBLE", label, "a p-value cannot be above 1"
    if test in ("F", "chi2") and stat < 0:
        return "IMPOSSIBLE", label, "%s cannot be negative" % ("F" if test == "F" else "chi-square")
    if test == "r" and abs(stat) > 1:
        return "IMPOSSIBLE", label, "r cannot be beyond -1 or 1"

    size, h = abs(stat), half_unit(raw)
    low = p_value(test, size + h, df1, df2)
    high = p_value(test, max(size - h, 0.0), df1, df2)
    shown = fmt(low) if fmt(low) == fmt(high) else "%s to %s" % (fmt(low), fmt(high))
    tails = "two-tailed" if test in ("t", "r", "z") else "upper tail"
    detail = "recomputed p = %s (%s)" % (shown, tails)
    half = half_unit(p_text)
    if fits(op, p, half, low, high):
        return "OK", label, detail
    if test in ("t", "r", "z") and fits(op, p, half, low / 2, high / 2):
        return "ONE-TAILED?", label, detail + "; the reported p fits a one-tailed test"
    said = significant(op, p, alpha)
    found = True if high <= alpha else False if low > alpha else None
    if said is not None and found is not None and said != found:
        side = "significant" if said else "not significant"
        return "DECISION FLIPS", label, detail + "; reported as %s at alpha %g, but it is not" % (side, alpha)
    return "INCONSISTENT", label, detail


def main(argv):
    parser = argparse.ArgumentParser(description="Recompute reported p-values from their test statistics, and Slovin sample sizes.")
    parser.add_argument("results", nargs="*", help='one result each, e.g. "Table 4.3: t(58) = 2.10, p = .04" or "p. 23: Slovin N = 168, e = 5%%, n = 118"')
    parser.add_argument("-f", "--file", help="a text file with one result per line")
    parser.add_argument("--alpha", type=float, default=0.05, help="significance level (default .05)")
    args = parser.parse_args(argv)
    lines = list(args.results)
    if args.file:
        with open(args.file, encoding="utf-8-sig") as f:
            lines += [l for l in f.read().splitlines() if l.strip()]
    if not lines:
        parser.error("give at least one result")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    counts = {}
    for line in lines:
        verdict, label, detail = check(line, args.alpha)
        counts[verdict] = counts.get(verdict, 0) + 1
        print("%-15s %s  [%s]" % (verdict, label, detail))
    print()
    print("Checked %d: %s" % (len(lines), ", ".join("%d %s" % (n, v) for v, n in sorted(counts.items()))))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
