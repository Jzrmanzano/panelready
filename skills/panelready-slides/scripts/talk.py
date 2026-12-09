#!/usr/bin/env python3
"""How long a defense talk runs, slide by slide.

Usage: python3 talk.py talk.md [--limit 15] [--wpm 130 | --took 17:30]   (Windows: py -3 talk.py ...)

The talk is a script, the speaker notes of a deck converted with extract.py, or a transcript of
a rehearsal (.md, .txt, or a meeting app's .vtt or .srt file). Convert .docx and .pptx files with
extract.py first.

- Slides are found by their markers: a line that starts with "Slide 3", "[Slide 3]" or
  "## Slide 3: Results" (as extract.py writes a deck), or a cue such as "[next]" or "next slide,
  please" in a transcript.
- From a deck converted with extract.py, only the speaker notes ("Notes:" lines) count: the
  text on the slides is not spoken.
- Timestamps in a transcript (00:01:23, [1:23], or the cues of a .vtt or .srt file) give the real
  time of each slide. Without them, time is estimated from the words, at 130 words a minute unless
  --wpm says otherwise, or --took gives how long a read-through of this text took.

--limit is the time allowed for the talk, in minutes (15) or minutes and seconds (12:30).
Standard library only.
"""
import argparse
import bisect
import os
import re
import sys
from collections import OrderedDict

DEFAULT_WPM = 130  # a common pace for a presentation; reading a script aloud is often faster
FAST_WPM, FAST_OVERALL_WPM = 170, 160
TS = r"(?:(\d{1,2}):)?(\d{1,2}):(\d{2})(?:[.,]\d{1,3})?"
CUE = re.compile(r"^\s*" + TS + r"\s*-->\s*" + TS)  # .vtt and .srt
LEAD_TS = re.compile(r"^\s*[\[(]?" + TS + r"[\])]?(?=\s|$)\s*")  # "00:01:23 Speaker 1", "[01:23] Good morning"
TRAIL_TS = re.compile(r"^(?P<label>[A-Z][^.!?]{0,40}?)(?:\s{2,}|\t)" + TS + r"\s*$")  # "Speaker 1  0:03", as some apps write it
MARKER = re.compile(r"^\s*(?P<heading>#{1,6}\s*)?[\[(]?\s*slide\s+(?P<n>\d{1,3})\b\s*[\])]?\s*(?P<sep>[:.\-–—]?)\s*(?P<rest>.*)$",
                    re.I)
DECK_SLIDE = re.compile(r"^## Slide (\d+)\b")
NEXT = re.compile(r"[\[(]\s*next(?:\s+slide)?(?:,?\s*please)?\s*[\])]|\bnext slide\b(?:,?\s*please)?[.!]?", re.I)
NOT_A_CUE = {"the", "a", "my", "our", "this", "that", "on", "in", "your", "each", "every"}
WORD = re.compile(r"[^\W_]+(?:['’.-][^\W_]+)*")
SPEAKER = re.compile(r"^[A-Z][\w.'’-]*(?:\s+[A-Z0-9][\w.'’-]*){0,3}:\s+")
TAG = re.compile(r"</?[a-z][^>]*>", re.I)


def seconds(match_groups):
    h, m, s = match_groups[:3]
    return int(h or 0) * 3600 + int(m) * 60 + int(s)


def clock(total):
    total = int(round(total))
    h, rest = divmod(total, 3600)
    m, s = divmod(rest, 60)
    return "%d:%02d:%02d" % (h, m, s) if h else "%d:%02d" % (m, s)


def minutes_arg(text):
    """15, 15.5, 15:00 or 12:30 -> seconds."""
    text = text.strip()
    m = re.fullmatch(r"(\d+):(\d{2})", text)
    try:
        value = int(m.group(1)) * 60 + int(m.group(2)) if m else float(text) * 60
    except ValueError:
        raise argparse.ArgumentTypeError("give minutes, e.g. 15, or minutes and seconds, e.g. 12:30")
    if value <= 0:
        raise argparse.ArgumentTypeError("must be more than zero")
    return value


def is_title(marker):
    """'## Slide 3: Results' or 'Slide 3: Background' names the slide; 'Slide 3 shows...' is spoken."""
    rest = marker.group("rest").strip()
    if marker.group("heading"):
        return True
    return bool(marker.group("sep")) and len(rest.split()) <= 8 and not re.search(r"[.!?]$", rest)


def speaker_line(line):
    """'Speaker 1  0:03': a speaker's name and the time, on a line of its own."""
    m = TRAIL_TS.match(line)
    return m if m and len(m.group("label").split()) <= 4 else None


def words(text):
    return len(WORD.findall(TAG.sub(" ", text)))


