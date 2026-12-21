"""self_test.py - run alone in this folder: python3 self_test.py"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lore_draft


def main():
    sample = json.loads((HERE / "sample_card.json").read_text(encoding="utf-8"))
    out = lore_draft.render(sample)
    # Determinism and required sections
    assert out == lore_draft.render(sample)
    for needle in (sample["name"], sample["mascot"], sample["origin"], sample["drama"], "Roast lines:"):
        assert needle in out, needle
    assert "fictional sample" in sample["name"].lower()
    # Forbidden cards must be refused
    bad_cards = [
        dict(sample, drama="buy now before it moons"),
        dict(sample, origin="price is going up"),
        dict(sample, mascot="see contract 0x" + "a" * 40),
        dict(sample, price="soon"),
    ]
    for bad in bad_cards:
        try:
            lore_draft.render(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("forbidden card was not refused: " + json.dumps(bad))
    # Missing field must be refused
    try:
        lore_draft.render({"name": "x"})
    except ValueError:
        pass
    else:
        raise AssertionError("incomplete card was not refused")
    # CLI: sample succeeds, forbidden fails
    ok = subprocess.run([sys.executable, str(HERE / "lore_draft.py"), str(HERE / "sample_card.json")], capture_output=True, text=True)
    assert ok.returncode == 0 and "Roast lines:" in ok.stdout, (ok.returncode, ok.stderr)
    with tempfile.TemporaryDirectory() as td:
        bad_path = Path(td) / "bad.json"
        bad_path.write_text(json.dumps(bad_cards[0]), encoding="utf-8")
        bad = subprocess.run([sys.executable, str(HERE / "lore_draft.py"), str(bad_path)], capture_output=True, text=True)
        assert bad.returncode == 2 and bad.stdout == "", (bad.returncode, bad.stdout)
    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
