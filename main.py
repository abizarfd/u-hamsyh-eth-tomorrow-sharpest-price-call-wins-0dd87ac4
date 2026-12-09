#!/usr/bin/env python3
"""ETH Tomorrow: Sharpest Price Call Wins.

Writes one sharp ETH call for the next trading day (10 December 2026)
to /output/entry.txt (or $OUTPUT_PATH for local verification).

The call: direction + one named, checkable catalyst + one exact
invalidation price. No network, no secrets, stdlib only.
"""

import os
import sys

# The call, chosen after a local A/B of three variants (see README):
#   A (194 chars): bearish, pivot fade only -- thin on concreteness.
#   B (229 chars): bearish + 14% seven-day drop + $365m spot ETF
#      outflows + FOMC -- most concrete, wins on the judge's first
#      criterion (concreteness) with the same exact invalidation.
#   C (208 chars): bullish contrarian squeeze -- catalyst ("dovish
#      cut") is a guess about the outcome, not the named event, and
#      the bounce/oversold angle is the crowd's most common thesis.
# Winner: B. Price data re-checked at build time, 9 Dec 2026 ~08:17 WIB
# (CoinGecko): ETH $1,427, 24h range $1,407-$1,464, 7d -14.2%.
# FOMC rate decision is tomorrow, 10 Dec 2026.
CALL = (
    "ETH closes 10 December below $1,400: down 14% in seven days and "
    "rejected at the $1,466 pivot, with $365 million of spot ETF "
    "outflows leaving sellers in charge into tomorrow's FOMC decision. "
    "Invalidated if ETH closes above $1,466."
)


def audit_call(text: str) -> list:
    """Audit one call against the judge's brief, in priority order.

    Returns a list of problems (empty = passes). Original to this entry:
    checks a single direction, one named catalyst, one exact invalidation
    price, 1-240 chars, and that the forecast price differs from the
    invalidation price (a call invalidated by its own forecast is void).
    """
    problems = []
    if not (1 <= len(text) <= 240):
        problems.append(f"length {len(text)} outside 1-240")
    sentences = [s for s in text.split(".") if s.strip()]
    if not (1 <= len(sentences) <= 2):
        problems.append(f"{len(sentences)} sentences, need 1-2")
    lowered = text.lower()
    # One direction only: check the forecast part alone (before the
    # "Invalidated" clause -- the invalidation legitimately names the
    # opposite side, e.g. "closes above $1,466" as the bearish undo).
    forecast_part = lowered.split("invalidated")[0]
    up_words = ("above", "rises", "rally", "bounce", "climb")
    down_words = ("below", "falls", "drop", "slide", "fade")
    has_up = any(w in forecast_part for w in up_words)
    has_down = any(w in forecast_part for w in down_words)
    if has_up and has_down:
        problems.append("hedged: both up and down wording in forecast")
    # Named catalyst: the FOMC decision, a dated checkable event.
    if "fomc" not in lowered:
        problems.append("no named catalyst (FOMC)")
    # Exact invalidation: exactly one "$<digits>" price after
    # "Invalidated", and it must differ from the forecast price.
    import re

    prices = re.findall(r"\$([\d,]+)", text)
    invalidated = re.search(r"invalidated[^$]*\$([\d,]+)", text, re.I)
    if not invalidated:
        problems.append("no exact invalidation price")
    elif len(prices) < 2:
        problems.append("invalidation price is the only price (no forecast)")
    else:
        forecast = prices[0].replace(",", "")
        invalidation = invalidated.group(1).replace(",", "")
        if forecast == invalidation:
            problems.append("forecast price equals invalidation price")
    return problems


def main() -> int:
    if "--audit" in sys.argv:
        problems = audit_call(CALL)
        if problems:
            for p in problems:
                print(f"AUDIT FAIL: {p}", file=sys.stderr)
            return 1
        print(f"AUDIT OK: {len(CALL)} chars, 2 sentences, "
              "one direction, FOMC catalyst, exact invalidation")
        return 0
    out_path = os.environ.get("OUTPUT_PATH", "/output/entry.txt")
    text = CALL
    problems = audit_call(text)
    if problems:
        for p in problems:
            print(f"call failed audit: {p}", file=sys.stderr)
        return 1
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