class Talk:
    def __init__(self):
        self.slides = OrderedDict()  # slide label -> words
        self.current = None
        self.total = 0
        self.points = []  # (words spoken so far, seconds): where the timestamps fall in the text
        self.starts = []  # (slide label, words spoken before it starts)
        self.marked = False  # whether the text marks where slides start

    def go_to(self, label):
        if label != self.current:
            self.current = label
            self.slides.setdefault(label, 0)
            self.starts.append((label, self.total))

    def say(self, text):
        n = words(text)
        if n:
            if self.current is None:
                self.go_to("start")
            self.slides[self.current] += n
            self.total += n

    def at(self, t):
        self.points.append((self.total, t))

    def next_slide(self):
        self.marked = True
        self.go_to(self.current + 1 if isinstance(self.current, int) else 1)


def read_talk(text):
    """Return (talk, mode). mode: 'deck' (speaker notes only), 'transcript' (timestamps) or 'script'."""
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    talk = Talk()
    if any(DECK_SLIDE.match(l) for l in lines) and any(l.startswith("Notes:") for l in lines):
        for line in lines:
            m = DECK_SLIDE.match(line)
            if m:
                talk.marked = True
                talk.go_to(int(m.group(1)))
            elif line.startswith("Notes:") and talk.current is not None:
                talk.say(line[len("Notes:"):])
        return talk, "deck"

    timed = sum(1 for l in lines if CUE.match(l) or LEAD_TS.match(l) or speaker_line(l.strip())) >= 2
    explicit = any(MARKER.match(l) for l in lines)
    if not explicit:
        talk.go_to(1)  # with no "Slide N" markers, the talk starts on slide 1 and "next slide" cues move on
    end = None  # the end of the current .vtt or .srt cue
    for raw in lines:
        line = raw.strip()
        if timed:
            cue = CUE.match(line)
            if cue:
                if end is not None:
                    talk.at(end)
                talk.at(seconds(cue.groups()[:3]))
                end = seconds(cue.groups()[3:6])
                continue
            if not line or line.isdigit() or re.match(r"^(WEBVTT|NOTE\b|Kind:|Language:)", line):
                continue
            lead = LEAD_TS.match(line)
            if lead:
                talk.at(seconds(lead.groups()))
                line = line[lead.end():]
            else:
                trail = speaker_line(line)
                if trail:
                    talk.at(seconds(trail.groups()[1:4]))
                    continue
            line = SPEAKER.sub("", TAG.sub("", line).strip())
        marker = MARKER.match(line)
        if marker:
            talk.marked = True
            talk.go_to(int(marker.group("n")))
            line = "" if is_title(marker) else marker.group("rest")
        elif line.startswith("#"):
            continue  # a heading in a script is not spoken
        pos = 0
        for cue in NEXT.finditer(line):
            before = line[:cue.start()].split()
            bracketed = cue.group(0).lstrip()[:1] in "[("
            if not bracketed and before and before[-1].lower().strip(",.") in NOT_A_CUE and not (
                    before[-1].lower() == "the" and len(before) > 1 and before[-2].lower() == "to"):
                continue  # "on the next slide, you will see..." is not a cue; "go to the next slide" is
            talk.say(line[pos:cue.start()])
            talk.next_slide()
            pos = cue.end()
        talk.say(line[pos:])
    if timed and end is not None:
        talk.at(end)
    return talk, "transcript" if timed and len(talk.points) >= 2 else "script"


def timeline(talk):
    """seconds(words) from the timestamps: linear between them, and at the measured pace beyond them."""
    points = sorted(set(talk.points))
    ws = [w for w, _ in points]
    span_w, span_t = points[-1][0] - points[0][0], points[-1][1] - points[0][1]
    rate = span_w / span_t if span_t > 0 and span_w > 0 else DEFAULT_WPM / 60.0

    def t(w):
        if w <= ws[0]:
            return max(0.0, points[0][1] - (ws[0] - w) / rate)
        if w >= ws[-1]:
            return points[-1][1] + (w - ws[-1]) / rate
        j = bisect.bisect_left(ws, w)
        (w0, t0), (w1, t1) = points[j - 1], points[j]
        return t1 if w1 == w else t0 + (t1 - t0) * (w - w0) / (w1 - w0)
    return t, rate * 60


