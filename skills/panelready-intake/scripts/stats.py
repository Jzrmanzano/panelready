#!/usr/bin/env python3
"""Recompute the p-value of each reported test result, each Slovin sample size, and a feasibility
study's financial measures, and say whether the reported value fits.

Usage: python3 stats.py "Table 4.3: t(58) = 2.10, p = .04" "p. 41: F(2, 57) = 3.40, p < .05"
       python3 stats.py "p. 23: Slovin N = 168, e = 5%, n = 118"
       python3 stats.py "Table 6.9: flows = -1,500,000; 420,000; 480,000; 520,000; rate = 12%; NPV = 324,123; IRR = 21.4%; payback = 3.2 years"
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

A line that names NPV, IRR, payback, ROI or the break-even point (BEP) is read as a
feasibility study's financial measures, each checked on its own:
  flows = ...       the net cash flows by year, year 0 first: the initial investment as a
                    negative number (or as "investment = ...", with the yearly inflows after it).
                    Separate them with semicolons; (1,500,000) is negative and P or ₱ is ignored.
  rate = 12%        the discount rate, for NPV, discounted payback and the IRR decision
  NPV = ...         sum of flow / (1 + rate)^year, year 0 not discounted. The reported NPV may
                    differ by the rounding of three-decimal discount factors.
  IRR = 21.4%       the rate at which NPV is 0, within half a point (theses often interpolate
                    between two trial rates)
  payback = 3.2 years (or "3 years and 2 months"); "discounted payback" uses the discounted flows
  ROI = 16.7%       with "net income = ..." and "investment = ...": net income / investment
  BEP = 10,000      with "fixed costs = ...", "price = ..." and "variable cost = ..." per unit:
                    fixed / (price - variable) units, or that many units times the price in sales
Verdicts:
  OK              the reported value fits
  INCONSISTENT    it does not fit, but leads to the same decision (the detail may say which
                  common slip it fits, such as an NPV whose year 0 was discounted)
  DECISION FLIPS  the recomputed NPV has the other sign, or the IRR is on the other side of the rate
  IMPOSSIBLE      flows that never change sign (no IRR) or never recover the investment, or a
                  price that does not cover the variable cost
  UNREADABLE      a value the measure needs is missing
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


# ---------------------------------------------------------------- a feasibility study's financial measures

FINANCE = re.compile(r"(?<![A-Za-z])(?:npv|irr|payback|roi|bep|break[- ]?even)(?![A-Za-z])", re.I)
AMOUNT = r"(\(?)\s*([-−–]?)\s*(?:₱|PHP|Php|P(?=\s?\d))?\s*(\d{1,3}(?:,\d{3})+(?!\d)|\d+)(\.\d+)?\s*(\)?)"
AMOUNT_RE = re.compile(AMOUNT)
PERCENT = r"(\d*\.?\d+)\s*(%?)"
KEYWORDS = r"(?:(?:discount\s+)?rate|npv|irr|(?:discounted\s+)?payback|roi|investment|net\s+(?:income|profit)|bep|break[- ]?even|fixed|price|variable)"
FIELDS = {
    "flows": re.compile(r"(?<![A-Za-z])(?:net\s+)?(?:cash\s+)?flows?\s*[=:]\s*(.*?)\s*(?=[;,]?\s*" + KEYWORDS + r"(?![A-Za-z])|$)", re.I),
    "rate": re.compile(r"(?<![A-Za-z])(?:discount\s+)?rate\s*[=:]\s*" + PERCENT, re.I),
    "investment": re.compile(r"(?<![A-Za-z])(?:initial\s+|total\s+)?investment\s*[=:]\s*" + AMOUNT, re.I),
    "npv": re.compile(r"(?<![A-Za-z])npv\s*[=:]\s*" + AMOUNT, re.I),
    "irr": re.compile(r"(?<![A-Za-z])irr\s*[=:]\s*" + PERCENT, re.I),
    "payback": re.compile(r"(?<![A-Za-z])(discounted\s+)?payback(?:\s+period)?\s*[=:]\s*(\d*\.?\d+)\s*(?:years?|yrs?)?"
                          r"(?:\s*(?:and\s+)?(\d*\.?\d+)\s*months?)?", re.I),
    "roi": re.compile(r"(?<![A-Za-z])roi\s*[=:]\s*" + PERCENT, re.I),
    "income": re.compile(r"(?<![A-Za-z])net\s+(?:income|profit)\s*[=:]\s*" + AMOUNT, re.I),
    "bep": re.compile(r"(?<![A-Za-z])(?:bep|break[- ]?even(?:\s+point)?)(?:\s+in\s+(units|sales|pesos))?\s*[=:]\s*" + AMOUNT
                      + r"\s*(units?|pcs|pieces)?", re.I),
    "fixed": re.compile(r"(?<![A-Za-z])fixed\s+costs?\s*[=:]\s*" + AMOUNT, re.I),
    "price": re.compile(r"(?<![A-Za-z])(?:selling\s+)?price(?:\s+per\s+unit)?\s*[=:]\s*" + AMOUNT, re.I),
    "variable": re.compile(r"(?<![A-Za-z])variable\s+costs?(?:\s+per\s+unit)?\s*[=:]\s*" + AMOUNT, re.I),
}


def amount(groups):
    """(value, digits as written) from AMOUNT's groups: (1,500,000) and -1,500,000 are negative."""
    opening, sign, whole, decimals, closing = groups
    text = whole.replace(",", "") + (decimals or "")
    value = float(text)
    return (-value if sign or (opening and closing) else value), text


