# 06 · AI agents: how an agent inscribes a book

An agent can do this end to end: read a manuscript, split it up, calculate costs, inscribe, verify and publish the index. What it **cannot** do is decide for you whether you have the right to publish something, or sign without a human authorizing it.

This document is the operational specification. The ready-to-copy prompt is in [`templates/agent-prompt.md`](../templates/agent-prompt.md).

---

## 1 · The three routes for an agent

| Route | When | Risk |
|---|---|---|
| **Local `ord` CLI** | You have a node + wallet | None external; requires infrastructure |
| **A service API** (OrdinalsBot) | No node, you want to automate | You entrust the file to the service |
| **Building the transactions yourself** (libraries) | Very specific cases | Easy to make a mistake and lose sats |

For almost everything, route 1. If the agent runs on a machine with no node, route 2 with a human approving the payment.

---

## 2 · Canonical flow (seven steps)

```
1. INSPECT    → type, size, hash, declared license
2. NORMALIZE  → text/markdown, no external resources
3. SPLIT      → chapters < 380 kB + manifest with sha256
4. QUOTE      → current fee × size; show it to the human
5. APPROVE    → the human confirms amount and destination (never automatic)
6. INSCRIBE   → parent first, then children; save every ID
7. VERIFY     → read back from the chain and compare sha256
```

Step 5 is not bureaucracy: it is the difference between a useful agent and an agent that spends 0.02 BTC on a draft.

---

## 3 · Hard rules (non-negotiable)

1. **Never inscribe third-party content without explicit permission.** If the file was not written by the user and is not in the public domain with proof, the agent stops and asks.
2. **Never sign or broadcast without human approval of the exact cost.** First `--dry-run`, show sats and the equivalent, wait for "yes".
3. **Never print or log the seed, the descriptor or the `.cookie`.** If the agent needs to sign, it signs with the wallet, not with the log.
4. **Never inscribe anything > 390,000 bytes.** Reject it and propose splitting.
5. **Never use an exchange wallet.** Check that the address starts with `bc1p`.
6. **Always save the ID** in a persistent file (`inscriptions.jsonl`) with date, size, hash and txid.
7. **Always verify** by re-reading the content from the chain. A "200 OK" from the service proves nothing.
8. **Never retry blindly** if the reveal doesn't confirm: check the mempool first. Two identical inscriptions are money lost (and they are possible: there is no deduplication).

---

## 4 · Commands the agent is going to use

```bash
# inspection
file book.epub; du -b book.epub; sha256sum book.epub

# quote without spending (mempool.space requires no key)
curl -s https://mempool.space/api/v1/fees/recommended

# preparation
python3 scripts/prepare_book.py book.epub --outdir ./inscribe

# simulation of the inscription
ord wallet inscribe --fee-rate 5 --file ./inscribe/00-cover.html --dry-run

# real inscription
ord wallet inscribe --fee-rate 5 --file ./inscribe/00-cover.html

# batch (chapters with the same parent)
ord wallet batch --fee-rate 5 --batch ./inscribe/batch.yaml

# verification
python3 scripts/verify.py <INSCRIPTION_ID> --server http://127.0.0.1:80 \
  --expect ./inscribe/01-preface.md
```

---

## 5 · Programmatic reading (without your own node)

Two public APIs cover almost everything. **Both require a key today**; without a key they return `Missing Authentication Token` (Hiro) or `401` (Ordiscan).

| API | Base | What for |
|---|---|---|
| **Hiro Ordinals API** | `https://api.hiro.so/ordinals/v1` | Listings, filters by `mime_type`, number, block, address |
| **Ordiscan** | `https://api.ordiscan.com/v1` | Inscription detail, content, activity |

Hiro example (with key):

```bash
curl -s -H "x-api-key: $HIRO_API_KEY" \
  "https://api.hiro.so/ordinals/v1/inscriptions?mime_type=application/pdf&limit=5"
```

Ordiscan example (with key):

```bash
curl -s -H "Authorization: Bearer $ORDISCAN_API_KEY" \
  "https://api.ordiscan.com/v1/inscription/<ID>"
```

If the agent runs alongside a node, **prefer `ord server`**: it is free, has no quotas and cannot filter results away from you.

```bash
curl -s -H "Accept: application/json" http://127.0.0.1:80/inscription/<ID>
curl -s http://127.0.0.1:80/content/<ID> -o ch.md
curl -s http://127.0.0.1:80/r/children/<ID>
```

---

## 6 · Record of what was inscribed (mandatory)

The agent must keep an append-only file:

```jsonl
{"date":"2026-12-18T11:20:00Z","id":"b61b...i0","file":"00-cover.html","bytes":5120,"sha256":"…","parent":null,"fee_rate":5,"txid_commit":"9a1b…","txid_reveal":"b61b…"}
{"date":"2026-12-18T11:41:00Z","id":"77c5...i0","file":"01-preface.md","bytes":12043,"sha256":"…","parent":"b61b...i0","fee_rate":5}
```

Without this file, an agent that inscribes 40 chapters leaves 40 IDs that nobody will be able to associate with their book again. The `parent` helps, but the record is the source of truth.

---

## 7 · Mistakes agents make (seen in practice)

| Mistake | Why it happens | Antidote |
|---|---|---|
| Inscribing a 2 MB file and failing | it didn't check the weight | validate `size <= 380000` before anything |
| Inscribing 30 chapters with no parent | it forgot to pass `--parent` | the manifest carries the parent ID as a mandatory field |
| Reporting "inscribed" when it was only broadcast | it confused the mempool with a block | require ≥1 confirmation before saying "inscribed" |
| Retrying the reveal and paying twice | it didn't look at `ord wallet transactions` | check the status before retrying |
| Breaking the HTML with external fonts | it didn't understand the sandbox | validate that there is no `http://` or `https://` in the HTML |
| Spending the inscription as a fee | wallet without sat control | use only `ord`/Xverse/UniSat/Leather |

---

## 8 · Minimal prompt (summary)

```
You are an assistant that inscribes books on Bitcoin with Ordinals.
Before inscribing: validate size (<380 kB), MIME type, license and hash.
If the file isn't the user's or isn't public domain, stop and ask.
Quote with mempool.space, show the cost in sats, wait for explicit approval.
Inscribe the parent first; the children with --parent. Save each ID in inscriptions.jsonl.
Verify by re-reading the content from the chain and comparing sha256.
Never print seeds, descriptors or cookies. Never use exchange wallets.
```

Full version, with checklist and examples: [`templates/agent-prompt.md`](../templates/agent-prompt.md).

Next: [finding and exploring →](07-finding-and-exploring.md)
