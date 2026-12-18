# 04 · Inscribing with your own node (`ord`)

This is the path with no intermediaries: nobody sees your file before Bitcoin does, nobody can filter out your inscription, and you can **read** the chain without depending on an explorer.

**Real cost of entry:** ~700 GB of disk, a decent connection for the initial sync (2–4 days), and a willingness to use a terminal.

---

## 1 · Requirements

| Component | Minimum version | Note |
|---|---|---|
| Bitcoin Core | 28 or later | `ord` needs `txindex` |
| `ord` | latest release | [github.com/ordinals/ord/releases](https://github.com/ordinals/ord/releases) |
| Disk | ~700 GB free | Blocks keep growing; leave some margin |
| RAM | 4 GB+ | 8 GB is comfortable |

Official documentation (also in Spanish): [docs.ordinals.com/es/guides/wallet.html](https://docs.ordinals.com/es/guides/wallet.html)

---

## 2 · Install and configure Bitcoin Core

```bash
# 1) Install Bitcoin Core from bitcoincore.org (do NOT use bitcoin-qt)
bitcoind --version

# 2) Enable the transaction index in ~/.bitcoin/bitcoin.conf
echo "txindex=1" >> ~/.bitcoin/bitcoin.conf

# 3) Start the node and leave it running
bitcoind -txindex

# 4) Check that it is syncing
bitcoin-cli getblockcount
bitcoin-cli getindexinfo     # txindex should say "synced": true
```

Compare `getblockcount` with [mempool.space](https://mempool.space) until they match.

**Typical errors:**

| Symptom | Cause | Fix |
|---|---|---|
| `Could not connect to the server` | `bitcoind` is not running | start it |
| `Could not locate RPC credentials` | the `.cookie` is missing | `--cookie-file=<datadir>/.cookie` |
| `Method not found` when listing wallets | `disablewallet=1` | remove it from `bitcoin.conf` |
| `getindexinfo` returns `{}` | `txindex` is missing | add `txindex=1` and restart |
| `ord` makes no progress | `maxuploadtarget` interfering | `whitebind=127.0.0.1:8333` |

> Use **cookie authentication**, not `rpcuser`/`rpcpassword`. `ord` does not accept a username and password.

---

## 3 · Install `ord`

```bash
curl --proto '=https' --tlsv1.2 -fsLS https://ordinals.com/install.sh | bash -s
ord --version
```

Or build from source:

```bash
git clone https://github.com/ordinals/ord.git && cd ord
cargo build --release
```

---

## 4 · Start the server and create the wallet

`ord` has no wallet of its own: it uses Bitcoin Core's wallet for the keys and its own server for the inscription index.

```bash
# Terminal 1
bitcoind -txindex

# Terminal 2
ord server            # inscription index; takes hours the first time
```

```bash
# Terminal 3
ord wallet create
# ⚠️ it prints your mnemonic: write it down on paper NOW
```

The wallet is called `ord` by default. You can use another one: `ord wallet --name books create`.

**Backup:**

```bash
ord wallet dump > descriptor.json   # CONTAINS PRIVATE KEYS: encrypt that file
```

Restore: `ord wallet restore --from mnemonic` or `cat descriptor.json | ord wallet restore --from descriptor`.

---

## 5 · Receive sats

```bash
ord wallet receive          # gives you a bc1p... address
ord wallet transactions     # see pending ones
ord wallet outputs          # see UTXOs (your inscriptions show up here)
ord wallet balance
```

Send BTC to that address from wherever you like. **Do not use the same wallet to "spend"**: inscribed sats must not go into a normal payment transaction.

---

## 6 · Inscribe a file

```bash
# 1) See the cost before spending (without signing anything)
ord wallet inscribe --fee-rate 5 --file book.md --dry-run

# 2) Inscribe for real
ord wallet inscribe --fee-rate 5 --file book.md
```

Typical output:

```json
{
  "commit": "9a1b...c3",
  "reveal": "b61b...35",
  "inscription": "b61b0172d95e266c18aea0c624db987e971a5d6d4ebc2aaed85da4642d635735i0",
  "fees": 14821
}
```

- `--fee-rate` is in **sat/vB**. Check it at [mempool.space/api/v1/fees/recommended](https://mempool.space/api/v1/fees/recommended).
- `--postage` controls the sats that stay tied to the inscribed sat (10,000 by default). Do not go below the dust minimum (~330).
- `--dry-run` calculates without broadcasting. **Always use it.**

Afterwards:

```bash
ord wallet inscriptions       # list with IDs and status
ord wallet transactions       # wait until the reveal has confirmations
```

---

## 7 · Things you can only do with `ord`

### Parent and child (for books split into chapters)

```bash
# the parent must already be inscribed and present in the wallet
ord wallet inscribe --fee-rate 5 --parent <PARENT_ID> --file 01-chapter.md
```

The relationship **cannot be added later**: either the chapter is born with a parent, or it never has one.

### Batch (many chapters in a single transaction)

```bash
ord wallet batch --fee-rate 5 --batch batch.yaml
```

`batch` packs several inscriptions into one reveal: it saves the fixed part of the fee when you inscribe a whole book. The file is **YAML** (not JSON), with this minimal shape:

```yaml
mode: separate-outputs        # one output per inscription
parents:
  - <PARENT_ID>               # optional: the whole batch hangs off the same book
postage: 12345                # sats tied to each inscription

inscriptions:
  - file: 01-preface.md
    metaprotocol: book
    metadata:
      title: "01 · Preface"
      author: "Anonymous"
  - file: 02-chapter-1.md
    metadata:
      title: "02 · Chapter 1"
  - file: 03-chapter-2.md
    metadata:
      title: "03 · Chapter 2"
```

This is the recommended route for a 20-chapter book. `scripts/prepare_book.py` generates this file already filled in.

### Send and receive inscriptions

```bash
ord wallet send --fee-rate 5 <DESTINATION_ADDRESS> <INSCRIPTION_ID>
ord wallet receive
```

### JSON server (to read without an explorer)

```bash
ord server --http-port 8080

curl -s -H "Accept: application/json" http://127.0.0.1:8080/inscription/<ID>
curl -s http://127.0.0.1:8080/content/<ID> -o chapter1.md
curl -s http://127.0.0.1:8080/r/children/<ID>
curl -s http://127.0.0.1:8080/r/blockheight
```

Useful endpoints: `/inscription/<id>`, `/content/<id>`, `/address/<addr>` (requires `--index-addresses`), `/block/<height|hash>`, `/sat/<n>`, `/tx/<txid>`, `/output/<outpoint>`, `/r/*` (recursive).

> ⚠️ **Security:** do not expose `ord server` to the internet. Several endpoints are denial-of-service vectors. If you need remote access, use a tunnel and authentication.

---

## 8 · Budget for a 200 kB inscription at 5 sat/vB

```
content              200,000 bytes  = 200,000 WU
reveal fee           200,000 / 4 × 5 ≈ 250,000 sats
commit fee           ~1,000 sats (small)
postage              10,000 sats (still yours, tied to the sat)
─────────────────────────────────────────────────────
net expense          ~251,000 sats  (~0.0025 BTC)
```

Use [`scripts/inscribe.sh`](../scripts/inscribe.sh) so you don't do this arithmetic by hand: it checks the live fee, calculates the cost, and only broadcasts if you confirm.

---

## 9 · Be careful with sats

- An inscribed sat that enters a transaction as an **input** can end up paying for fees. `ord` prevents this with sat control; a normal wallet does not.
- Never consolidate UTXOs containing inscriptions by hand with `bitcoin-cli`.
- If you are going to move a whole book (parent + 20 children), do it with `ord wallet send` one by one or with a script that respects the order.

Next: [big books →](05-big-books.md)
