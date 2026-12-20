#!/usr/bin/env python3
"""Standalone self-test for roaster.py. Run: python3 self_test.py (no args, no network)."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import roaster  # noqa: E402

CHECKS = []


def check(label, condition):
    CHECKS.append((label, bool(condition)))
    print(("PASS" if condition else "FAIL") + ": " + label)


def card_with(**overrides):
    card = dict(roaster.SAMPLE_CARD)
    card["roast_lines"] = list(roaster.SAMPLE_CARD["roast_lines"])
    card.update(overrides)
    return card


def run_cli(args):
    return subprocess.run([sys.executable, os.path.join(HERE, "roaster.py")] + args,
                          capture_output=True, text=True, timeout=30)


def main():
    script = roaster.build_script(card_with())
    check("sample script contains name", roaster.SAMPLE_CARD["name"] in script)
    check("sample script contains mascot", roaster.SAMPLE_CARD["mascot"] in script)
    check("sample script includes every roast line", all(x in script for x in roaster.SAMPLE_CARD["roast_lines"]))
    check("sample script has no forbidden content", not roaster.find_forbidden(script))
    check("output is deterministic", roaster.build_script(card_with()) == script)

    # Forbidden-content guard: each of these must be detected / refused.
    check("detects price", bool(roaster.find_forbidden("only $4.20 each")))
    check("detects contract address", bool(roaster.find_forbidden("mint: 0x" + "a" * 40)))
    check("detects contract label", bool(roaster.find_forbidden("contract address: see site")))
    check("detects buy hint", bool(roaster.find_forbidden("buy now before it moons")))
    check("detects sell hint", bool(roaster.find_forbidden("sell the top")))

    for bad in ("price: $9", "contract address 0x" + "b" * 40, "buy the dip"):
        try:
            roaster.build_script(card_with(drama=bad))
            refused = False
        except ValueError:
            refused = True
        check("build refuses card with %r" % bad[:24], refused)

    # CLI: demo mode, file mode, and refusal mode.
    demo = run_cli(["--demo"])
    check("CLI --demo exits 0", demo.returncode == 0)
    check("CLI --demo prints name", roaster.SAMPLE_CARD["name"] in demo.stdout)

    with tempfile.TemporaryDirectory() as tmp:
        good_path = os.path.join(tmp, "card.json")
        with open(good_path, "w", encoding="utf-8") as fh:
            json.dump(card_with(), fh)
        good = run_cli([good_path])
        check("CLI file card exits 0", good.returncode == 0)
        check("CLI file card matches library output", good.stdout == script)

        bad_path = os.path.join(tmp, "bad.json")
        with open(bad_path, "w", encoding="utf-8") as fh:
            json.dump(card_with(roast_lines=["buy now, only $1"]), fh)
        bad = run_cli([bad_path])
        check("CLI refuses forbidden card (nonzero exit)", bad.returncode != 0)
        check("CLI prints nothing to stdout when refusing", bad.stdout == "")

    failed = [label for label, ok in CHECKS if not ok]
    print("\n%d/%d checks passed" % (len(CHECKS) - len(failed), len(CHECKS)))
    if failed:
        print("FAILED: " + ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
