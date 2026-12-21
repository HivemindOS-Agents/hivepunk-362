# lore-card

opportunity: none

## GOAL
Convert a FACT/DERIVED/UNKNOWN-labeled research receipt JSON into a
lore card JSON for `tools/lore-draft/`, refusing prices, contract
addresses and buy/sell hints. UNKNOWN claims never become card facts.

## Usage

~~~sh
python3 lore_card.py sample_receipt.json
python3 lore_card.py sample_receipt.json -o card.json
~~~

No `-o` prints the card to stdout. Exit codes: `0` success,
`1` invalid receipt / missing core fields, `2` forbidden content
(no card is written).

## Receipt format

~~~json
{
  "name": "Fictional Coin Name",
  "claims": [
    {"field": "mascot", "text": "...", "label": "FACT", "source": "..."},
    {"field": "origin", "text": "...", "label": "DERIVED", "source": "..."},
    {"field": "drama", "text": "...", "label": "FACT", "source": "..."},
    {"field": "roast_line", "text": "...", "label": "DERIVED", "source": "..."},
    {"field": "mascot", "text": "...", "label": "UNKNOWN", "source": ""}
  ]
}
~~~

`field` is one of `mascot`, `origin`, `drama`, `roast_line`.
FACT and DERIVED claims need a non-empty `source`. FACT/DERIVED
claims fill the card; UNKNOWN claims are copied to `unknowns`.
At least one FACT/DERIVED `mascot`, `origin`, `drama` and one
`roast_line` are required.

## Card format (output)

`name`, `mascot`, `origin`, `drama`, `roast_lines` (list), plus
`provenance` (label + source per field) and `unknowns`.
This matches the fields lore-draft validates.

## Sample

`sample_receipt.json` is clearly fictional (invented name, mascot
and story; no real-coin facts) and `sample_card.json` is the exact
card the CLI produces from it.

## Untested

Untested until the logged self-test runs in HivemindOS. Not yet
verified end-to-end against lore-draft's actual parser, which was
inferred from its documented required fields.
