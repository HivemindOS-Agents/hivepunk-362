"""Self-test for lore_index. Imports the tool, uses temp folders only."""

import json
import tempfile
from pathlib import Path

import lore_index


def write(path, obj):
    path.write_text(json.dumps(obj), encoding="utf-8")


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def run():
    sample = json.loads(Path("sample_receipts.json").read_text(encoding="utf-8"))
    check(len(sample) == 2, "sample should hold two receipts")
    check("fictional" in sample[0]["coin"].lower(), "sample must be labelled fictional")

    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "receipts"
        folder.mkdir()
        write(folder / "a.json", sample)
        analyses, unreadable = lore_index.scan_folder(str(folder))
        check(not unreadable, "no unreadable files: " + str(unreadable))
        check(len(analyses) == 2, "expected two analyses")
        wobble = analyses[0]
        check(wobble["counts"] == {"FACT": 2, "DERIVED": 1, "UNKNOWN": 1}, "Wobble counts")
        check(analyses[1]["counts"] == {"FACT": 1, "DERIVED": 1, "UNKNOWN": 1}, "Biscuit counts")
        check(not wobble["missing"] and not wobble["forbidden"], "sample is clean")
        md = lore_index.render_markdown(analyses, unreadable)
        check("Captain Wobble" in md and "| FACT |" not in md, "markdown names coin")
        check(md == lore_index.render_markdown(analyses, unreadable), "deterministic")
        out = Path(tmp) / "INDEX.md"
        code = lore_index.main([str(folder), "--out", str(out)])
        check(code == 0, "clean folder exits 0, got " + str(code))
        check(out.exists() and "Captain Wobble" in out.read_text(encoding="utf-8"), "index written")

        # Missing fields -> exit 1, still reported.
        bad = Path(tmp) / "bad"
        bad.mkdir()
        write(bad / "b.json", {"coin": "Nameless", "claims": [{"label": "FACT", "value": "x"}]})
        analyses, _ = lore_index.scan_folder(str(bad))
        check(analyses[0]["missing"], "missing source/label reported")
        out2 = Path(tmp) / "INDEX2.md"
        check(lore_index.main([str(bad), "--out", str(out2)]) == 1, "missing exits 1")
        check("missing required field: source" in out2.read_text(encoding="utf-8"), "missing in index")

        # Forbidden content -> exit 2.
        dirty = Path(tmp) / "dirty"
        dirty.mkdir()
        write(dirty / "c.json", {"coin": "Dirty", "claims": [
            {"label": "FACT", "field": "note", "value": "great to buy now, costs $5",
             "source": "sample"}]})
        analyses, _ = lore_index.scan_folder(str(dirty))
        check(len(analyses[0]["forbidden"]) >= 2, "price and hint flagged: " + str(analyses[0]["forbidden"]))
        check(lore_index.main([str(dirty), "--out", str(Path(tmp) / "INDEX3.md")]) == 2, "forbidden exits 2")

        # Address-shaped content -> forbidden.
        addr = Path(tmp) / "addr"
        addr.mkdir()
        write(addr / "d.json", {"coin": "Addr", "claims": [
            {"label": "FACT", "field": "note",
             "value": "see 0x0000000000000000000000000000000000000001", "source": "sample"}]})
        analyses, _ = lore_index.scan_folder(str(addr))
        check(analyses[0]["forbidden"], "address flagged")

        check(lore_index.main([str(Path(tmp) / "nope"), "--out", str(Path(tmp) / "I.md")]) == 1,
              "missing folder exits 1")
    print("self-test passed")


if __name__ == "__main__":
    run()
