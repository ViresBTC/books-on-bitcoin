# 09 · Costs and planning

Inscribing is neither expensive nor cheap: it is **predictable**. This is the full arithmetic, so nobody gets a surprise.

---

## 1 · The formula

```
cost_sats ≈ (file_bytes / 4) × fee_in_sat_vb
```

- `/4` = witness discount (1 byte of content = 1 weight unit; 4 WU = 1 vB).
- Add ~300–1.500 sats fixed for the commit and the reveal header.
- The **postage** (10.000 sats by default in `ord`) **is not spent**: it stays attached to the inscribed sat, it is still yours.

## 2 · Reference table

Reveal cost, not counting the commit (~1.000 sats):

| Book size | 1 sat/vB | 5 sat/vB | 20 sat/vB | 50 sat/vB |
|---|---|---|---|---|
| 50 kB (an essay) | 12.500 | 62.500 | 250.000 | 625.000 |
| 200 kB (novel as text) | 50.000 | 250.000 | 1.000.000 | 2.500.000 |
| 390 kB (the maximum) | 97.500 | 487.500 | 1.950.000 | 4.875.000 |

Figures in **sats**. To convert to your currency: `sats / 100.000.000 × BTC_price`.

Example: 200 kB at 5 sat/vB = 250.000 sats = **0,0025 BTC**.

> Fees change every hour. Check the real value before signing:
> `curl -s https://mempool.space/api/v1/fees/recommended`

## 3 · What moves the price

| Variable | Effect | How you control it |
|---|---|---|
| File size | linear | convert to text, compress |
| Network fee (sat/vB) | linear | pick the hour: weekends and early morning UTC tend to be cheaper |
| Number of inscriptions | fixed per inscription (~1.000 sats) | use `ord wallet batch` to group them |
| Format | indirect | a scanned PDF = 20× the cost of text |
| Postage | not an expense | leave it at 10.000 sats |

## 4 · Realistic comparison for a 300-page book

| Format | Weight | Inscriptions | Cost at 5 sat/vB |
|---|---|---|---|
| Markdown | 480 kB | 2 | ~600.000 sats |
| Compressed Markdown (brotli) | ~180 kB | 1 | ~225.000 sats |
| EPUB | 1,8 MB | 5 | ~2.250.000 sats |
| Text PDF | 3,2 MB | 9 | ~4.000.000 sats |
| Scanned PDF | 45 MB | 116 | ~56.000.000 sats |

The difference between the first row and the last is **almost 100×**. That is the whole argument for normalizing the text before inscribing.

## 5 · Buying strategy

1. **Look at the mempool** before deciding: [mempool.space](https://mempool.space).
2. **Don't chase the minimum.** A 1 sat/vB fee can take days and block your next step (children need the parent).
3. **Inscribe in batches.** If you have 20 chapters, do it in 2–3 sessions: if the network is expensive one day, you wait.
4. **Budget double** what you calculate: variable fees, a retry, a chapter that didn't fit.
5. **Don't consolidate UTXOs** with inscriptions to "save": you can lose them.

## 6 · Costs that are not network costs

| Item | Approximate cost |
|---|---|
| Running a full node | 700 GB of disk + electricity |
| Inscription service | the service's fee (5–15 %) on top of the network |
| Indexer API (Hiro, Ordiscan) | limited free plan, paid plans |
| Time | the most expensive resource: preparing a book well takes hours |

## 7 · Quick calculator

```bash
# estimated cost for a file, with the current fee
f=my-book.md
rate=$(curl -s https://mempool.space/api/v1/fees/recommended | python3 -c "import sys,json;print(json.load(sys.stdin)['halfHourFee'])")
bytes=$(du -b "$f" | cut -f1)
echo "file: $bytes bytes | fee: $rate sat/vB"
echo "reveal cost: $(( bytes / 4 * rate )) sats"
```

Or use [`scripts/inscribe.sh`](../scripts/inscribe.sh), which does this and refuses to continue if the file doesn't fit.

Next: [legal and ethics →](10-legal-and-ethics.md)
