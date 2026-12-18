# Changelog

All notable changes to this guide. Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
the guide is versioned, not the protocol.

## [Unreleased]

Nothing yet. If an `ord` flag changes, an explorer dies or a fee table goes stale,
it lands here first.

## [1.0] — 2026-12-18

First public version. Everything below was run or checked before publishing.

### Added

- **12 documents**, in two registers: plain language for people who have never used
  Bitcoin, and exact commands for the agents that work for them.
  `01` Bitcoin and Ordinals without the hype · `02` how a book is stored in Bitcoin ·
  `03` inscribe without code · `04` inscribe with your own node · `05` big books ·
  `06` AI agents · `07` finding and exploring · `08` immutability and censorship ·
  `09` costs · `10` legal and ethics · `11` glossary · `12` FAQ.
- **`scripts/prepare_book.py`** — splits a book into pieces under 390 kB and writes
  `manifest.json`, `batch.yaml` and `commands.sh`. Tested on a real PDF (184,292 B →
  21,962 B of text, 11.9%, 8.4× smaller), on an EPUB (6 pieces, accents intact) and on Markdown.
- **`scripts/inscribe.sh`** — computes the cost before spending, refuses files over the
  safe limit, `--simulate` needs no node.
- **`scripts/verify.py`** — downloads `<server>/content/<ID>`, checks `sha256` and metadata.
  Tested against a simulated `ord` server: match → exit 0, mismatch → exit 1, missing ID → exit 1.
- **`scripts/reader.html`** — web reader that walks a parent inscription and its chapters.
- **`templates/agent-prompt.md`** — system prompt with hard limits and mandatory human
  approval before spending.
- **`examples/`** — real output of the script on the Bitcoin whitepaper, so the format is
  visible without reading 380 kB of JSON.

### Verified

- 64 relative links across all Markdown, 0 broken.
- Explorer table checked in a real browser: `ord.io` returns 404 (`DEPLOYMENT_NOT_FOUND`)
  and was replaced by Ordiscan; `explorer.hiro.so` now serves Stacks, not Ordinals.
- Costs computed from live `mempool.space` fees, with the formula written out so anyone
  can redo the sum.

### Known limits

- ~390 kB per inscription, derived from `MAX_STANDARD_TX_WEIGHT = 400,000` WU. The working
  ceiling of 380,000 B is a safety margin, not a measured maximum.
- `https://ordinals.com/inscription/<ID>` sits behind an anti-bot check; it works in a
  browser, not with `curl`.
- Hiro's public API answered `Missing Authentication Token` for the `mime_type` filter, so
  indexed PDF books could not be confirmed live.
- Wallet and inscription-service support (Xverse, UniSat, Leather, OrdinalsBot, Gamma) is
  based on secondary sources, not on our own transactions.

### Notes

- Licences: MIT for code, CC0 1.0 for texts — so anyone can copy, translate and inscribe them.
- The guide explains what immutability does **not** promise. Availability is still somebody's job.
