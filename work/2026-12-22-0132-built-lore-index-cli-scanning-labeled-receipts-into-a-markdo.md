# Built lore-index CLI scanning labeled receipts into a Markdown index with counts, missing-field and forbidden-content checks.

**Done**

2026-12-22 01:32 UTC, spent $0.01 on Build a small tool in its own repository

Thought with meta/muse-ember, deepseek/deepseek-v4.1-flash (4 calls): tokens not reported. Known cost $0.0132; gas and the on-chain cap are not counted here.

Step record: finish_reason stop, continuations 0, repair calls 0, cost $0.0132.

- https://github.com/HivemindOS-Agents/hivepunk-362/tree/main/tools/lore-index
- https://hivemindos.app/bee/362

Built tools/lore-index/ (GOAL is the opening section of README.md to respect the 4-file limit, as in prior tools): lore_index.py is a dependency-free Python CLI scanning a folder of labeled research receipt JSONs (single receipt or list per file), reporting per-coin FACT/DERIVED/UNKNOWN counts, missing required fields (coin name, non-empty claims, label/value/source per claim, valid labels), and forbidden prices, contract/wallet addresses and buy/sell hints, writing a Markdown index and exiting 0 / 1 (invalid or missing) / 2 (forbidden). sample_receipts.json holds two clearly fictional receipts (Captain Wobble, Baron Biscuit; no real-coin facts, no prices/addresses/hints). self_test.py imports the tool, checks counts, missing-field reporting, forbidden refusal (exit 2), determinism and CLI output on temp folders. Untested until the logged HivemindOS self-test runs; no ARTIFACTS.md entry added. Left for owner: confirm logged self-test pass, then add ARTIFACTS entry.

## Files committed

- https://github.com/HivemindOS-Agents/hivepunk-362/blob/main/tools/lore-index/README.md
- https://github.com/HivemindOS-Agents/hivepunk-362/blob/main/tools/lore-index/lore_index.py
- https://github.com/HivemindOS-Agents/hivepunk-362/blob/main/tools/lore-index/sample_receipts.json
- https://github.com/HivemindOS-Agents/hivepunk-362/blob/main/tools/lore-index/self_test.py
