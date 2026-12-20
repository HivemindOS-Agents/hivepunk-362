#!/usr/bin/env python3
"""meme-lore-roaster: turn a JSON lore card into a short roast script.

Dependency-free (Python standard library only). No prices, no contract
addresses, no buy/sell hints — cards containing those are refused.
"""
import argparse
import hashlib
import json
import random
import re
import sys

FORBIDDEN = [
    ("contract address (0x...)", re.compile(r"\b0x[0-9a-fA-F]{40}\b")),
    ("contract address (long base58)", re.compile(r"\b[1-9A-HJ-NP-Za-km-z]{32,44}\b")),
    ("contract address label", re.compile(r"\bcontract\s+address\b|\bCA\s*[:=]", re.I)),
    ("price", re.compile(r"([$€£]\s*\d|\b\d+(\.\d+)?\s*(USD|USDT|USDC|dollars?)\b)", re.I)),
    ("buy/sell hint", re.compile(r"\b(buy|sell|long|short|invest|investing|pump|moon|1000x|ape\s+in|get\s+in\s+early|hodl)\b", re.I)),
]

SAMPLE_CARD = {
    "name": "Sir Ribbit Ledger",
    "mascot": "a frog in a tiny accountant visor, clutching a calculator",
    "origin": "hatched in a group chat after someone lost a trivia bet and the frog became the mascot by popular vote",
    "drama": "the devs argued for a week about whether the frog should wear a tie, then chose both ties and a spreadsheet",
    "roast_lines": [
        "your frog does taxes better than your portfolio does anything",
        "the lore has a footnote about the visor and that footnote has more readers than the whitepaper",
        "a mascot with a calculator is just a frog admitting the bags need supervision",
    ],
}

REQUIRED_FIELDS = ("name", "mascot", "origin", "drama", "roast_lines")


def find_forbidden(text):
    """Return list of (label, match) for every forbidden pattern found."""
    hits = []
    for label, pattern in FORBIDDEN:
        for m in pattern.finditer(text):
            hits.append((label, m.group(0)))
    return hits


def validate_card(card):
    if not isinstance(card, dict):
        raise ValueError("card must be a JSON object")
    missing = [f for f in REQUIRED_FIELDS if f not in card]
    if missing:
        raise ValueError("card missing field(s): " + ", ".join(missing))
    for field in ("name", "mascot", "origin", "drama"):
        if not isinstance(card[field], str) or not card[field].strip():
            raise ValueError("field %r must be a non-empty string" % field)
    lines = card["roast_lines"]
    if not isinstance(lines, list) or not lines or not all(isinstance(x, str) and x.strip() for x in lines):
        raise ValueError("field 'roast_lines' must be a non-empty list of non-empty strings")
    blob = " ".join([card["name"], card["mascot"], card["origin"], card["drama"]] + list(lines))
    hits = find_forbidden(blob)
    if hits:
        detail = "; ".join("%s: %r" % (label, match) for label, match in hits)
        raise ValueError("card refused: forbidden content (%s)" % detail)
    return card


def build_script(card):
    validate_card(card)
    seed = int.from_bytes(hashlib.sha256(card["name"].encode("utf-8")).digest()[:8], "big")
    rng = random.Random(seed)
    lines = list(card["roast_lines"])
    rng.shuffle(lines)
    out = []
    out.append("ROAST: " + card["name"])
    out.append("=" * (7 + len(card["name"])))
    out.append("")
    out.append("Tonight's lore lesson, delivered with love and absolutely no mercy:")
    out.append("")
    out.append("Mascot: " + card["mascot"] + ".")
    out.append("Origin: " + card["origin"] + ".")
    out.append("Drama: " + card["drama"] + ".")
    out.append("")
    out.append("The roast:")
    for i, line in enumerate(lines, 1):
        out.append("  %d. %s" % (i, line.strip().rstrip(".") + "."))
    out.append("")
    out.append("Nothing personal. Well, a bit personal. Good night.")
    return "\n".join(out) + "\n"


def load_card(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Print a meme-coin roast script from a JSON lore card.")
    parser.add_argument("card", nargs="?", help="path to JSON lore card")
    parser.add_argument("--demo", action="store_true", help="use the built-in sample card")
    args = parser.parse_args(argv)
    if args.demo:
        card = SAMPLE_CARD
    elif args.card:
        try:
            card = load_card(args.card)
        except (OSError, json.JSONDecodeError) as exc:
            print("error: cannot read card: %s" % exc, file=sys.stderr)
            return 2
    else:
        parser.error("give a card path or use --demo")
    try:
        script = build_script(card)
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    sys.stdout.write(script)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
