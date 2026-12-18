# 07 · Finding and exploring inscriptions

There are two different questions, and it helps not to mix them up:

1. **"Where is this inscription I already know about?"** → by ID. This always works.
2. **"What books are inscribed?"** → by search. This depends on an indexer, and indexers filter.

---

## 1 · By ID (the part that never fails)

The ID has the form `txidi0`. With it, any explorer or any node will give you the content:

```
https://ordinals.com/inscription/<ID>
https://ordinals.com/content/<ID>          ← the raw file
https://ordiscan.com/inscription/<ID>
```

On your own node:

```bash
curl -s http://127.0.0.1:80/content/<ID> -o book.md
curl -s -H "Accept: application/json" http://127.0.0.1:80/inscription/<ID> | jq
```

The `content_type`, `content_length` and `genesis_fee` fields in the JSON tell you what it is, how much it weighs and how much it cost to inscribe.

---

## 2 · Web explorers

| Explorer | Good for | Note |
|---|---|---|
| **[ordinals.com](https://ordinals.com)** | Canonical reference, renders HTML/SVG/PDF | It is the official `ord server`; it passes the anti-bot check in a normal browser, not in `curl` |
| **[Ordiscan](https://ordiscan.com)** | Filters by content type, API | Commercial, with a free plan |
| **[Gamma](https://ordinals.gamma.io)** | Inscribing + exploring collections | Commercial; today `gamma.io/ordinals` redirects to the creation page |
| **[Best in Slot](https://bestinslot.xyz)** | Exploring collections and BRC-20 | Commercial |
| **[Magic Eden](https://magiceden.io/ordinals)** | Secondary market | Commercial |
| **[Hiro Ordinals API](https://docs.hiro.so/ordinals)** | Technical data over HTTP | The API is still alive at `api.hiro.so`; the old *explorer* is no longer Ordinals' |
| **Your `ord server`** | Nothing is filtered, nothing goes down | Requires a synced node |

> **Directories die.** `ord.io` returned 404 on our last check (December 2026) and Hiro's explorer became the Stacks one. This is not a criticism: it is this repository's argument. An explorer is a website; an inscription is data on the chain. Always link the **ID**, not the explorer.

> **Uncomfortable reality:** every explorer is a *private indexer*. They see the same chain, but they decide what they show. An explorer can hide an inscription (for DMCA, for its own policy or by mistake) without the inscription ceasing to exist. If you care that your book is always visible, **run your own node** and publish the IDs wherever you can.

---

## 3 · Searching by content (the hard part)

Bitcoin has no search engine. There is no queryable on-chain "title" or "author" field: there are bytes and CBOR fields. To find "books" someone has to have built an index. Options:

**a) Filter by MIME type** (Hiro API, with a key):

```bash
curl -s -H "x-api-key: $HIRO_API_KEY" \
  "https://api.hiro.so/ordinals/v1/inscriptions?mime_type=application/pdf&limit=60"
```

Swap in `text/markdown`, `application/epub+zip`, `text/html`.

**b) By `metaprotocol`.** If books use a common tag (`book`, `libro`, `alexandria`), an indexer can group them. **Nothing obliges anyone to respect it** — it is a social convention, not a protocol rule. In this repo we use `book`.

**c) By `parent`.** The most reliable way to find a complete book: you find the parent (cover) and ask for its children.

```bash
curl -s http://127.0.0.1:80/r/children/<PARENT_ID>
```

**d) By address.** All the inscriptions in a wallet:

```bash
curl -s -H "Accept: application/json" http://127.0.0.1:80/address/<ADDRESS>
# requires ord server --index-addresses
```

**e) Thematic directories** built by humans: repos like this one, "books on bitcoin" lists, collections on Gamma. They are the equivalent of a library with a hand-made catalogue, and for that very reason they are fragile.

---

## 4 · Reading a book split into pieces

With the parent ID:

```bash
# 1) how many children does it have?
curl -s http://127.0.0.1:80/r/children/<PARENT_ID> | jq -r '.ids[]'

# 2) download them in order
i=1
for id in $(curl -s http://127.0.0.1:80/r/children/<PARENT_ID> | jq -r '.ids[]'); do
  curl -s "http://127.0.0.1:80/content/$id" -o "$(printf '%02d' $i)-chapter.md"
  i=$((i+1))
done
```

Or open [`scripts/reader.html`](../scripts/reader.html) pointing at your `ord` server and paste the parent ID.

> The order of `/r/children` is creation order (the order of the parent inscription's array), not title order. If order matters, store it in the manifest: `order: 1..N`.

---

## 5 · Verifying that what you read is what was inscribed

```bash
curl -s http://127.0.0.1:80/content/<ID> -o downloaded.md
sha256sum downloaded.md
# compare with the sha256 in the manifest
```

With the included script:

```bash
python3 scripts/verify.py <ID> --server http://127.0.0.1:80 --expect cap01.md
```

If the hashes match, you have the cryptographic guarantee that the file was not altered along the way. That is the whole magic: you don't trust the explorer, you trust the hash.

---

## 6 · What to do when an inscription "disappears"

It is almost always one of these five things:

| Symptom | Real cause | Fix |
|---|---|---|
| The explorer gives 404 | the indexer doesn't have it (still syncing, or it filtered it) | try another explorer or your node |
| The content doesn't render | exotic MIME type or sandbox | download the raw file with `/content/<id>` |
| The image/HTML looks broken | reference to external resources | it's a flaw in the inscription, not in Bitcoin |
| Nobody finds it by searching | there is no index for that content | spread the ID; an ID is a link |
| "My wallet doesn't show it" | wallet without Ordinals support | use `ord wallet inscriptions` |

None of those five means the bytes have been erased. It means **the reading layer failed**, which is a different problem (and a fixable one).

Next: [immutability and censorship →](08-immutability-and-censorship.md)
