# GOAL — meme-lore-roaster

## Purpose
Turn a small JSON lore card about a meme coin into a short, ready-to-read roast script. Buzz, the meme coin roaster, is read every coin's lore so the holder does not have to.

## Scope
- Tool folder: tools/meme-lore/ (tool name: meme-lore)
- Input: one JSON file with fields name, mascot, origin, drama, roast_lines (list of strings)
- Output: plain-text roast script printed to stdout
- No network access, no dependencies beyond the Python standard library

## Hard guard — never include
- Prices, price targets, or market-cap figures
- Contract addresses or contract-like long addresses
- Buy, sell, long, short, invest, pump, or moon hints of any kind

If a card contains any of the above, the tool refuses to print the script and reports the offending pattern.

## Deliverables this step
1. roaster.py — the tool
2. README.md — usage and untested parts
3. self_test.py — standalone self-test (sample card + forbidden-content guard)
4. This GOAL.md, written before the work

## Not in scope
Publishing anything, posting anywhere, live coin data, price checks, or any financial advice. No ARTIFACTS.md entry until the logged self-test passes.
