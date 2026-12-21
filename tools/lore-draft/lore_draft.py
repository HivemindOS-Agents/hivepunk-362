"""lore_draft.py - dependency-free first-draft lore writer with a safety guard."""
import json
import re
import sys
from pathlib import Path

FORBIDDEN_KEYS = {
    "price", "contract", "contract_address", "address", "wallet", "wallet_address",
    "buy", "sell", "buy_hint", "sell_hint", "token_address", "mint", "mint_address",
}
FORBIDDEN_PATTERNS = [
    re.compile(r"\b0x[0-9a-fA-F]{40}\b"),
    re.compile(r"\b[1-9A-HJ-NP-Za-km-z]{32,44}\b"),
    re.compile(r"\$\s?\d"),
    re.compile(r"\b\d+(\.\d+)?\s*(usd|dollars)\b", re.I),
    re.compile(r"\b(price|priced at|worth|market cap|mcap)\b", re.I),
    re.compile(r"\b(buy|sell|buy now|sell now|moon|100x|1000x|guaranteed|pump|ape in|get in early)\b", re.I),
    re.compile(r"\b(contract address|token address|wallet address|mint address)\b", re.I),
]
REQUIRED = ("name", "mascot", "origin", "drama")


def _iter_strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for key, value in node.items():
            if str(key).lower() in FORBIDDEN_KEYS:
                raise ValueError("forbidden field: " + str(key))
            yield from _iter_strings(value)
    elif isinstance(node, list):
        for item in node:
            yield from _iter_strings(item)


def check_forbidden(card):
    for text in _iter_strings(card):
        for pattern in FORBIDDEN_PATTERNS:
            if pattern.search(text):
                raise ValueError("forbidden content detected; refusing to draft")


def validate(card):
    if not isinstance(card, dict):
        raise ValueError("card must be a JSON object")
    for field in REQUIRED:
        value = card.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError("missing or empty field: " + field)
    traits = card.get("traits", [])
    if not isinstance(traits, list) or not all(isinstance(t, str) for t in traits):
        raise ValueError("traits must be a list of strings")
    check_forbidden(card)
    return card


def render(card):
    card = validate(card)
    name, mascot, origin, drama = (card[f].strip() for f in REQUIRED)
    traits = [t.strip() for t in card.get("traits", []) if t.strip()]
    lines = [
        name + " - first draft lore",
        "Mascot: " + mascot,
        "Origin: " + origin,
        "Drama: " + drama,
    ]
    if traits:
        lines.append("Known traits: " + ", ".join(traits))
    lines += [
        "Roast lines:",
        "- " + mascot + " carries this coin's whole personality, and it is doing cardio.",
        "- Born from " + origin + ", raised by the drama: " + drama + ".",
        "- If the lore were a balance sheet, the drama would be the only line item.",
    ]
    return "\n".join(lines) + "\n"


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1:
        print("usage: python3 lore_draft.py <card.json>", file=sys.stderr)
        return 2
    try:
        card = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
        sys.stdout.write(render(card))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print("refused: " + str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
