# lore-run

opportunity: none

## GOAL

Run the lore-card -> lore-draft -> lore-check chain on a single
research receipt JSON file and print the draft plus its check
result, refusing prices, contract/wallet addresses and buy/sell
hints. This GOAL section stands in for a separate GOAL.md because
the tool is limited to four files.

## What it does

1. **lore-card stage** (`receipt_to_card`): converts FACT/DERIVED
   claims into a card (`name`, `mascot`, `origin`, `drama`,
   `roast_lines`, `provenance`, `unknowns`). UNKNOWN claims are
   routed only to `unknowns`.
2. **lore-draft stage** (`card_to_draft`): renders the card as a
   plain-text draft with provenance footnotes and an open-questions
   section.
3. **lore-check stage** (`check_draft`): verifies required fields,
   provenance coverage, at least one roast line, that UNKNOWN text
   did not leak into card facts, and that the draft contains no
   forbidden content.

The three stages are implemented in-process in `lore_run.py` so
the tool runs alone in its own folder. It does not import or
read the separate lore-card, lore-draft or lore-check tools.

## Usage

```
python3 lore_run.py sample_receipt.json
```

- Exit 0: draft printed and check passed.
- Exit 1: invalid receipt, or check failed (findings printed).
- Exit 2: forbidden content found (prices, 0x contract addresses,
  Solana-style addresses, buy/sell/pump/100x hints); no draft
  is printed.

Receipt format (see `sample_receipt.json`):

```json
{
  "coin": "Display Name",
  "claims": [
    {"field": "name", "label": "FACT",
     "text": "...", "source": "..."},
    {"field": "roast_line", "label": "DERIVED",
     "text": "...", "source": "..."},
    {"field": "mascot", "label": "UNKNOWN",
     "text": "...", "source": "..."}
  ]
}
```

Allowed fields: `name`, `mascot`, `origin`, `drama`, `roast_line`
(multiple `roast_line` claims become `roast_lines`). Allowed
labels: `FACT`, `DERIVED`, `UNKNOWN`. Every claim needs a
non-empty `text` and `source`.

## Sample data

`sample_receipt.json` is entirely fictional: Captain Wobble, a
paper-duck character invented for these samples. It contains no
facts about any real coin, token, person or project.

## Untested

- Not yet run under the logged HivemindOS self-test; treat as
  untested until that pass is recorded.
- The exact schemas of the standalone lore-card, lore-draft and
  lore-check tools could not be confirmed from inside this
  folder, so this in-process chain follows the documented
  behaviour (labels, provenance, forbidden-content refusal)
  rather than a byte-for-byte copy of those tools.
- Forbidden-content patterns are a practical blocklist, not an
  exhaustive detector; novel phrasings could slip through.

No ARTIFACTS.md entry has been added; that happens only after
the logged self-test passes.
