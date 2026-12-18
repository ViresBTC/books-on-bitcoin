# 12 · Frequently asked questions

**How much does it cost to inscribe a book?**
It depends on the size and on the network fee. At 5 sat/vB: 200 kB ≈ 250,000 sats (~0.0025 BTC). A 300-page book in Markdown fits in 1–2 inscriptions. See [09](09-costs.md).

**Can I inscribe a 10 MB PDF?**
Not in a single inscription: the ceiling is ~390 kB. You have to split it up or convert it to text. See [05](05-big-books.md).

**Can it be deleted later?**
No. Never. Not by you, not by the author, not by a judge. See [08](08-immutability-and-censorship.md).

**What if I get a word wrong?**
You inscribe a corrected version and say so in the metadata. The typo stays in the history; it is the price of immutability.

**Do I need to buy a whole bitcoin?**
No. You need sats: a few thousand for a small inscription.

**Can I use the exchange where I buy BTC?**
To *buy*, yes. To *inscribe*, no: you need a self-custody wallet with Taproot support (Xverse, UniSat, Leather) or `ord`.

**Do I lose the inscription if I sell the sat?**
No. The content stays on the chain. What you transfer is the "possession" of the inscribed sat, not the file.

**What if I lose the wallet?**
The inscription still exists and is still readable by ID. You lose the ability to move it, not the content.

**Can I inscribe the same book twice?**
Yes, there is no deduplication. It is money thrown away, but possible.

**Can explorers hide my inscription?**
Yes, and they do. That is why we recommend running your own node. See [08](08-immutability-and-censorship.md).

**Is this an NFT?**
Technically, an inscription is what the industry calls an NFT on Bitcoin: a unique digital artifact tied to a sat. For a book, it is more useful to think of it as "permanent publication".

**Is Bitcoin filling up with junk because of this?**
It is a legitimate criticism. It takes up block space that others would want for payments. The practical answer: inscribe little and well, in text, without duplicates.

**Can I inscribe a copyrighted book?**
Legally, in most countries no, unless you have permission or it is public domain. The fact that it is technically possible does not make it legal. See [10](10-legal-and-ethics.md).

**Can I inscribe personal data?**
No. Never. It stays there forever and there is no way to delete it (GDPR included).

**Does it work as a backup of my library?**
As an **anchor of verifiability**, yes: the hash proves that a file has not changed. As storage, no: it is expensive and availability depends on nodes. Combine it with off-chain copies.

**How do I find books that are already inscribed?**
By ID always; by search, only if some indexer has cataloged them. See [07](07-finding-and-exploring.md).

**Can I inscribe an audiobook?**
Technically yes (audio in chunks), economically absurd: hundreds of MB = millions of sats.

**Does it work on testnet so I can practice?**
Yes, and you should. `ord` supports `--chain testnet` / `signet` and there are explorers at `testnet.ordinals.com` and `signet.ordinals.com`. Practice there before spending real sats.

**What happens if the fee goes up after I inscribe?**
Nothing. It is already paid and confirmed. If it goes up *before* confirmation, your reveal may take longer; you can use RBF or wait.

**How long does it take?**
Commit and reveal usually confirm in 1–3 blocks (10–30 min) with an average fee. With a minimum fee, hours or days.

**Do I need my own node to inscribe?**
No: there are services. But you do need one if you want total independence and unfiltered reading.

**Can I set a price or sell my inscribed book?**
Yes, on ordinal marketplaces. But the content is public: anyone can read it without buying it. Selling possession of the sat is not the same as selling access.

**What about translations?**
A translation is a derivative work with its own rights. A public domain work can have a protected translation.

**How do I cite an inscription in an academic paper?**
`Author (year). Title. Inscription <ID>. Bitcoin. https://ordinals.com/inscription/<ID>`. Include the `sha256` if you are citing the file.