def money(x):
    return "{:,.2f}".format(x)


def present_value(rate, flows):
    return sum(cf / (1 + rate) ** t for t, cf in enumerate(flows))


def internal_rate(flows):
    """The rate between -99% and 1000% at which the NPV is 0, by bisection; None if there is none."""
    lo, hi = -0.99, 10.0
    f_lo = present_value(lo, flows)
    if f_lo * present_value(hi, flows) > 0:
        return None
    for _ in range(200):
        mid = (lo + hi) / 2
        f_mid = present_value(mid, flows)
        if f_lo * f_mid <= 0:
            hi = mid
        else:
            lo, f_lo = mid, f_mid
    return (lo + hi) / 2


def payback_years(flows):
    """Years until the running total of the flows reaches 0, within the year it does; None if it never does."""
    total = flows[0]
    if total >= 0:
        return 0.0
    for year, cf in enumerate(flows[1:], 1):
        if cf > 0 and total + cf >= 0:
            return year - 1 + -total / cf
        total += cf
    return None


def finance(line):
    """[(verdict, label, detail)], one for each measure the line reports."""
    m = re.match(r"\s*([^:=]{1,60}?):\s", line)
    where = m.group(1) + ": " if m and not FINANCE.search(m.group(1)) else ""
    found = {name: rx.search(line) for name, rx in FIELDS.items()}
    out = []

    def label(name, match):
        return where + match.group(0).strip().rstrip(";,")

    flows, why_not = None, "give the cash flows from year 0, e.g. flows = -1,500,000; 420,000; 480,000"
    if found["flows"]:
        text = re.sub(r"(?<![A-Za-z])(?:year|yr|y)\s*\d+\s*[:=]?", " ", found["flows"].group(1), flags=re.I)
        flows = [amount(a.groups())[0] for a in AMOUNT_RE.finditer(text)]
        if found["investment"] and flows and flows[0] >= 0:
            flows = [-abs(amount(found["investment"].groups())[0])] + flows
        if len(flows) < 2:
            flows, why_not = None, "give at least two cash flows, year 0 first"
        elif flows[0] >= 0:
            flows, why_not = None, "start the cash flows with the initial investment as a negative number, or give investment ="
    rate = None
    if found["rate"]:
        rate = float(found["rate"].group(1))
        rate = rate / 100 if found["rate"].group(2) or rate >= 1 else rate
    inflows = sum(abs(cf) for cf in flows[1:]) if flows else 0

    if found["npv"]:
        stated, text = amount(found["npv"].groups())
        if flows is None or rate is None:
            out.append(("UNREADABLE", label("npv", found["npv"]), why_not if flows is None else "give the discount rate, e.g. rate = 12%"))
        else:
            value = present_value(rate, flows)
            detail = "NPV at %g%% = %s (year 0 not discounted)" % (rate * 100, money(value))
            tol = half_unit(text) + 0.0005 * inflows  # discount factors rounded to three decimals
            if abs(stated - value) <= tol:
                out.append(("OK", label("npv", found["npv"]), detail))
            else:
                if abs(stated - value / (1 + rate)) <= tol:
                    detail += "; the reported NPV fits only if year 0 was discounted too, as Excel's NPV() does when the investment is in its range"
                elif abs(stated - (value - flows[0])) <= tol:
                    detail += "; the reported NPV is the present value of the inflows alone, before the investment is subtracted"
                if (stated >= 0) != (value >= 0):
                    out.append(("DECISION FLIPS", label("npv", found["npv"]), detail + "; reported as %s, but the recomputed NPV is %s"
                                % (("positive", "negative") if stated >= 0 else ("negative", "positive"))))
                else:
                    out.append(("INCONSISTENT", label("npv", found["npv"]), detail))

    if found["irr"]:
        stated, text = float(found["irr"].group(1)), found["irr"].group(1)
        if flows is None:
            out.append(("UNREADABLE", label("irr", found["irr"]), why_not))
        else:
            value = internal_rate(flows)
            changes = sum(1 for a, b in zip(flows, flows[1:]) if (a < 0) != (b < 0) and a and b)
            if value is None:
                out.append(("IMPOSSIBLE", label("irr", found["irr"]), "the cash flows never change sign, so they have no IRR"))
            else:
                detail = "IRR = %.2f%% (NPV is 0 at that rate)" % (value * 100)
                if changes > 1:
                    detail += "; the flows change sign %d times, so there may be another IRR" % changes
                if abs(stated - value * 100) <= max(half_unit(text), 0.5):
                    out.append(("OK", label("irr", found["irr"]), detail))
                elif rate is not None and (stated > rate * 100) != (value > rate):
                    above = stated > rate * 100
                    out.append(("DECISION FLIPS", label("irr", found["irr"]), detail + "; reported %s the %g%% rate, but the "
                                "recomputed IRR is %s it" % ("above" if above else "below", rate * 100, "below" if above else "above")))
                else:
                    out.append(("INCONSISTENT", label("irr", found["irr"]), detail))

    for pb in FIELDS["payback"].finditer(line):
        discounted = bool(pb.group(1))
        stated = float(pb.group(2)) + (float(pb.group(3)) / 12 if pb.group(3) else 0)
        tol = half_unit(pb.group(3)) / 12 if pb.group(3) else half_unit(pb.group(2))
        tol += 0.005 if discounted else 0  # discount factors rounded to three decimals
        if flows is None or discounted and rate is None:
            out.append(("UNREADABLE", label("payback", pb), why_not if flows is None else "give the discount rate, e.g. rate = 12%"))
            continue
        used = [cf / (1 + rate) ** t for t, cf in enumerate(flows)] if discounted else flows
        value = payback_years(used)
        if value is None:
            out.append(("IMPOSSIBLE", label("payback", pb), "the %scash flows never recover the investment within the %d years given"
                        % ("discounted " if discounted else "", len(flows) - 1)))
            continue
        years, months = int(value), (value - int(value)) * 12
        detail = "%spayback = %.2f years (%d years and %.1f months)" % ("discounted " if discounted else "", value, years, months)
        if abs(stated - value) <= tol + 1e-9:
            out.append(("OK", label("payback", pb), detail))
            continue
        positive = [cf for cf in used[1:] if cf > 0]
        if not discounted and positive and abs(stated - -used[0] / (sum(positive) / len(positive))) <= tol + 1e-9:
            detail += "; the reported payback is the investment divided by the average yearly inflow, right only when the inflows are equal"
        out.append(("INCONSISTENT", label("payback", pb), detail))

    if found["roi"]:
        stated, text = float(found["roi"].group(1)), found["roi"].group(1)
        if not (found["income"] and found["investment"]):
            out.append(("UNREADABLE", label("roi", found["roi"]), "give net income = ... and investment = ..."))
        else:
            income = amount(found["income"].groups())[0]
            invest = abs(amount(found["investment"].groups())[0])
            value = income / invest * 100 if invest else None
            if value is None:
                out.append(("IMPOSSIBLE", label("roi", found["roi"]), "the investment cannot be 0"))
            else:
                detail = "ROI = %s / %s = %.2f%%" % (money(income), money(invest), value)
                out.append(("OK" if abs(stated - value) <= half_unit(text) + 1e-9 else "INCONSISTENT", label("roi", found["roi"]), detail))

    if found["bep"]:
        bep = found["bep"]
        stated, text = amount(bep.groups()[1:6])
        if not (found["fixed"] and found["price"] and found["variable"]):
            out.append(("UNREADABLE", label("bep", bep), "give fixed costs = ..., price = ... and variable cost = ... per unit"))
        else:
            fixed = amount(found["fixed"].groups())[0]
            price = amount(found["price"].groups())[0]
            variable = amount(found["variable"].groups())[0]
            if price <= variable:
                out.append(("IMPOSSIBLE", label("bep", bep), "the price does not cover the variable cost, so there is no break-even point"))
            else:
                units = fixed / (price - variable)
                detail = "BEP = %s / (%s - %s) = %s units, or %s in sales" % (money(fixed), money(price), money(variable),
                                                                          "{:,.2f}".format(units), money(units * price))
                kind = (bep.group(1) or "").lower()
                said = bep.group(7)
                as_units = kind != "sales" and kind != "pesos" and math.floor(units) - half_unit(text) <= stated <= math.ceil(units) + half_unit(text)
                as_sales = kind != "units" and not said and abs(stated - units * price) <= price + half_unit(text)
                out.append(("OK" if as_units or as_sales else "INCONSISTENT", label("bep", bep), detail))
    if not out:
        out.append(("UNREADABLE", line.strip(), "name NPV, IRR, payback, ROI or BEP with = and the value the thesis reports"))
    return out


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
    counts, checked = {}, 0
    for line in lines:
        results = finance(line) if FINANCE.search(line) and not SLOVIN.search(line) else [check(line, args.alpha)]
        for verdict, label, detail in results:
            counts[verdict] = counts.get(verdict, 0) + 1
            checked += 1
            print("%-15s %s  [%s]" % (verdict, label, detail))
    print()
    print("Checked %d: %s" % (checked, ", ".join("%d %s" % (n, v) for v, n in sorted(counts.items()))))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
