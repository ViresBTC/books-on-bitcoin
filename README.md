# Books on Bitcoin

[![Release](https://img.shields.io/github/v/release/ViresBTC/books-on-bitcoin?label=release&color=informational)](https://github.com/ViresBTC/books-on-bitcoin/releases/latest)
[![Docs licence: CC0](https://img.shields.io/badge/docs-CC0%201.0-lightgrey)](LICENSE-TEXTOS)
[![Code licence: MIT](https://img.shields.io/badge/code-MIT-blue)](LICENSE)
[![Last commit](https://img.shields.io/github/last-commit/ViresBTC/books-on-bitcoin?color=success)](https://github.com/ViresBTC/books-on-bitcoin/commits/main)

**An open guide to inscribing, finding and preserving books on Bitcoin with the Ordinals protocol.**

Written for two kinds of readers:

- **People who have never touched Bitcoin.** No jargon, no promises, with the real numbers for what it costs and what can break.
- **AI agents** (Claude, Codex, Hermes, whatever you use) that need exact instructions: commands, limits, APIs and a prompt ready to copy.

> An inscription on Bitcoin cannot be edited, cannot be deleted, and does not belong to any company.
> This repository explains how to use that to store books — and also when **not** to.

---

## The idea in 30 seconds

Bitcoin is a public database that nobody controls. Since 2023, the **Ordinals** protocol lets you write a file inside a Bitcoin transaction and tie it to a satoshi (the smallest unit of bitcoin).

That file can be a PDF, an EPUB, a TXT, an HTML page or an image. Once the transaction is in a confirmed block, **the content becomes part of Bitcoin's history**. There is no admin panel, no company that can close your account, no server that can be seized.

The practical limit: **~390 kB per inscription**, plus **the network fee**. That changes the whole strategy: a big book is not inscribed "in one go", it is inscribed chapter by chapter and linked with an index. That is the heart of this guide.

---

## Why this repository exists

In 2025 and 2026 we watched archives that many people used daily get shut down. The loudest case was **Anna's Archive**: the team lost access to its own servers after an enforcement action, and its `.org` domain was suspended.

- Coverage: [Xataka](https://www.xataka.com/literatura-comics-y-juegos/anna-s-archive-ha-desaparecido-internet-su-equipo-ha-perdido-acceso-a-sus-propios-servidores) · [Ars Technica](https://arstechnica.com/tech-policy/2026/01/annas-archive-loses-org-domain-says-suspension-likely-unrelated-to-spotify-piracy)

What happened was not a technical failure. It was the logical consequence of a design: **when a book lives on a server, it lives exactly as long as somebody can pay for that server and is allowed to switch it on.**

This repo is not a copy of that archive, and it is not a tutorial for getting around copyright (read [Legal and ethics](docs/10-legal-and-ethics.md) before inscribing anything you did not write yourself). It is the part that can be taught in public: **how the infrastructure works so that a text survives its library.**

---

## What you will learn

| # | Document | For whom |
|---|---|---|
| 01 | [Bitcoin and Ordinals without the hype](docs/01-bitcoin-and-ordinals-without-the-hype.md) | If you have never used Bitcoin |
| 02 | [How a book is stored in Bitcoin](docs/02-how-a-book-is-stored-in-bitcoin.md) | Anyone who wants to understand the mechanism |
| 03 | [Inscribe without code (15 min)](docs/03-inscribe-without-code.md) | No terminal, just a wallet and a website |
| 04 | [Inscribe with your own node (`ord`)](docs/04-inscribe-with-your-own-node.md) | If you want to do it without intermediaries |
| 05 | [Big books: split, compress and link](docs/05-big-books.md) | Any book over 390 kB |
| 06 | [AI agents: how an agent does it](docs/06-ai-agents.md) | Bots, scripts, automation |
| 07 | [Finding and exploring inscriptions](docs/07-finding-and-exploring.md) | Search, read and download |
| 08 | [Immutability and censorship, without fairy tales](docs/08-immutability-and-censorship.md) | What Bitcoin protects and what it does not |
| 09 | [Costs and planning](docs/09-costs.md) | What it really costs |
| 10 | [Legal and ethics](docs/10-legal-and-ethics.md) | Read this before inscribing |
| 11 | [Glossary](docs/11-glossary.md) | Every strange word |
| 12 | [FAQ](docs/12-faq.md) | Specific doubts |

Tools included:

| File | What it does |
|---|---|
| [`scripts/prepare_book.py`](scripts/prepare_book.py) | Splits a book into pieces under 390 kB and generates the manifest and the commands |
| [`scripts/inscribe.sh`](scripts/inscribe.sh) | Inscribes with `ord` showing the cost **before** spending (it has a simulation mode) |
| [`scripts/verify.py`](scripts/verify.py) | Reads an inscription, verifies its hash and downloads the content |
| [`scripts/reader.html`](scripts/reader.html) | Web reader to browse an inscribed book chapter by chapter |
| [`templates/agent-prompt.md`](templates/agent-prompt.md) | System prompt for an agent that inscribes books |
| [`examples/`](examples/) | Real output of the script on the Bitcoin whitepaper, so you can see the format |

All four scripts are tested: `prepare_book.py` on a real PDF, an EPUB and Markdown;
`inscribe.sh` in simulation mode (no node, computing the cost and refusing to inscribe what does not fit);
`verify.py` and `reader.html` against a simulated `ord` server, with `sha256` verification.

---

## Three paths

### A. "I just want to inscribe something I wrote" → 15 minutes

1. Install a Bitcoin wallet that supports Taproot: **Xverse**, **UniSat** or **Leather**.
2. Buy a few euros of BTC and send it to the wallet.
3. Go to an inscription service (**Gamma**, **UniSat Inscribe** or **OrdinalsBot**) and upload your file.
4. Sign. Wait for a block. Save the **inscription ID** (`txidi0`).
5. Check it on [ordinals.com](https://ordinals.com).

Step by step: [docs/03](docs/03-inscribe-without-code.md).

### B. "I want to do it myself, with my own node" → a weekend

`bitcoind` + `ord` + 700 GB of disk. It is the only way to inscribe without trusting a third party, and to **read** inscriptions without depending on an explorer that can filter them. Details: [docs/04](docs/04-inscribe-with-your-own-node.md).

### C. "I want my agent to do it" → copy a prompt

Full instructions, with guardrails and mandatory verification: [docs/06](docs/06-ai-agents.md) and [`templates/agent-prompt.md`](templates/agent-prompt.md).

---

## What this repository does **not** promise

Being honest here is more useful than any slogan:

- **It is not free.** You pay a network fee (and block space). See [costs](docs/09-costs.md).
- **It is not infinite.** ~390 kB per inscription. A 2 MB EPUB is ~6 inscriptions plus an index.
- **It is not private.** Everything you inscribe is public, forever, with the date and the address that paid.
- **It is not an automatic backup.** Immutability protects the *history*; *availability* depends on somebody still keeping the chain and serving the content. See [docs/08](docs/08-immutability-and-censorship.md).
- **It is not a licence.** Inscribing does not give you rights over a work, and it does not erase the ones its author holds. See [docs/10](docs/10-legal-and-ethics.md).

---

## Golden rule

> Inscribe what you can defend in public: what you wrote, what is in the public domain, or what you have permission to publish.
> Everything else is a legal problem with a birth date stamped into a block.

---

## Contributing

Things are missing and doubts are plenty. If you found a technical error, an outdated cost or an explorer that no longer exists, open an issue or a PR. Read [CONTRIBUTING.md](CONTRIBUTING.md) and [CHANGELOG.md](CHANGELOG.md).

## Licence

Code: [MIT](LICENSE). Texts: [CC0 1.0](LICENSE-TEXTOS) (public domain — fittingly ironic).
