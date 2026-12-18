# 02 · How a book is stored in Bitcoin, byte by byte

This document is the "how it works inside". If you just want to inscribe, skip to [03](03-inscribe-without-code.md). If you are going to write code or explain it to an agent, this is what it needs to know.

## 1. The envelope

The content goes inside a Taproot script in a construction that **is never executed**:

```
OP_FALSE
OP_IF
  OP_PUSH "ord"                       ← marker: this is an inscription
  OP_PUSH 1                           ← field 1 = content_type
  OP_PUSH "text/plain;charset=utf-8"  ← MIME type
  OP_PUSH 0                           ← field 0 = the body starts
  OP_PUSH "Hello, world"              ← content
OP_ENDIF
```

- `OP_FALSE OP_IF` = "if false, then..." → the block is never executed. Nodes skip it, but **the bytes stay on the chain forever**.
- A data push **cannot exceed 520 bytes**, so a large file is split into many consecutive pushes. That is transparent: `ord` does it on its own.
- The first pushes are **fields** (tag + value). The empty push separates fields from the body.

Fields that exist today (the ones that matter for books):

| Tag | Field | What it is for in a book |
|---|---|---|
| `1` | `content_type` | `application/pdf`, `text/html`… |
| `3` | `parent` | say "this chapter belongs to this book" |
| `5` | `metadata` | CBOR with extra data (author, ISBN, year) |
| `7` | `metaprotocol` | your own tag, e.g. `book` |
| `9` | `content_encoding` | `br` or `gzip` if you compressed it |
| `11` | `delegate` | reuse the content of another inscription |
| `17` | `properties` | CBOR properties (name, attributes) |

## 2. Real limits (the numbers that rule)

| Limit | Value | Consequence |
|---|---|---|
| Maximum weight of a standard transaction | 400,000 WU | Bitcoin Core does not relay anything bigger |
| 1 byte of content | 1 WU | ~390 kB of content per inscription is the safe ceiling |
| Maximum block weight | 4,000,000 WU | ~10 max-size inscriptions per block, shared with everything else |
| Individual push | 520 bytes | irrelevant to you, `ord` handles it |
| Dust on the reveal output | ~330 sats (in practice 546–10,000 are used) | that "postage" stays tied to the sat |

Rule of thumb: **aim for ≤ 380,000 bytes of content per inscription** and leave room for the header, the signature and the script.

## 3. What happens with a 3 MB book

It does not fit. You have three real strategies (details in [05](05-big-books.md)):

**a) Reduce.** A scanned 3 MB PDF can be 120 kB of plain text. Converting to Markdown/HTML is the biggest optimization there is: 10× to 50× fewer bytes, and on top of that it stays readable forever.

**b) Split with parent/child.** You inscribe a parent "book" (cover + table of contents + metadata) and N child chapters with `--parent <PARENT_ID>`. The relationship is recorded: anyone can rebuild the whole book and know that the chapters belong to that book and not another one.

**c) Delegate / compose.** With the `delegate` field (tag 11) an inscription can "point" to the content of another one, and with **recursion** an inscribed HTML can read the content of other inscriptions at read time (`/content/<ID>`). That is how you build a reader that does not duplicate data.

## 4. Recursion: the trick that makes a big book possible

HTML and SVG inscriptions are **isolated** (sandboxed): they cannot load anything from outside the chain. That is what makes them immutable — they do not depend on a CDN that can disappear.

The exception is the **recursive endpoints**, an allowlist that can read on-chain data:

```
/content/<INSCRIPTION_ID>   ← the content of another inscription
/r/blockheight              ← current height
/r/blockhash/<height>       ← block hash
/r/metadata/<id>            ← metadata
/r/children/<id>            ← children of an inscription
```

With that, your "cover" can be a 4 kB HTML that does:

```html
<h1>My book</h1>
<ol id="cap"></ol>
<script>
  // asks the ord server for the list of children and renders them
  fetch('/r/children/' + location.pathname.split('/').pop())
    .then(r => r.json())
    .then(d => d.ids.forEach(id => {
      const li = document.createElement('li');
      li.innerHTML = `<a href="/content/${id}">${id.slice(0,8)}…</a>`;
      document.getElementById('cap').appendChild(li);
    }));
</script>
```

The whole book is N independent inscriptions + 1 index that lists them. If the index is lost, the chapters are still there (and they still carry `parent`).

## 5. A manifest, so the book can be rebuilt

Always keep a file like this next to the book (and, if you can, inscribe it too):

```json
{
  "title": "My book",
  "author": "Anonymous",
  "year": 2026,
  "license": "CC0-1.0",
  "language": "en",
  "parent": "txid...i0",
  "chapters": [
    { "order": 1, "id": "txid...i0", "file": "01-intro.md", "sha256": "…", "bytes": 12043 },
    { "order": 2, "id": "txid...i0", "file": "02-middle.md", "sha256": "…", "bytes": 18902 }
  ]
}
```

The `sha256` of each file is what lets you verify, years later, that what you are reading is exactly what was inscribed. Without a hash, a manifest is just a list of good intentions.

## 6. What is NOT stored

- **Nothing from outside the chain.** If your HTML loads a font from Google Fonts, it will not load inside the sandbox. Inscribe the font or use system fonts.
- **Nothing private.** There is no encryption by default; if you inscribe an encrypted file, the key is not in there (and if you inscribe it, it is no longer secret).
- **Nothing editable.** There is no "update". There is inscribing a version 2 and saying so in the metadata.

Next: [inscribe without code →](03-inscribe-without-code.md)
