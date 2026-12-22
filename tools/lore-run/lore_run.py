"""lore-run: lore-card -> lore-draft -> lore-check on one receipt.

Dependency-free. FACT/DERIVED claims fill card fields with
provenance; UNKNOWN claims go only to unknowns. Prices, contract
or wallet addresses and buy/sell hints are refused (exit 2).
"""

import argparse
import json
import re
import sys
from pathlib import Path

LABELS = ("FACT", "DERIVED", "UNKNOWN")
FIELDS = ("name", "mascot", "origin", "drama", "roast_line")
CORE_FIELDS = ("name", "mascot", "origin", "drama")

FORBIDDEN = (
    ("price", re.compile(r"\$\s?\d", re.IGNORECASE)),
    ("price", re.compile(r"\b\d+(?:\.\d+)?\s?(?:USD|USDT|USDC|dollars?)\b", re.IGNORECASE)),
    ("contract_address", re.compile(r"\b0x[0-9a-fA-F]{40}\b")),
    ("contract_address", re.compile(r"\b0x[0-9a-fA-F]{64}\b")),
    ("wallet_address", re.compile(r"\b[1-9A-HJ-NP-Za-km-z]{32,44}\b")),
    ("buy_sell_hint", re.compile(r"\b(?:buy|sell|pump|moon|guaranteed|100x|ape\s+in|degen\s+into)\b", re.IGNORECASE)),
    ("address_hint", re.compile(r"\b(?:contract\s+address|wallet\s+address|private\s+key)\b", re.IGNORECASE)),
)


class ForbiddenError(ValueError):
    pass


def scan_forbidden(text):
    findings = []
    if not text:
        return findings
    for kind, pattern in FORBIDDEN:
        for match in pattern.finditer(text):
            findings.append(kind + ":" + match.group(0))
    return findings


def load_receipt(path):
    text = Path(path).read_text(encoding="utf-8")
    findings = scan_forbidden(text)
    if findings:
        raise ForbiddenError("forbidden content in receipt: " + ", ".join(findings))
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError("receipt is not valid JSON: " + str(exc)) from exc
    if not isinstance(data, dict):
        raise ValueError("receipt must be a JSON object")
    return data


def receipt_to_card(receipt):
    claims = receipt.get("claims")
    if not isinstance(claims, list) or not claims:
        raise ValueError("receipt needs a non-empty claims list")
    card = {"name": "", "mascot": "", "origin": "", "drama": "",
            "roast_lines": [], "provenance": {}, "unknowns": []}
    for claim in claims:
        if not isinstance(claim, dict):
            raise ValueError("each claim must be an object")
        field = claim.get("field")
        label = claim.get("label")
        text = claim.get("text")
        source = claim.get("source")
        if field not in FIELDS:
            raise ValueError("unknown claim field: " + repr(field))
        if label not in LABELS:
            raise ValueError("unknown claim label: " + repr(label))
        if not isinstance(text, str) or not text.strip():
            raise ValueError("claim text must be a non-empty string")
        if not isinstance(source, str) or not source.strip():
            raise ValueError("claim source must be a non-empty string")
        if label == "UNKNOWN":
            card["unknowns"].append({"field": field, "text": text.strip(), "source": source.strip()})
        elif field == "roast_line":
            card["roast_lines"].append(text.strip())
            card["provenance"].setdefault("roast_lines", []).append({"label": label, "source": source.strip()})
        else:
            card[field] = text.strip()
            card["provenance"][field] = {"label": label, "source": source.strip()}
    missing = [f for f in CORE_FIELDS if not card[f]]
    if missing:
        raise ValueError("missing core fields: " + ", ".join(missing))
    if not card["roast_lines"]:
        raise ValueError("missing core fields: roast_lines")
    return card


def card_to_draft(card):
    lines = []
    lines.append(card["name"])
    lines.append("Mascot: " + card["mascot"])
    lines.append("Origin: " + card["origin"])
    lines.append("Drama: " + card["drama"])
    lines.append("")
    lines.append("Roast lines:")
    for roast in card["roast_lines"]:
        lines.append("- " + roast)
    lines.append("")
    lines.append("Provenance:")
    for field in CORE_FIELDS:
        prov = card["provenance"].get(field, {})
        lines.append("- " + field + " [" + prov.get("label", "?") + "] " + prov.get("source", "?"))
    for prov in card["provenance"].get("roast_lines", []):
        lines.append("- roast_lines [" + prov["label"] + "] " + prov["source"])
    lines.append("")
    lines.append("Open questions:")
    if card["unknowns"]:
        for item in card["unknowns"]:
            lines.append("- " + item["field"] + ": " + item["text"] + " (" + item["source"] + ")")
    else:
        lines.append("- none")
    return "\n".join(lines) + "\n"


def check_draft(card, draft):
    findings = []
    if not draft or not draft.strip():
        findings.append("draft is empty")
        return False, findings
    for finding in scan_forbidden(draft):
        findings.append("forbidden content in draft: " + finding)
    for field in CORE_FIELDS:
        if not card.get(field):
            findings.append("missing field: " + field)
        if field not in card.get("provenance", {}):
            findings.append("missing provenance: " + field)
    if not card.get("roast_lines"):
        findings.append("missing roast_lines")
    for item in card.get("unknowns", []):
        for field in CORE_FIELDS:
            if item["text"] == card.get(field):
                findings.append("UNKNOWN claim leaked into field: " + field)
    if card.get("name") and card["name"] not in draft:
        findings.append("draft does not contain the coin name")
    for roast in card.get("roast_lines", []):
        if roast not in draft:
            findings.append("draft missing roast line: " + roast)
    return (not findings), findings


def run_pipeline(receipt):
    card = receipt_to_card(receipt)
    draft = card_to_draft(card)
    ok, findings = check_draft(card, draft)
    return {"card": card, "draft": draft, "check_pass": ok, "findings": findings}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run lore-card, lore-draft and lore-check on one receipt JSON.")
    parser.add_argument("receipt", help="path to a receipt JSON file")
    args = parser.parse_args(argv)
    try:
        receipt = load_receipt(args.receipt)
    except ForbiddenError as exc:
        print("REFUSED: " + str(exc), file=sys.stderr)
        return 2
    except (ValueError, OSError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 1
    try:
        result = run_pipeline(receipt)
    except ValueError as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 1
    print(result["draft"], end="")
    print("CHECK: " + ("PASS" if result["check_pass"] else "FAIL"))
    for finding in result["findings"]:
        print("- " + finding)
    return 0 if result["check_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