def report(talk, mode, limit=None, wpm=None, took=None):
    out = []
    if talk.total == 0:
        return "No spoken words found. Give the script, the speaker notes, or a transcript of the talk.", 1
    labels = list(talk.slides)
    bounds = [w for _, w in talk.starts] + [talk.total]
    if mode == "transcript":
        at, rate = timeline(talk)
        times = OrderedDict((label, 0.0) for label in labels)
        for i, (label, _) in enumerate(talk.starts):  # a slide shown twice adds up
            times[label] += at(bounds[i + 1]) - at(bounds[i])
        total = at(talk.total) - at(0)
        how = "Time from the transcript's timestamps: %s words a minute overall." % round(rate)
        if wpm or took:
            how += " (--wpm and --took are not used: the timestamps give the real time.)"
    else:
        if took:
            rate = talk.total / (took / 60.0)
            how = "Time estimated from the words at your read-through's pace: %s words in %s is %s words a minute." % (
                format(talk.total, ","), clock(took), round(rate))
        else:
            rate = wpm or DEFAULT_WPM
            how = "Time estimated from the words at %s words a minute." % (round(rate) if rate == int(rate) else rate)
        times = OrderedDict((label, talk.slides[label] * 60.0 / rate) for label in labels)
        total = talk.total * 60.0 / rate
    if mode == "deck":
        how += " Only the speaker notes are counted, not the text on the slides."

    numbered = [l for l in labels if isinstance(l, int)]
    out.append("Talk: %s words, %s. %s" % (format(talk.total, ","), clock(total), how))
    flags = []
    if limit:
        diff = total - limit
        if diff > 0:
            out.append("Limit: %s, so %s over (%d%%)." % (clock(limit), clock(diff), round(100 * diff / limit)))
            flags.append(("OVER LIMIT", "%s over the %s limit: cut about %s words, or move them to the Q&A"
                          % (clock(diff), clock(limit), format(int(round(diff * rate / 60.0, -1)) or 10, ","))))
        else:
            out.append("Limit: %s, so %s to spare." % (clock(limit), clock(-diff)))
            if total > 0.9 * limit:
                flags.append(("NEAR LIMIT", "%s of the %s limit: a live talk runs longer than a reading, with pauses, "
                              "slide changes and the unexpected" % (clock(total), clock(limit))))
            elif total < 0.5 * limit:
                flags.append(("SHORT", "%s uses under half of the %s limit" % (clock(total), clock(limit))))
    else:
        out.append("No time limit given: add --limit <minutes> to check the talk against it.")

    if not talk.marked:
        out.append("")
        out.append("No slide markers found, so only the total is shown. Mark where each slide starts with a line "
                   "such as [Slide 3] to see the time per slide.")
    else:
        out.append("")
        out.append("%-7s%7s%8s%7s%s" % ("Slide", "Words", "Time", "Share", "  Pace" if mode == "transcript" else ""))
        for label in labels:
            share = 100.0 * times[label] / total if total else 0
            pace = ""
            if mode == "transcript":
                n = talk.slides[label]
                pace = "  %d wpm" % round(n * 60.0 / times[label]) if n and times[label] > 0 else "  -"
            out.append("%-7s%7d%8s%6d%%%s" % (label, talk.slides[label], clock(times[label]), round(share), pace))
        missing = [n for n in range(1, max(numbered, default=0) + 1) if not talk.slides.get(n)]
        spoken = [l for l in labels if talk.slides[l]]
        average = total / len(spoken) if spoken else 0
        for label in labels:
            if len(spoken) >= 3 and times[label] >= 60 and times[label] > 2 * average:
                flags.append(("LONG SLIDE", "slide %s takes %s, %d%% of the talk (more than twice the average slide)"
                              % (label, clock(times[label]), round(100 * times[label] / total))))
        if missing:
            flags.append(("NO WORDS", "slide%s %s (fine for a title or closing slide)" % (
                "s" if len(missing) > 1 else "", ", ".join(map(str, missing)))))
        if mode == "transcript":
            for label in labels:
                n = talk.slides[label]
                if n >= 40 and times[label] > 0 and n * 60.0 / times[label] > FAST_WPM:
                    flags.append(("FAST", "slide %s at %d words a minute" % (label, round(n * 60.0 / times[label]))))
    if mode == "transcript" and rate > FAST_OVERALL_WPM:
        flags.append(("FAST", "%d words a minute overall: the panel may not follow" % round(rate)))
    if flags:
        out.append("")
        out.append("Flags:")
        width = max(len(k) for k, _ in flags) + 2
        for kind, text in flags:
            out.append("  %-*s%s" % (width, kind, text))
    return "\n".join(out), 0


def main(argv):
    ap = argparse.ArgumentParser(prog="talk.py", description="How long a defense talk runs, slide by slide.")
    ap.add_argument("talk", help="the script, speaker notes or transcript (.md, .txt, .vtt or .srt)")
    ap.add_argument("--limit", type=minutes_arg, help="the time allowed, in minutes (15) or minutes:seconds (12:30)")
    pace = ap.add_mutually_exclusive_group()
    pace.add_argument("--wpm", type=float, help="speaking pace for a script, in words a minute (default %d)" % DEFAULT_WPM)
    pace.add_argument("--took", type=minutes_arg, help="how long a read-through of this text took, e.g. 17:30")
    args = ap.parse_args(argv[1:])
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.wpm is not None and args.wpm <= 0:
        sys.exit("--wpm must be more than zero.")
    if not os.path.isfile(args.talk):
        sys.exit("%s: file not found." % args.talk)
    if os.path.splitext(args.talk)[1].lower() in (".docx", ".pptx", ".pdf"):
        sys.exit("%s: convert it first with extract.py (python3 extract.py %s -o talk.md), then run this on talk.md."
                 % (args.talk, os.path.basename(args.talk)))
    with open(args.talk, encoding="utf-8-sig", errors="replace") as f:
        talk, mode = read_talk(f.read())
    text, code = report(talk, mode, args.limit, args.wpm, args.took)
    print(text)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
