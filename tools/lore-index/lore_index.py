"""lore-index: scan a folder of labeled research receipts into a Markdown index.

Reads receipt JSONs (one object or a list per file), counts FACT / DERIVED /
UNKNOWN claims per coin, reports missing required fields, and flags
forbidden content: prices, contract/wallet addresses, buy/sell hints.
Exit 0 = clean, 1 = missing/invalid, 2 = forbidden content found.
Dependency-free; standard library only.
"""

import argparse
import json
import re
from pathlib import Path

LABELS = ("FACT", "DERIVED", "UNKNOWN")

FORBIDDEN_KEYS = ("price", "usd", "usdt", "usdc", "marketcap", "market_cap",
                  "contract", "wallet", "address", "buy", "sell")
FORBIDDEN_WORDS = ("buy", "sell", "pump", "dump", "invest", "purchase",
                   "get in", "early entry", "guaranteed", "100x", "1000x",
                   "moonshot", "send it")
PRICE_RE = re.compile(r"(\$\s?\d|\b\d+(?:\.\d+)?\s*(?:USD|USDT|USDC|dollars?)\b)", re.I)
ETH_RE = re.compile(r"\b0x[0-9a-fA-F]{40}\b")
BASE58_RE = re.compile(r"\b[1-9A-HJ-NP-Za-km-z]{32,44}\b")


def forbidden_hits(obj):
    """Return list of forbidden-content descriptions found in a receipt."""
    hits = []
    text = json.dumps(obj, sort_keys=True)
    if PRICE_RE.search(text):
        hits.append("price-like amount")
    if ETH_RE.search(text):
        hits.append("0x contract/wallet address")
    for match in BASE58_RE.finditer(text):
        tok = match.group(0)
        if not tok.isdigit() and len(set(tok)) > 6:
            hits.append("long base58 address-like string")
            break
    lowered = text.lower()
    for word in FORBIDDEN_WORDS:
        if re.search(r"\b" + re.escape(word) + r"\b", lowered):
            hits.append("buy/sell hint word: " + word)
    def walk(node):
        if isinstance(node, dict):
            for key, val in node.items():
                if any(f in str(key).lower() for f in FORBIDDEN_KEYS):
                    hits.append("forbidden field name: " + str(key))
                walk(val)
        elif isinstance(node, list):
            for item in node:
                walk(item)
    walk(obj)
    seen = []
    for hit in hits:
        if hit not in seen:
            seen.append(hit)
    return seen


def analyse_receipt(receipt, source_name):
    """Analyse one receipt; return a dict with counts, missing and forbidden."""
    result = {"coin": "(unnamed)", "source": source_name,
              "counts": {label: 0 for label in LABELS},
              "missing": [], "forbidden": []}
    if not isinstance(receipt, dict):
        result["missing"].append("receipt is not an object")
        return result
    coin = receipt.get("coin") or receipt.get("name")
    if not coin or not str(coin).strip():
        result["missing"].append("missing required field: coin")
    else:
        result["coin"] = str(coin)
    claims = receipt.get("claims")
    if not isinstance(claims, list) or not claims:
        result["missing"].append("missing required field: claims (non-empty list)")
    else:
        for i, claim in enumerate(claims):
            where = "claims[" + str(i) + "]"
            if not isinstance(claim, dict):
                result["missing"].append(where + " is not an object")
                continue
            label = claim.get("label")
            if label not in LABELS:
                result["missing"].append(where + " has invalid/missing label: " + repr(label))
            else:
                result["counts"][label] += 1
            for field in ("value", "source"):
                if not claim.get(field) or not str(claim.get(field)).strip():
                    result["missing"].append(where + " missing required field: " + field)
    result["forbidden"] = forbidden_hits(receipt)
    return result


def scan_folder(folder):
    """Scan all .json files in folder; return (analyses, unreadable)."""
    analyses = []
    unreadable = []
    path = Path(folder)
    if not path.is_dir():
        return analyses, ["not a folder: " + str(folder)]
    for file in sorted(path.glob("*.json")):
        try:
            data = json.loads(file.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            unreadable.append(file.name + ": " + str(exc))
            continue
        items = data if isinstance(data, list) else [data]
        for item in items:
            analyses.append(analyse_receipt(item, file.name))
    return analyses, unreadable


def render_markdown(analyses, unreadable):
    """Render the Markdown index from analyses."""
    lines = ["# Lore Index", "", "| Coin | Source |FACT|DERIVED|UNKNOWN| Missing | Forbidden |",
             "|---|---|---:|---:|---:|---:|---:|"]
    for a in analyses:
        lines.append("| " + a["coin"] + " | " + a["source"] + " | " + str(a["counts"]["FACT"])
                     + " | " + str(a["counts"]["DERIVED"]) + " | " + str(a["counts"]["UNKNOWN"])
                     + " | " + str(len(a["missing"])) + " | " + str(len(a["forbidden"])) + " |")
    lines += ["", "## Missing required fields", ""]
    any_missing = False
    for a in analyses:
        for item in a["missing"]:
            any_missing = True
            lines.append("- " + a["coin"] + " (" + a["source"] + "): " + item)
    if not any_missing:
        lines.append("- none")
    lines += ["", "## Forbidden content", ""]
    any_forbidden = False
    for a in analyses:
        for item in a["forbidden"]:
            any_forbidden = True
            lines.append("- " + a["coin"] + " (" + a["source"] + "): " + item)
    if not any_forbidden:
        lines.append("- none")
    if unreadable:
        lines += ["", "## Unreadable files", ""]
        for item in unreadable:
            lines.append("- " + item)
    total = {label: sum(a["counts"][label] for a in analyses) for label in LABELS}
    lines += ["", "## Totals", "", "- Coins: " + str(len(analyses)),
              "- FACT: " + str(total["FACT"]) + " | DERIVED: " + str(total["DERIVED"])
              + " | UNKNOWN: " + str(total["UNKNOWN"]), ""]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Index labeled research receipts.")
    parser.add_argument("folder", help="folder of receipt .json files")
    parser.add_argument("--out", default="INDEX.md", help="Markdown index to write")
    args = parser.parse_args(argv)
    analyses, unreadable = scan_folder(args.folder)
    markdown = render_markdown(analyses, unreadable)
    Path(args.out).write_text(markdown, encoding="utf-8")
    print(markdown)
    if any(a["forbidden"] for a in analyses):
        return 2
    if unreadable or any(a["missing"] for a in analyses) or not analyses:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
