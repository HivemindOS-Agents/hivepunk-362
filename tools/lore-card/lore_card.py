#!/usr/bin/env python3
"""Convert a labeled research receipt JSON into a lore card JSON.

FACT/DERIVED claims fill card fields (with provenance); UNKNOWN
claims go only to `unknowns`. Prices, contract/wallet addresses
and buy/sell hints are refused (exit 2). Dependency-free.
"""
import argparse
import json
import re
import sys

LABELS = {"FACT", "DERIVED", "UNKNOWN"}
FIELDS = {"mascot", "origin", "drama", "roast_line"}
CORE_FIELDS = ("mascot", "origin", "drama")

FORBIDDEN = [
    re.compile(r"0x[0-9a-fA-F]{40}"),
    re.compile(r"\b[A-Za-z0-9]{32,44}\b.*\b(?:contract|wallet|address)\b", re.I),
    re.compile(r"\b(?:contract|wallet)\s+address\b", re.I),
    re.compile(r"\$\s*\d"),
    re.compile(r"\b\d+(?:\.\d+)?\s*(?:usd|dollars)\b", re.I),
    re.compile(r"\bprice\b", re.I),
    re.compile(r"\b(?:buy|sell|pump|moon|ape\s+in|100x|guaranteed\s+returns?)\b", re.I),
]


def find_forbidden(text):
    if not text:
        return []
    hits = []
    for pat in FORBIDDEN:
        m = pat.search(text)
        if m:
            hits.append(m.group(0))
    return hits


class ReceiptError(Exception):
    pass


class ForbiddenError(Exception):
    def __init__(self, hits):
        super().__init__("forbidden content: " + ", ".join(hits))
        self.hits = hits


def receipt_to_card(receipt):
    if not isinstance(receipt, dict):
        raise ReceiptError("receipt must be a JSON object")
    raw = json.dumps(receipt, ensure_ascii=False)
    hits = find_forbidden(raw)
    if hits:
        raise ForbiddenError(hits)
    name = receipt.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ReceiptError("receipt needs a non-empty 'name'")
    claims = receipt.get("claims")
    if not isinstance(claims, list) or not claims:
        raise ReceiptError("receipt needs a non-empty 'claims' list")
    card = {"name": name.strip(), "roast_lines": []}
    provenance = {}
    unknowns = []
    for i, claim in enumerate(claims):
        if not isinstance(claim, dict):
            raise ReceiptError(f"claim {i} must be an object")
        field = claim.get("field")
        text = claim.get("text")
        label = claim.get("label")
        source = claim.get("source", "")
        if field not in FIELDS:
            raise ReceiptError(f"claim {i}: field must be one of {sorted(FIELDS)}")
        if not isinstance(text, str) or not text.strip():
            raise ReceiptError(f"claim {i}: text must be non-empty")
        if label not in LABELS:
            raise ReceiptError(f"claim {i}: label must be FACT, DERIVED or UNKNOWN")
        if label in ("FACT", "DERIVED") and (not isinstance(source, str) or not source.strip()):
            raise ReceiptError(f"claim {i}: {label} claims need a source")
        text = text.strip()
        if label == "UNKNOWN":
            unknowns.append({"field": field, "text": text, "source": source if isinstance(source, str) else ""})
            continue
        entry = {"label": label, "source": source.strip()}
        if field == "roast_line":
            card["roast_lines"].append(text)
            provenance.setdefault("roast_lines", []).append(entry)
        else:
            if field in card:
                raise ReceiptError(f"duplicate {field} claim")
            card[field] = text
            provenance[field] = entry
    for f in CORE_FIELDS:
        if f not in card:
            raise ReceiptError(f"missing FACT/DERIVED claim for {f}")
    if not card["roast_lines"]:
        raise ReceiptError("missing FACT/DERIVED roast_line claim")
    card["provenance"] = provenance
    card["unknowns"] = unknowns
    ordered = {"name": card["name"], "mascot": card["mascot"],
               "origin": card["origin"], "drama": card["drama"],
               "roast_lines": card["roast_lines"],
               "provenance": provenance, "unknowns": unknowns}
    return ordered


def main(argv=None):
    ap = argparse.ArgumentParser(description="Receipt JSON -> lore card JSON")
    ap.add_argument("receipt")
    ap.add_argument("-o", "--output")
    args = ap.parse_args(argv)
    try:
        with open(args.receipt, encoding="utf-8") as fh:
            receipt = json.load(fh)
    except (OSError, json.JSONDecodeError) as e:
        print(f"error: cannot read receipt: {e}", file=sys.stderr)
        return 1
    try:
        card = receipt_to_card(receipt)
    except ForbiddenError as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    except ReceiptError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    out = json.dumps(card, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(out)
    else:
        sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
