# GOAL

opportunity: none

Scan a folder of labeled research receipt JSONs and produce one Markdown
index: per-coin FACT / DERIVED / UNKNOWN counts, missing required fields,
and forbidden-content findings (prices, contract/wallet addresses,
buy/sell hints). This is the roster step before lore-card / lore-draft:
it shows what each coin's receipt actually covers and what is still unknown.

## Usage

    python lore_index.py <folder> [--out INDEX.md]

- `<folder>`: folder of `.json` receipt files. Each file may hold one
  receipt object or a list of receipt objects.
- `--out`: Markdown index to write (default: `INDEX.md` in the current
  folder when run as a script; `main()` writes it there too).

Receipt shape (same labelling as the earlier lore tools):

    {"coin": "Fictional Name",
     "claims": [{"label": "FACT", "field": "name",
                 "value": "...", "source": "..."}]}

Exit codes:

- `0`: all receipts valid, no forbidden content.
- `1`: missing/invalid required fields, unreadable JSON, or bad folder.
- `2`: forbidden content found (prices, addresses, buy/sell hints).
  The Markdown index is still written, with a Forbidden section.

## Files

- `lore_index.py`: the CLI (`scan_folder`, `analyse_receipt`,
  `render_markdown`, `main`).
- `sample_receipts.json`: clearly fictional sample receipts (Captain
  Wobble, Baron Biscuit). No real-coin facts, no prices, no addresses,
  no buy/sell hints.
- `self_test.py`: imports the tool and checks counts, missing-field
  reporting, forbidden refusal, determinism and CLI exit codes on
  temporary folders.

## Untested

- The logged HivemindOS self-test run has not happened yet; do not add an
  ARTIFACTS.md entry until it passes.
- Forbidden detection is pattern-based (currency amounts, `0x...`
  addresses, Solana-style long base58 strings, and hint words such as
  buy/sell/pump). It will miss obfuscated or paraphrased hints and may
  flag innocent long base58-like strings. Treat the index as a
  receipt-coverage report, not a safety guarantee.
- Receipts in other shapes (nested claims, non-JSON files) are not
  supported.
