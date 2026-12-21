#!/usr/bin/env python3
import copy, json, subprocess, sys, tempfile, os
import lore_check as lc

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    sample = json.load(open(os.path.join(here, "sample_data.json"), encoding="utf-8"))
    card, rec = sample["card"], sample["receipt"]
    assert lc.validate_card(card) == [], lc.validate_card(card)
    assert lc.validate_receipt(rec) == [], lc.validate_receipt(rec)
    assert lc.find_forbidden(card) == [] and lc.find_forbidden(rec) == []
    # missing source on FACT
    bad = copy.deepcopy(card); bad["claims"][0]["sources"] = []
    assert any("needs >=1 source" in e for e in lc.validate_card(bad))
    # bad label
    bad = copy.deepcopy(card); bad["claims"][0]["label"] = "GUESS"
    assert lc.validate_card(bad)
    # unknown source ref
    bad = copy.deepcopy(rec); bad["findings"][0]["sources"] = ["nope"]
    assert any("unknown source" in e for e in lc.validate_receipt(bad))
    # missing adversarial
    bad = copy.deepcopy(rec); bad["adversarial"] = ""
    assert any("adversarial" in e for e in lc.validate_receipt(bad))
    # forbidden price / address / hint
    assert lc.find_forbidden({"x": "price $1.23"})
    assert lc.find_forbidden({"x": "0x" + "a" * 40})
    assert lc.find_forbidden({"x": "buy now"})
    # CLI on sample files
    with tempfile.TemporaryDirectory() as d:
        cp, rp = os.path.join(d, "c.json"), os.path.join(d, "r.json")
        json.dump(card, open(cp, "w")); json.dump(rec, open(rp, "w"))
        ok = subprocess.run([sys.executable, os.path.join(here, "lore_check.py"), "--card", cp, "--receipt", rp], capture_output=True, text=True)
        assert ok.returncode == 0 and "OK" in ok.stdout, ok.stdout + ok.stderr
        json.dump({"name": "x $5"}, open(cp, "w"))
        bad = subprocess.run([sys.executable, os.path.join(here, "lore_check.py"), "--card", cp], capture_output=True, text=True)
        assert bad.returncode == 2, bad.stdout
    print("self_test: all checks passed")
    return 0

if __name__ == "__main__":
    sys.exit(main())
