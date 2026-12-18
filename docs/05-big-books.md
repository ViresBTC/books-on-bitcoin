# 05 · Big books: splitting, compressing and linking

A normal book **does not fit** in one inscription. This document is the one that turns "you can't" into "you can, like this".

---

## The problem, in numbers

| Format | Typical size | Does it fit in 390 kB? |
|---|---|---|
| Novel in `.txt` | 400–900 kB | Almost: 2–3 chunks |
| Novel in formatted `.md` | 500 kB–1.2 MB | 2–4 chunks |
| `.epub` | 1–5 MB | 3–15 chunks |
| Text PDF | 1–10 MB | 3–30 chunks |
| Scanned PDF | 10–200 MB | 30–500 chunks (bad idea) |
| Audiobook (MP3 64 kbps) | 100–300 MB | impossible / absurd |

The uncomfortable conclusion: **inscribing a scanned PDF on Bitcoin is throwing money away**. The good conclusion: **almost every book has a text version that does fit and is also more durable**.

### Real measurement (not an estimate)

We ran `scripts/prepare_book.py` on the Bitcoin whitepaper, which is a comfortable
PDF: 9 pages, selectable text, vector graphics.

```
original PDF   : 184,292 bytes
extracted text :  21,962 bytes   → 11.9% of the original (8.4× smaller)
```

A PDF is a **presentation** format (fonts, positions, images, page
structure). If what has to survive is the **text**, you pay one eighth. You can
repeat the measurement with your own book:

```bash
python3 scripts/prepare_book.py your-book.pdf --max-bytes 8000
```

The first line of output tells you the exact percentage. If your PDF drops below 20%,
inscribe the text: you will be buying 8 times more book for the same money.

---

## Strategy 1 · Reduce before inscribing (always first)

Order of preference, from best to worst:

1. **Markdown or plain text.** 10–50× smaller than the equivalent PDF. Readable in 100 years without special software.
2. **Single-column HTML**, with no external fonts or images. It adds structure (chapters, bold) and still weighs little.
3. **"Clean" PDF** (real text, not a scan), compressed with `qpdf --linearize --object-streams=generate`.
4. **Scanned PDF**: run it through OCR and keep the text; inscribe the text and, if anything, a sample of the images.

Useful commands:

```bash
# extract text from a PDF
pdftotext -layout book.pdf book.txt

# or from Python (pypdf), keeping page breaks
python3 -c "from pypdf import PdfReader; \
  [print(f'\n--- page {i+1} ---\n' + (p.extract_text() or '')) for i,p in enumerate(PdfReader('book.pdf').pages)]" > book.txt

# compress an EPUB/TXT to inscribe with content_encoding: gzip
gzip -9 -k book.txt          # book.txt.gz  (declare content_encoding: gzip)

# or let ord compress it for you (uses brotli, content_encoding: br)
ord wallet inscribe --fee-rate 5 --compress --file book.txt

# compress a PDF without losing quality
qpdf --linearize --object-streams=generate --compress-streams=y book.pdf book-min.pdf
```

> If you compress, **declare `content_encoding`**: `ord wallet inscribe --compress` does it for you and marks `br`; if you compress by hand with `gzip`, the service or the field must say `gzip`. Without that piece of data, whoever opens it will see garbage.

---

## Strategy 2 · Split with parent and child

The standard pattern for books:

```
PARENT   cover.html  (index, author, license, manifesto)   ~5-20 kB
 ├─ CHILD 01-preface.md
 ├─ CHILD 02-chapter-1.md
 ├─ CHILD 03-chapter-2.md
 └─ ...
```

Why it works:

- Each child carries the `parent` field → **verifiable provenance**. Nobody can claim a chapter belongs to another book.
- They can be inscribed on different days, with different fees, depending on network price.
- If one chapter fails, the rest stays alive.
- Explorers show the collection as a tree (`/r/children/<id>`).

```bash
# 1) prepare the chunks (script included)
python3 scripts/prepare_book.py my-book.epub --outdir ./inscribe

# 2) inscribe the parent
ord wallet inscribe --fee-rate 4 --file ./inscribe/00-cover.html
#    → note the ID it returns

# 3) inscribe each child with that parent
for f in ./inscribe/0[1-9]-*.md ./inscribe/1*-*.md; do
  ord wallet inscribe --fee-rate 4 --parent <PARENT_ID> --file "$f"
done
```

The `prepare_book.py` script also generates a `manifest.json` with the `sha256` of each chunk and a `commands.sh` already written in the correct order.

---

## Strategy 3 · Recursive index (a real reader)

A 5 kB HTML file can read the chapters from the chain without duplicating them:

```html
<!doctype html>
<meta charset="utf-8">
<title>My book</title>
<h1>My book</h1>
<p>Author · CC0 License · 2026</p>
<nav id="toc">loading index…</nav>
<article id="text"></article>
<script>
const id = location.pathname.split('/').pop();
fetch(`/r/children/${id}`).then(r => r.json()).then(({ids}) => {
  const toc = document.getElementById('toc');
  ids.forEach((child, n) => {
    const a = document.createElement('a');
    a.href = '#';
    a.textContent = `Chapter ${n + 1}`;
    a.onclick = e => { e.preventDefault(); read(child); };
    toc.appendChild(a); toc.appendChild(document.createElement('br'));
  });
  if (ids[0]) read(ids[0]);
});
function read(cid) {
  fetch(`/content/${cid}`).then(r => r.text())
    .then(t => document.getElementById('text').innerHTML = marked(t));
}
</script>
```

Two warnings:

- The recursive endpoints **only exist inside an `ord` server** (yours, or an explorer that serves them). Outside that, your HTML cannot read anything.
- That is why the HTML must be **degradable**: if `fetch` fails, show at least the index with the IDs as text so someone can open them by hand.

Ready-to-use version: [`scripts/reader.html`](../scripts/reader.html).

---

## Strategy 4 · Delegate (without duplicating)

If you want two different "covers" to show the same content, don't inscribe it twice: use the `delegate` field (tag 11) pointing to the original inscription. The second inscription weighs ~100 bytes and serves the content of the first.

It works for: editions (paperback/hardcover), translated covers, collections.

**It does not work for:** changing the content. If the delegated inscription does not exist, it returns 404 forever.

---

## How to decide the size of the chunks

| Criterion | Recommended chunk |
|---|---|
| Cost | large chunks (less fixed overhead per inscription) |
| Risk | small chunks (one failure doesn't ruin the book) |
| Readability | one chunk = one chapter |
| Expensive mempool | 350–380 kB chunks, inscribe at night/Sunday |
| Cheap mempool | 100–150 kB chunks, all at once with `--batch` |

Rule of thumb: **one chapter per inscription, never more than 380 kB**. If a chapter doesn't fit, split it by scenes or sections, never mid-sentence.

---

## The most expensive mistake

> "I'll chop the PDF into 390 kB pieces with `split` and inscribe them all."

It works technically and it is **useless**: nobody will be able to reconstruct a PDF cut in the middle of a binary stream without the exact order, and certainly not in 30 years. Split **by units of meaning** (chapters, sections) in a text format, and keep the manifest with the order and the hashes.

Next: [AI agents →](06-ai-agents.md)
