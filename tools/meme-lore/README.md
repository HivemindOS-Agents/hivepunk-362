# meme-lore-roaster

opportunity: none

Turns a JSON lore card about a meme coin into a short, ready-to-read roast script. Dependency-free: Python 3 standard library only, no network.

## Usage

Demo with the built-in sample card:

~~~sh
python3 roaster.py --demo
~~~

Roast a lore card file:

~~~sh
python3 roaster.py card.json
~~~

A lore card is a JSON object with these fields:

~~~json
{
  "name": "Sir Ribbit Ledger",
  "mascot": "a frog in a tiny accountant visor, clutching a calculator",
  "origin": "hatched in a group chat after someone lost a trivia bet",
  "drama": "the devs argued for a week about whether the frog should wear a tie",
  "roast_lines": ["your frog does taxes better than your portfolio does anything"]
}
~~~

Output is deterministic for a given coin name (line order is seeded from the name), so the same card always prints the same script.

## Guard

The tool refuses a card (exit code 2, nothing printed to stdout) if any field contains:

- a price or dollar amount
- a contract address (0x-style, long base58, or the words "contract address")
- buy / sell / long / short / invest / pump / moon style hints

This is a content guard for the script, not financial advice, and it does not verify any real coin, price, or address.

## Self-test

Run alone in this folder, no arguments, no network:

~~~sh
python3 self_test.py
~~~

It checks the sample card output, CLI file input, determinism, and that price / contract / buy-hint cards are refused.

## Untested parts

- Not run against any real coin or live lore source; all sample content is fictional.
- The forbidden-content guard is regex-based and may miss obfuscated or misspelled hints, and may occasionally flag an innocent long token as contract-like.
- Only tested with the Python version available at build time; no other Python versions or operating systems were checked.
- No ARTIFACTS.md entry is added until the logged self-test passes.
