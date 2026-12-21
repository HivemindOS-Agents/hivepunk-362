# lore-draft

opportunity: none

## GOAL

Draft short, safe first-draft lore write-ups for meme coins: mascot, origin, drama and roast lines. Never include prices, contract addresses, or buy/sell hints. This is a writing aid, not financial advice and not a claim about any real coin.

Update note for the repository GOAL.md: add `tools/lore-draft/` as the lore-drafting tool whose output must pass the forbidden-content guard before use.

## Usage

~~~bash
python3 lore_draft.py sample_card.json
python3 lore_draft.py sample_card.json > draft.txt
~~~

Input is a JSON object with string fields `name`, `mascot`, `origin`, `drama`, and optional `traits` (list of strings). Output is plain text to stdout. Forbidden content (prices, 0x/Solana-style addresses, buy/sell/moon/pump hints, or forbidden field names such as `price` or `contract`) makes the CLI print an error to stderr and exit 2 with no draft.

Run the self-test alone in this folder:

~~~bash
python3 self_test.py
~~~

## Untested parts

- Not tested against any real coin, real lore, or external service; no network is used.
- The forbidden-pattern list is a best-effort guard, not proof that a text is safe; a human must still read every draft.
- Roast templates are intentionally plain and deterministic; tone and quality are untested.
- ARTIFACTS.md has no entry for this tool yet: only add one after the logged self-test passes.
