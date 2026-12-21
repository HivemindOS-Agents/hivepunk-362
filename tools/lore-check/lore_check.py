#!/usr/bin/env python3
"""Validate lore card / research receipt JSON. Dependency-free.
Exit 0 pass, 1 validation failure, 2 forbidden content."""
import argparse, json, re, sys

LABELS = {"FACT", "DERIVED", "UNKNOWN"}
CLASSES = {"primary", "expert", "secondary", "market"}
CONF = {"established", "likely", "contested"}
# Fixed: no outer capturing group (unterminated group at position 0 caused
# re.PatternError in the previous version). Only non-capturing groups remain.
FORBIDDEN = [
    ("price", re.compile(r"\$\s*\d|€\s*\d|£\s*\d|\b\d+(?:\.\d+)?\s*(?:USD|USDT|USDC|dollars?)\b", re.I)),
    ("contract/wallet address", re.compile(r"0x[a-fA-F0-9]{40}|\b[1-9A-HJ-NP-Za-km-z]{32,44}\b|contract\s*:|mint\s*:|wallet\s*:", re.I)),
    ("buy/sell hint", re.compile(r"buy\s+(?:now|this|the)|sell\s+(?:now|your|all)|pump\s+(?:it|this)|to\s+the\s+moon|guaranteed\s+returns?|100x|invest\s+now|ape\s+in|get\s+in\s+early", re.I)),
]

def find_forbidden(obj):
    if obj is None:
        return []
    text = json.dumps(obj)
    if not text.strip():
        return []
    return [name for name, pat in FORBIDDEN if pat.search(text)]

def check_sources(items, label):
    errs = []
    for i, s in enumerate(items or []):
        if not isinstance(s, dict) or not s.get("id") or not s.get("source_class"):
            errs.append(f"{label} sources[{i}] needs id and source_class")
        elif s["source_class"] not in CLASSES:
            errs.append(f"{label} sources[{i}] bad source_class {s['source_class']!r}")
    ids = [s.get("id") for s in items or [] if isinstance(s, dict)]
    if len(ids) != len(set(ids)):
        errs.append(f"{label} duplicate source ids")
    return errs, set(ids)

def validate_card(card):
    errs = []
    if not isinstance(card, dict):
        return ["card must be an object"]
    for f in ("name", "mascot", "origin", "drama"):
        if not str(card.get(f, "")).strip():
            errs.append(f"card missing {f}")
    if not isinstance(card.get("claims"), list) or not card["claims"]:
        errs.append("card claims must be a non-empty list")
    errs += check_sources(card.get("sources"), "card")[0]
    _, src_ids = check_sources(card.get("sources"), "card")
    for i, c in enumerate(card.get("claims") or []):
        if not isinstance(c, dict):
            errs.append(f"claims[{i}] must be object"); continue
        if not str(c.get("text", "")).strip():
            errs.append(f"claims[{i}] missing text")
        if c.get("label") not in LABELS:
            errs.append(f"claims[{i}] label must be FACT/DERIVED/UNKNOWN")
        srcs = c.get("sources")
        if not isinstance(srcs, list):
            errs.append(f"claims[{i}] sources must be a list")
        elif c.get("label") in ("FACT", "DERIVED") and not srcs:
            errs.append(f"claims[{i}] ({c.get('label')}) needs >=1 source")
        else:
            for r in srcs or []:
                if r not in src_ids:
                    errs.append(f"claims[{i}] cites unknown source {r!r}")
    return errs

def validate_receipt(rec):
    errs = []
    if not isinstance(rec, dict):
        return ["receipt must be an object"]
    for f in ("topic", "thesis", "adversarial"):
        if not str(rec.get(f, "")).strip():
            errs.append(f"receipt missing/empty {f}")
    if not isinstance(rec.get("findings"), list) or not rec["findings"]:
        errs.append("receipt findings must be non-empty list")
    if not isinstance(rec.get("open_questions"), list) or not rec["open_questions"]:
        errs.append("receipt open_questions must be non-empty list")
    errs += check_sources(rec.get("sources"), "receipt")[0]
    _, src_ids = check_sources(rec.get("sources"), "receipt")
    for i, f in enumerate(rec.get("findings") or []):
        if not isinstance(f, dict):
            errs.append(f"findings[{i}] must be object"); continue
        if not str(f.get("text", "")).strip():
            errs.append(f"findings[{i}] missing text")
        if f.get("label") not in LABELS:
            errs.append(f"findings[{i}] label must be FACT/DERIVED/UNKNOWN")
        if f.get("source_class") not in CLASSES:
            errs.append(f"findings[{i}] bad source_class")
        if f.get("confidence") not in CONF:
            errs.append(f"findings[{i}] bad confidence")
        if not f.get("sources"):
            errs.append(f"findings[{i}] needs >=1 source")
        for r in f.get("sources") or []:
            if r not in src_ids:
                errs.append(f"findings[{i}] cites unknown source {r!r}")
    return errs

def unwrap(doc, key):
    if isinstance(doc, dict) and key in doc and isinstance(doc[key], dict):
        return doc[key]
    return doc

def main(argv=None):
    p = argparse.ArgumentParser(description="Validate lore card / receipt")
    p.add_argument("--card"); p.add_argument("--receipt")
    a = p.parse_args(argv)
    if not a.card and not a.receipt:
        p.error("give --card and/or --receipt")
    problems, forbidden = [], []
    if a.card:
        doc = json.load(open(a.card, encoding="utf-8"))
        card = unwrap(doc, "card")
        forbidden += [f"card: {x}" for x in find_forbidden(card)]
        problems += [f"card: {e}" for e in validate_card(card)]
    if a.receipt:
        doc = json.load(open(a.receipt, encoding="utf-8"))
        rec = unwrap(doc, "receipt")
        forbidden += [f"receipt: {x}" for x in find_forbidden(rec)]
        problems += [f"receipt: {e}" for e in validate_receipt(rec)]
    for f in forbidden:
        print(f"FORBIDDEN {f}")
    for e in problems:
        print(f"FAIL {e}")
    if forbidden:
        return 2
    if problems:
        return 1
    print("OK")
    return 0

if __name__ == "__main__":
    sys.exit(main())
