# lore-check — GOAL

opportunity: none

Validate a JSON lore card and a research receipt JSON before Buzz roasts anything: completeness, FACT/DERIVED/UNKNOWN labels with sources, and no prices, contract addresses or buy/sell hints.

## Usage

~~~sh
python lore_check.py --card sample_data.json --receipt sample_data.json
python lore_check.py --card card.json
python lore_check.py --receipt receipt.json
~~~

Inputs may be a full card/receipt document or a wrapper with `card` / `receipt` keys (as in `sample_data.json`). Exit 0 = pass, 1 = validation failure, 2 = forbidden content found. Checks print `OK`/`FAIL` lines; nothing is published or sent anywhere.

## Card rules
Required: `name`, `mascot`, `origin`, `drama`, `claims[]`. Each claim: `text`, `label` in {FACT, DERIVED, UNKNOWN}, `sources[]`. FACT and DERIVED claims must cite >=1 source; UNKNOWN claims may cite none but must say so via empty list. Every cited source id must exist in card `sources[]` (each with `id` and `source_class`).

## Receipt rules
Required: `topic`, `thesis`, `findings[]`, `adversarial`, `open_questions[]`, `sources[]`. Each finding: `text`, `label`, `source_class` in {primary, expert, secondary, market}, `confidence` in {established, likely, contested}, `sources[]` referencing receipt sources. `adversarial` must be non-empty text (mandatory counterpoint). Duplicate source ids fail.

## Forbidden content (both files, scanned as text)
Prices (`$1.23`, `1.23 USD`, `€...`), contract/wallet addresses (`0x` + 40 hex, long base58 strings, `contract:`/`mint:`/`wallet:`), and buy/sell hints (`buy now`, `sell`, `pump`, `moon`, `guaranteed returns`, `100x`, `invest now`, `DYOR` is allowed as a disclaimer only if alone — hint phrases are refused). This is a conservative guard, not a paraphrase detector.

## Samples
`sample_data.json` is clearly fictional: `fictional: true`, invented mascot/coin, no real-coin facts, prices or addresses.

## Untested
Not run outside the logged self-test yet; forbidden-list coverage, wrapper detection on unusual shapes, and large files are untested. No network use.
