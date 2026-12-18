# 01 · Bitcoin and Ordinals without the hype

If you already know what a UTXO is, skip to [02](02-how-a-book-is-stored-in-bitcoin.md).

## Bitcoin in four sentences

1. **It's a public ledger.** Thousands of computers (nodes) keep the same list of transactions and agree on the order.
2. **Nobody is in charge.** There is no central server, no CEO, no "delete account" button. To change a line from the past you would have to rewrite every following block across most of the network, and that has never happened.
3. **You pay for space.** Each block has ~1.8 MB of usable space every ~10 minutes. Whoever wants in bids with a **fee**.
4. **Each bitcoin is divided into 100,000,000 satoshis ("sats").** A sat is the atomic unit: half a sat does not exist.

That last point is the doorway to Ordinals.

## What an inscription is (in one sentence)

> An inscription is **a file written inside the space of a Bitcoin transaction, tied to a specific sat**.

It is not an NFT on a separate chain. There is no token, no sidechain, no smart contract. It is bytes inside a normal Bitcoin transaction that also follows Bitcoin's normal rules.

## Why the content fits in a transaction

Since 2021 (the **Taproot** upgrade, BIP 341/342), Bitcoin has a place where arbitrary data can go: the **witness** (a transaction's "witness" field, where the signatures live).

Two details make this viable:

- **The witness is never executed.** You can put anything into an `OP_FALSE OP_IF ... OP_ENDIF` branch — an "envelope" the script never evaluates. Old nodes accept it without knowing what it is.
- **Witness discount.** A byte in the witness costs **1 weight unit** (WU); a byte in the rest of the transaction costs 4. That is why storing data there is ~4 times cheaper than in a normal output.

From that comes the formula you will use all the time:

```
approximate_cost_in_sats = (file_size_in_bytes / 4) × fee_in_sat_vB
```

## The two transactions: commit and reveal

You cannot inscribe in a single transaction, because a Taproot *script spend* can only spend an output that already exists. That is why it takes two steps:

```
1) COMMIT  → creates a Taproot output that commits to (hashes) the script with your content
2) REVEAL  → spends that output and publishes the full content in the witness
```

Practical implications:

- You pay **two fees** (the reveal one is the big one).
- You need **both** of them to confirm; if the reveal gets stuck, your inscription does not exist yet.
- "Direct" inscription services optimize this, but the mental model is the same.

## What an "ordinal sat" is

Sats are numbered in the order they were mined: the first one in the genesis block is sat 0, the next one is 1, and so on. That order lets you track every sat through transactions (with "sat control" rules: which sat goes to which output).

An inscription is tied to the **first sat of the reveal's input**. That sat can later travel to another wallet, be sold, or be lost to a fee — but **the content stays on the chain**, even if the sat is no longer "in your possession". The inscription is not a file you own: it is a record that can no longer be undone.

## What you can inscribe

Any sequence of bytes with a declared MIME type:

| Type | Example | Good for a book |
|---|---|---|
| `text/plain;charset=utf-8` | `.txt` | Yes, the cheapest |
| `text/markdown` | `.md` | Yes |
| `text/html` | a formatted chapter | Yes, and it can link to others |
| `application/pdf` | `.pdf` | Yes, if it is small |
| `application/epub+zip` | `.epub` | Rarely fits in one go |
| `image/*`, `audio/*`, `video/*` | covers, audiobooks | Yes, with limits |

The `ord` explorer only shows types it knows how to render; other clients may show more. The important part: **the MIME type is stored inside the inscription**, so any future reader knows how to interpret it.

## The identifiers you will handle

| Thing | Format | Example |
|---|---|---|
| Inscription ID | `txid` + `i` + index | `b61b0172d95e266c18aea0c624db987e971a5d6d4ebc2aaed85da4642d635735i0` |
| Inscription number | integer, in order of creation | `12500000` |
| Transaction ID | 64 hex chars | `b61b0172...` |
| Outpoint | `txid:vout` | `b61b...:0` |

**The ID is the only thing you need, forever.** Save it in your project README, on a piece of paper, wherever. It is the content's permanent address.

## Beginner mistakes (the five that matter)

1. **Inscribing from a wallet that does not understand ordinals.** If you send an inscribed sat to a wallet that does not do sat control, you can accidentally spend it as a fee. Use Xverse, UniSat, Leather or `ord`.
2. **Inscribing a 3 MB PDF "to see what happens".** It does not fit. See [05](05-big-books.md).
3. **Inscribing at the minimum fee during congestion.** The reveal can take days. Check [mempool.space](https://mempool.space) first.
4. **Not saving the ID.** Without the ID, finding your inscription among 90 million is an archaeology exercise.
5. **Inscribing something that is not yours.** See [10](10-legal-and-ethics.md).

Next: [how a book is stored, byte by byte →](02-how-a-book-is-stored-in-bitcoin.md)
