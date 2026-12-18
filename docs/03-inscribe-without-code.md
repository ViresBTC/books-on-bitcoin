# 03 · Inscribe without code (about 15 minutes)

The path for anyone who does not want to install a node or touch a terminal. You use a wallet + a website that does the technical work.

**What you need:** a wallet compatible with Taproot, a few euros' worth of BTC and a file under 390 kB.

---

## Step 0 · Prepare the file (5 minutes that save money)

1. **Check how big it is.** Right click → properties. If it is megabytes, read [05 · big books](05-big-books.md) first.
2. **Convert to text whenever you can.** A 2 MB PDF is often an 80 kB `.md`. Ten times cheaper, and readable on any device 50 years from now.
3. **Compress if it is binary:** `gzip -9 book.pdf` and declare `content_encoding: gzip`. A PDF that is already compressed does not shrink much; an EPUB or a TXT does.
4. **Put the title inside the file.** Not in the file name: names are not inscribed. The first line of the document must say what it is, who wrote it and under what license.
5. **Calculate the cost before you get excited:** see [09](09-costs.md). At 5 sat/vB, 200 kB is ~250,000 sats.

---

## Step 1 · Install a wallet that understands ordinals

Any of these three works. All three are self-custody (the keys are yours).

| Wallet | Platform | Why choose it |
|---|---|---|
| **Xverse** | iOS, Android, extension | The simplest to start with; it separates "ordinals" from "BTC" so you do not spend them by mistake |
| **UniSat** | Extension, mobile | It bundles inscribing and the marketplace in the same app |
| **Leather** | Extension | Good for anyone who already has a hardware wallet |

> ⚠️ **Do not use an exchange wallet** (Binance, Coinbase, etc.) for this. You do not control the keys and they do not do sat control: you can lose the inscription.

**Write the seed phrase on paper.** Not in a photo, not in a chat, not in a note on your phone. If you lose it, you lose access (although the inscription will still exist on the chain — that is the good and the cruel part of Bitcoin).

---

## Step 2 · Load sats

1. Buy BTC on whatever exchange you already use.
2. Withdraw to your wallet's **Taproot** address (`bc1p...`).
3. Amount: **the estimated cost × 2**. There is always a second fee (commit + reveal) and fees move.
4. Wait for the confirmation (10–60 min).

Tip: check [mempool.space](https://mempool.space) first. If the mempool is empty, your fee goes three times as far.

---

## Step 3 · Choose an inscription service

| Service | How it works | Ideal for |
|---|---|---|
| **Gamma.io** | You upload the file, choose the fee, sign in the wallet | Beginners, images and text |
| **UniSat Inscribe** | The "Inscribe" tab inside unisat.io | You already have UniSat |
| **OrdinalsBot** | Web or API; pay onchain or with Lightning | Anyone who wants to automate later |
| **ord** (your node) | Terminal | Anyone who does not want to trust anybody ([04](04-inscribe-with-your-own-node.md)) |

**Important warning about services:** when you use a service, the content goes through their server before it reaches the chain. Some of them modify the file (recompress images, "normalize" PDFs). If the exact byte matters to you (for instance, so the `sha256` matches), verify the final file **before paying** and compare hashes:

```bash
sha256sum my-book.pdf
```

---

## Step 4 · Inscribe

The flow is practically identical across all three:

1. Connect the wallet (choose the account with the sats).
2. Upload the file.
3. Select the **content type** (usually detected automatically; if not, pick `application/pdf`, `text/markdown`, etc.).
4. Choose the **fee**: `economy` can take days; `medium` usually confirms within hours.
5. Review the summary: **size, total fee, destination address**. This is the last moment to cancel.
6. Sign **two** transactions (commit and reveal) — some services bundle them into a single signature.
7. Wait. The commit confirms first; the reveal after that.

---

## Step 5 · Save and verify

When it is done, the service gives you an **inscription ID** that looks like this:

```
b61b0172d95e266c18aea0c624db987e971a5d6d4ebc2aaed85da4642d635735i0
```

Do three things **in this order**:

1. **Copy it** into your README, your manifest and onto paper.
2. **Open it** at [ordinals.com/inscription/&lt;ID&gt;](https://ordinals.com) and at [Ordiscan](https://ordiscan.com). It must show your content, not a 404.
3. **Download the content from the chain** and compare the hash with your original file:

```bash
curl -sL "https://ordinals.com/content/<ID>" -o downloaded.pdf
sha256sum downloaded.pdf my-book.pdf   # they must match
```

If the hashes do not match, the service altered your file. It is already inscribed (it cannot be undone), but at least you will know.

> In some browsers `ordinals.com` sits behind anti-bot protection and `curl` gets an HTML challenge page. If that happens to you, download from the browser or use your own `ord server` ([04](04-inscribe-with-your-own-node.md)).

---

## Final checklist

- [ ] The file is under 380 kB
- [ ] The title, author and license are **inside** the file
- [ ] I have the seed on paper
- [ ] The wallet is self-custody and supports Taproot
- [ ] I verified the size and the fee before signing
- [ ] I saved the ID in two places
- [ ] I opened the inscription in an explorer and downloaded the content
- [ ] The downloaded `sha256` matches the original
- [ ] I have the right to publish that content ([10](10-legal-and-ethics.md))

Next: [do it with your own node →](04-inscribe-with-your-own-node.md)
