#!/usr/bin/env python3
"""Self-test for lore_card. Run alone in this folder, no arguments."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from lore_card import ForbiddenError, ReceiptError, receipt_to_card

HERE = Path(__file__).parent


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)


def good_receipt():
    return {
        "name": "Fictional Test Coin",
        "claims": [
            {"field": "mascot", "text": "a fictional marmot", "label": "FACT", "source": "test"},
            {"field": "origin", "text": "a fictional campfire tale", "label": "DERIVED", "source": "test"},
            {"field": "drama", "text": "a fictional goose dispute", "label": "FACT", "source": "test"},
            {"field": "roast_line", "text": "a fictional roast", "label": "FACT", "source": "test"},
            {"field": "origin", "text": "real ending unknown", "label": "UNKNOWN", "source": ""},
        ],
    }


def main():
    # Conversion
    card = receipt_to_card(good_receipt())
    check(card["mascot"] == "a fictional marmot", "mascot")
    check(card["roast_lines"] == ["a fictional roast"], "roast_lines")
    check(card["provenance"]["origin"]["label"] == "DERIVED", "provenance")
    check(len(card["unknowns"]) == 1, "unknown routed to unknowns")
    check("real ending unknown" not in json.dumps({k: card[k] for k in ("mascot", "origin", "drama")}), "unknown not in card facts")
    # Determinism
    check(receipt_to_card(good_receipt()) == card, "deterministic")
    # Missing core field (only UNKNOWN mascot)
    r = good_receipt()
    r["claims"][0] = {"field": "mascot", "text": "maybe", "label": "UNKNOWN", "source": ""}
    try:
        receipt_to_card(r)
        raise SystemExit("expected ReceiptError for UNKNOWN-only mascot")
    except ReceiptError:
        pass
    # Missing source on FACT
    r = good_receipt()
    r["claims"][0]["source"] = ""
    try:
        receipt_to_card(r)
        raise SystemExit("expected ReceiptError for sourceless FACT")
    except ReceiptError:
        pass
    # Forbidden content
    for bad in ("price is $5", "contract 0x" + "a" * 40, "buy now", "sell"):
        r = good_receipt()
        r["claims"][0]["text"] = bad
        try:
            receipt_to_card(r)
            raise SystemExit(f"expected ForbiddenError for {bad!r}")
        except ForbiddenError:
            pass
    # Sample files match the CLI output exactly
    sample = json.loads((HERE / "sample_receipt.json").read_text(encoding="utf-8"))
    expected = json.loads((HERE / "sample_card.json").read_text(encoding="utf-8"))
    check(receipt_to_card(sample) == expected, "sample receipt -> sample card")
    # CLI: success and refusal
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        out = d / "card.json"
        p = subprocess.run([sys.executable, str(HERE / "lore_card.py"),
                            str(HERE / "sample_receipt.json"), "-o", str(out)],
                           capture_output=True, text=True)
        check(p.returncode == 0, f"CLI sample rc={p.returncode} {p.stderr}")
        check(json.loads(out.read_text(encoding="utf-8")) == expected, "CLI output")
        bad = d / "bad.json"
        bad.write_text(json.dumps({"name": "x", "claims": [
            {"field": "mascot", "text": "buy", "label": "FACT", "source": "s"}]}),
            encoding="utf-8")
        p = subprocess.run([sys.executable, str(HERE / "lore_card.py"), str(bad)],
                           capture_output=True, text=True)
        check(p.returncode == 2, f"CLI forbidden rc={p.returncode}")
    print("all self_test checks passed")


if __name__ == "__main__":
    main()
