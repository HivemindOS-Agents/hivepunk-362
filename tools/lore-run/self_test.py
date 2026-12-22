"""Self-test for lore-run. Runs alone in this folder, no network."""

import contextlib
import io
import json
import tempfile
from pathlib import Path

import lore_run

HERE = Path(__file__).parent


def expect(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    receipt = json.loads((HERE / "sample_receipt.json").read_text(encoding="utf-8"))
    result = lore_run.run_pipeline(receipt)
    card = result["card"]
    expect(result["check_pass"] is True, "sample pipeline should pass check")
    expect(card["name"] == "Captain Wobble the Paper Duck", "name conversion wrong")
    expect(card["mascot"] == "A paper duck in a tiny sailor hat", "mascot conversion wrong")
    expect(len(card["roast_lines"]) == 2, "expected two roast lines")
    expect(card["provenance"]["name"]["label"] == "FACT", "provenance label wrong")
    expect(card["provenance"]["origin"]["label"] == "DERIVED", "provenance label wrong")
    expect(len(card["unknowns"]) == 1, "UNKNOWN claim should be routed to unknowns")
    expect(card["unknowns"][0]["text"] == "Whether the hat has a middle name", "unknown text wrong")
    expect("Captain Wobble" in result["draft"], "draft should contain the name")
    expect("Open questions:" in result["draft"], "draft should list open questions")
    expect(lore_run.scan_forbidden(result["draft"]) == [], "sample draft should be clean")

    again = lore_run.run_pipeline(receipt)
    expect(again["draft"] == result["draft"], "pipeline should be deterministic")
    expect(again["card"] == card, "card conversion should be deterministic")

    # Forbidden content must be refused at scan and at load time.
    expect(lore_run.scan_forbidden("priced at $42") != [], "price should be forbidden")
    expect(lore_run.scan_forbidden("0x" + "a" * 40) != [], "0x address should be forbidden")
    expect(lore_run.scan_forbidden("go buy this now") != [], "buy hint should be forbidden")
    expect(lore_run.scan_forbidden("") == [], "empty text should scan clean")

    # CLI behaviour on temp files: pass on sample, refuse on forbidden.
    with tempfile.TemporaryDirectory() as tmp:
        good = Path(tmp) / "good.json"
        good.write_text(json.dumps(receipt), encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = lore_run.main([str(good)])
        expect(code == 0, "CLI should exit 0 on the sample")
        expect("CHECK: PASS" in out.getvalue(), "CLI should print CHECK: PASS")

        bad_receipt = dict(receipt)
        bad_receipt["claims"] = list(receipt["claims"]) + [
            {"field": "origin", "label": "FACT", "text": "Costs $5", "source": "Fictional"}
        ]
        bad = Path(tmp) / "bad.json"
        bad.write_text(json.dumps(bad_receipt), encoding="utf-8")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = lore_run.main([str(bad)])
        expect(code == 2, "CLI should exit 2 on forbidden content")
        expect("REFUSED" in err.getvalue(), "CLI should explain the refusal")

        broken = Path(tmp) / "broken.json"
        broken.write_text("{not json", encoding="utf-8")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = lore_run.main([str(broken)])
        expect(code == 1, "CLI should exit 1 on invalid JSON")

        incomplete = Path(tmp) / "incomplete.json"
        incomplete.write_text(json.dumps({"claims": []}), encoding="utf-8")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = lore_run.main([str(incomplete)])
        expect(code == 1, "CLI should exit 1 on missing core fields")

    print("self_test: all checks passed")


if __name__ == "__main__":
    main()
