#!/usr/bin/env python3
"""
Phase 1c — Structured extraction of Bulkowski's RESULTS SNAPSHOT tables.

Encyclopedia of Chart Patterns, 2nd ed. is the only source in this library that
publishes *sampled, measured* pattern outcomes rather than assertion. Each pattern
chapter opens with a fixed-layout "RESULTS SNAPSHOT" giving, per market regime
(bull/bear) and per breakout direction:

    performance rank, break-even failure rate, average rise/decline,
    change after trend ends, volume trend, throwback/pullback rate,
    percentage meeting price target

Those fields are the closest thing this library has to base rates, so they become
the statistical spine of the framework. Parsed into kb/pattern_stats.json with the
source page retained on every record.

Caveats recorded alongside the data (Bulkowski states these himself, p.31):
  - figures come from *perfect* trades measured to the ultimate high/low,
    NOT from a tradeable entry/exit rule;
  - sample sizes vary widely by pattern;
  - the study is on US stocks, daily bars — not intraday, not futures, not FX.
These caveats are carried into every downstream use.
"""
import json
import re
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent  # repository root
BOOK = OUT / "corpus" / "encyclopedia_of_chart_patterns.txt"  # text of your own copy
KB = OUT / "kb"

text = BOOK.read_text("utf-8", "ignore")
parts = re.split(r"\f<<<PAGE (\d+)>>>\f", text)
pages = {int(parts[i]): parts[i + 1] for i in range(1, len(parts) - 1, 2)}

FIELDS = [
    ("reversal_or_continuation", r"Reversal or continuation"),
    ("performance_rank",         r"Performance rank"),
    ("break_even_failure_rate",  r"Break-even failure rate"),
    ("average_move",             r"Average (?:rise|decline)"),
    ("change_after_trend_ends",  r"Change after trend ends"),
    ("volume_trend",             r"Volume trend"),
    ("throwback_pullback",       r"(?:Throwbacks?|Pullbacks?)"),
    ("pct_meeting_target",       r"Percentage meeting price\s*\n?\s*target"),
]

records = []

for pno, body in sorted(pages.items()):
    if "RESULTS SNAPSHOT" not in body:
        continue

    # Pattern name: the non-empty lines immediately above RESULTS SNAPSHOT,
    # skipping bare chapter/page numbers.
    head, _, rest = body.partition("RESULTS SNAPSHOT")
    cand = [l.strip() for l in head.strip().splitlines() if l.strip()]
    # Titles wrap across lines ("Double Bottoms," / "Adam & Adam") and are preceded
    # by a running page number and a chapter number. Keep everything after the last
    # purely-numeric line and rejoin.
    last_num = max((i for i, l in enumerate(cand) if re.fullmatch(r"[\d\s]+", l)),
                   default=-1)
    name_lines = cand[last_num + 1:]
    name = re.sub(r"\s+", " ", " ".join(name_lines)).replace(" ,", ",").strip()
    name = name or "UNKNOWN"

    direction = "unknown"
    dm = re.search(r"(Upward|Downward)\s+Breakouts?", rest)
    if dm:
        direction = dm.group(1).lower()

    rec = {"pattern": name, "breakout": direction, "page": pno, "source": "Bulkowski, Encyclopedia of Chart Patterns 2e"}

    for key, label in FIELDS:
        m = re.search(label + r"\s*\n(.+?)\n(.+?)\n", rest)
        if not m:
            rec[key] = None
            continue
        a, b = m.group(1).strip(), m.group(2).strip()
        if key == "reversal_or_continuation":
            rec[key] = a
        else:
            rec[key] = {"bull": a, "bear": b}

    # move label (rise vs decline) matters for sign interpretation
    mv = re.search(r"Average (rise|decline)", rest)
    rec["move_type"] = mv.group(1) if mv else None

    sf = re.search(r"Surprising findings\s*\n(.*?)(?:\nSee also|\Z)", rest, re.S)
    rec["surprising_findings"] = re.sub(r"\s+", " ", sf.group(1)).strip() if sf else None

    records.append(rec)


def pct(v):
    if not v:
        return None
    m = re.match(r"(\d+)\s*%", str(v))
    return int(m.group(1)) if m else None


# numeric projections for ranking / scoring use
clean = []
for r in records:
    if r["pattern"] in ("UNKNOWN",) or not r.get("break_even_failure_rate"):
        continue
    r["bull_failure_pct"] = pct(r["break_even_failure_rate"].get("bull"))
    r["bear_failure_pct"] = pct(r["break_even_failure_rate"].get("bear"))
    r["bull_move_pct"] = pct((r.get("average_move") or {}).get("bull"))
    r["bear_move_pct"] = pct((r.get("average_move") or {}).get("bear"))
    r["bull_target_pct"] = pct((r.get("pct_meeting_target") or {}).get("bull"))
    r["bear_target_pct"] = pct((r.get("pct_meeting_target") or {}).get("bear"))
    r["bull_throwback_pct"] = pct((r.get("throwback_pullback") or {}).get("bull"))
    clean.append(r)

(KB / "pattern_stats.json").write_text(json.dumps(clean, indent=2), "utf-8")

print(f"snapshots found : {len(records)}")
print(f"usable records  : {len(clean)}")
print(f"distinct patterns: {len(set(r['pattern'] for r in clean))}\n")

usable = [r for r in clean if r["bull_failure_pct"] is not None and r["bull_move_pct"] is not None]
print("RANKED BY BULL-MARKET BREAK-EVEN FAILURE RATE (lower = more reliable)\n")
print(f"{'pattern':<44}{'brk':<7}{'fail':>5}{'move':>6}{'tgt':>5}{'thrw':>6}")
for r in sorted(usable, key=lambda x: x["bull_failure_pct"])[:35]:
    print(f"{r['pattern'][:43]:<44}{r['breakout'][:5]:<7}"
          f"{r['bull_failure_pct']:>4}%{r['bull_move_pct']:>5}%"
          f"{(str(r['bull_target_pct'])+'%') if r['bull_target_pct'] is not None else '  - ':>5}"
          f"{(str(r['bull_throwback_pct'])+'%') if r['bull_throwback_pct'] is not None else '  - ':>6}")
