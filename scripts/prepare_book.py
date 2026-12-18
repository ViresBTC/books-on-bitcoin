#!/usr/bin/env python3
"""
prepare_book.py — prepares a book for inscription on Bitcoin with Ordinals.

What it does:
  1. Reads the file (.txt, .md, .html, .pdf, .epub).
  2. If it fits in one inscription, leaves it untouched.
  3. If it does not fit, extracts the text and splits it by chapters/sections
     into files under --max-bytes (380,000 by default).
  4. Generates:
       - the files to inscribe (00-cover.html + 01-...md ...)
       - manifest.json    (title, author, licence, sha256 of each piece)
       - batch.yaml      (batch for `ord wallet batch`)
       - commands.sh     (step-by-step inscription, parent first)

Usage:
  python3 prepare_book.py book.epub --title "My book" --author "Me" --license CC0-1.0
  python3 prepare_book.py book.md --outdir ./inscribe --max-bytes 350000
  python3 prepare_book.py book.md --ids manifest.json   # rebuild the cover with IDs

It inscribes nothing. It needs no network.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import shutil
import sys
import unicodedata
import zipfile
from pathlib import Path

HARD_LIMIT = 400_000      # maximum weight of a standard transaction (WU)
SAFE_LIMIT = 380_000      # margin for header, signature and script
TEXT_EXT = {".txt", ".md", ".markdown", ".html", ".htm", ".rst", ".csv"}


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def utf8_len(text: str) -> int:
    return len(text.encode("utf-8"))


def slug(text: str, maxlen: int = 40) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return (text or "chapter")[:maxlen].strip("-")


# --------------------------------------------------------------------------- #
# text extraction
# --------------------------------------------------------------------------- #
def extract_pdf(path: Path) -> str:
    try:
        from pypdf import PdfReader
    except ImportError:
        sys.exit("ERROR: reading PDFs needs pypdf →  pip install pypdf")
    reader = PdfReader(str(path))
    parts = []
    for i, page in enumerate(reader.pages, 1):
        try:
            text = page.extract_text() or ""
        except Exception as exc:  # one corrupt page must not kill the whole book
            text = f"[page {i} unreadable: {exc}]"
        parts.append(text.strip())
    return "\n\n".join(p for p in parts if p)


def extract_epub(path: Path) -> str:
    """Extracts text from an EPUB in approximate reading order."""
    parts = []
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if n.lower().endswith((".xhtml", ".html", ".htm"))]
        # the spine order rules, but sorting by filename is a reasonable
        # approximation that does not require parsing the whole OPF
        names.sort()
        for name in names:
            raw = z.read(name).decode("utf-8", errors="replace")
            raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
            raw = re.sub(r"(?i)</(p|div|h[1-6]|li|br|tr)>", "\n", raw)
            text = re.sub(r"(?s)<[^>]+>", "", raw)
            text = html.unescape(text)
            text = re.sub(r"[ \t]+", " ", text)
            text = re.sub(r"\n{3,}", "\n\n", text).strip()
            if text:
                parts.append(text)
    return "\n\n".join(parts)


def extract_text(path: Path) -> str:
    ext = path.suffix.lower()
    if ext == ".pdf":
        return extract_pdf(path)
    if ext == ".epub":
        return extract_epub(path)
    return path.read_text(encoding="utf-8", errors="replace")


# --------------------------------------------------------------------------- #
# splitting along units of meaning
# --------------------------------------------------------------------------- #
def block_title(block: str, n: int) -> str:
    """First useful line of the piece, trimmed. Does not look further down: that would lie."""
    for line in block.splitlines():
        clean = line.strip().lstrip("#").strip()
        if not clean:
            continue
        if len(clean) <= 80:
            return clean
        return clean[:60].rsplit(" ", 1)[0] + "…"
    return f"Section {n}"


def split_text(text: str, max_bytes: int) -> list[tuple[str, str]]:
    """Returns [(title, content)] respecting paragraphs and headings."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    if not paragraphs:
        return []

    # Markdown headings are natural chapter boundaries.
    if any(re.match(r"^#{1,3}\s+\S", p) for p in paragraphs):
        units: list[list[str]] = []
        current: list[str] = []
        for p in paragraphs:
            if re.match(r"^#{1,3}\s+\S", p) and current:
                units.append(current)
                current = [p]
            else:
                current.append(p)
        if current:
            units.append(current)
        blocks = ["\n\n".join(u) for u in units]
    else:
        blocks = paragraphs

    pieces: list[tuple[str, str]] = []
    buffer: list[tuple[str, str]] = []   # (separator, text)
    actual_bytes = 0
    n = 0

    def render() -> str:
        out = ""
        for sep, txt in buffer:
            out += (sep if out else "") + txt
        return out.strip()

    def close_piece():
        nonlocal buffer, actual_bytes, n
        if not buffer:
            return
        content = render()
        if content:
            n += 1
            pieces.append((block_title(content, n), content))
        buffer, actual_bytes = [], 0

    for block in blocks:
        b = utf8_len(block)
        if b > max_bytes:
            # a giant paragraph or chapter: split by sentences, filling the current buffer
            sentences = re.split(r"(?<=[.!?…])\s+", block)
            first = True
            for sentence in sentences:
                sb = utf8_len(sentence) + 1
                if actual_bytes + sb > max_bytes and buffer:
                    close_piece()
                    first = True
                buffer.append(("\n\n" if first else " ", sentence))
                actual_bytes += sb
                first = False
            continue

        if actual_bytes + b + 2 > max_bytes:
            close_piece()
        buffer.append(("\n\n", block))
        actual_bytes += b + 2

    close_piece()
    return pieces


# --------------------------------------------------------------------------- #
# cover
# --------------------------------------------------------------------------- #
COVER_TEMPLATE = """<!doctype html>
<html lang="{language}">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
  :root {{ color-scheme: light dark; }}
  body {{ font-family: Georgia, 'Times New Roman', serif; line-height: 1.6;
         max-width: 42rem; margin: 3rem auto; padding: 0 1.25rem; }}
  h1 {{ font-size: 2rem; margin-bottom: .2rem; }}
  .meta {{ opacity: .75; font-size: .95rem; }}
  .lic {{ border-left: 3px solid currentColor; padding-left: .8rem; margin: 1.5rem 0; }}
  ol {{ padding-left: 1.2rem; }}
  li {{ margin: .35rem 0; }}
  code {{ font-size: .8rem; opacity: .7; word-break: break-all; }}
  footer {{ margin-top: 3rem; font-size: .8rem; opacity: .6; }}
</style>
<h1>{title}</h1>
<p class="meta">{author} · {year} · {language}</p>
<p class="lic"><strong>Licence:</strong> {license}<br>
<strong>Inscription:</strong> <code>{parent_id}</code></p>

<h2>Contents</h2>
<ol id="contents">
{index}
</ol>

<h2>Manifest</h2>
<p>The <code>sha256</code> of every chapter is in the manifest inscribed next to
this book. Those hashes prove that what you are reading is exactly what was
inscribed.</p>

<footer>
  Published on Bitcoin with the Ordinals protocol. Immutable content:
  it cannot be edited or deleted. To read it without intermediaries, run
  <code>ord server</code> and open <code>/content/&lt;ID&gt;</code>.
</footer>
</html>
"""


def index_item(n: int, title: str, filename: str, cid: str | None, sha: str) -> str:
    title_html = html.escape(title)
    if cid:
        return (f'  <li><a href="/content/{cid}">{title_html}</a> '
                f'<br><code>{cid}</code></li>')
    return (f'  <li>{title_html} <span class="meta">({html.escape(filename)})</span>'
            f'<br><code>sha256:{sha[:16]}…</code></li>')


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main() -> int:
    ap = argparse.ArgumentParser(
        description="Prepares a book for inscription on Bitcoin (inscribes nothing).")
    ap.add_argument("file", type=Path, help="book in .txt .md .html .pdf .epub")
    ap.add_argument("--outdir", type=Path, default=Path("./inscribe"))
    ap.add_argument("--max-bytes", type=int, default=SAFE_LIMIT,
                    help=f"maximum bytes per piece (default {SAFE_LIMIT})")
    ap.add_argument("--title", default=None)
    ap.add_argument("--author", default="Anonymous")
    ap.add_argument("--year", default=None)
    ap.add_argument("--license", default="CC0-1.0")
    ap.add_argument("--lang", default="en")
    ap.add_argument("--metaprotocol", default="book")
    ap.add_argument("--ids", type=Path, default=None,
                    help="an already inscribed manifest, to rebuild the cover with links")
    ap.add_argument("--force-split", action="store_true",
                    help="split even if the file fits")
    args = ap.parse_args()

    if not args.file.exists():
        sys.exit(f"ERROR: no such file: {args.file}")
    if args.max_bytes > SAFE_LIMIT:
        print(f"WARNING: --max-bytes {args.max_bytes} exceeds the safe margin "
              f"({SAFE_LIMIT}). The hard limit is {HARD_LIMIT}.")

    original = args.file
    original_size = original.stat().st_size
    title = args.title or original.stem.replace("-", " ").replace("_", " ").strip().title()
    year = args.year or "2026"

    args.outdir.mkdir(parents=True, exist_ok=True)
    print(f"→ {original}  ({original_size:,} bytes, sha256 {sha256_file(original)[:16]}…)")

    # 1) fits as-is and is text? then do not touch it: the original gets inscribed
    pieces: list[tuple[str, str]] = []
    if original_size <= args.max_bytes and original.suffix.lower() in TEXT_EXT \
            and not args.force_split:
        pieces = [(title, original.read_text(encoding="utf-8", errors="replace"))]
        print("  Fits in one inscription: the original file will be used unchanged.")
    else:
        if original_size <= args.max_bytes and not args.force_split:
            print("  It fits, but it is binary (PDF/EPUB): the original is inscribed as-is.")
            pieces = [(title, "")]  # marker: copy the binary
        else:
            print(f"  {original_size:,} bytes > {args.max_bytes:,}: extracting text and splitting…")
            text = extract_text(original)
            if not text.strip():
                sys.exit("ERROR: no text could be extracted (scanned PDF? run OCR first).")
            print(f"  text extracted: {utf8_len(text):,} bytes "
                  f"({utf8_len(text) / original_size:.1%} of the original)")
            pieces = split_text(text, args.max_bytes)
            if not pieces:
                sys.exit("ERROR: splitting produced nothing.")

    # 2) write the pieces
    entries = []
    used_titles: dict[str, int] = {}
    for i, (piece_title, content) in enumerate(pieces, start=1):
        if piece_title in used_titles:
            used_titles[piece_title] += 1
            piece_title = f"{piece_title} ({used_titles[piece_title]})"
        else:
            used_titles[piece_title] = 1
        if content == "" and original_size <= args.max_bytes:
            target = args.outdir / f"{i:02d}-{slug(original.stem)}{original.suffix}"
            shutil.copy2(original, target)
            data = target.read_bytes()
        else:
            target = args.outdir / f"{i:02d}-{slug(piece_title)}.md"
            data = content.encode("utf-8")
            target.write_bytes(data)
        entries.append({
            "order": i,
            "file": target.name,
            "path": str(target),
            "title": piece_title,
            "bytes": len(data),
            "sha256": sha256_bytes(data),
            "content_type": ("text/markdown;charset=utf-8"
                             if target.suffix == ".md" else
                             {".pdf": "application/pdf", ".epub": "application/epub+zip",
                              ".html": "text/html;charset=utf-8",
                              ".htm": "text/html;charset=utf-8"}.get(
                                  target.suffix.lower(), "text/plain;charset=utf-8")),
            "id": None,
        })
        print(f"  [{i:02d}] {target.name:45} {len(data):>8,} bytes  "
              f"sha256 {entries[-1]['sha256'][:12]}…")

    # 3) cover
    previous_ids = {}
    if args.ids and args.ids.exists():
        previous = json.loads(args.ids.read_text(encoding="utf-8"))
        previous_ids = {e["file"]: e.get("id") for e in previous.get("chapters", [])}
        for e in entries:
            e["id"] = previous_ids.get(e["file"])

    index = "\n".join(
        index_item(e["order"], e["title"], e["file"], e["id"], e["sha256"])
        for e in entries
    ) or "  <li>(single-inscription book)</li>"

    cover = COVER_TEMPLATE.format(
        language=args.lang, title=html.escape(title), author=html.escape(args.author),
        year=year, license=html.escape(args.license),
        parent_id="(not inscribed yet)", index=index,
    )
    cover_path = args.outdir / "00-cover.html"
    cover_path.write_text(cover, encoding="utf-8")
    cover_data = cover.encode("utf-8")
    print(f"  [00] 00-cover.html{'':36} {len(cover_data):>8,} bytes")

    # 4) manifest
    manifest = {
        "title": title,
        "author": args.author,
        "year": year,
        "language": args.lang,
        "license": args.license,
        "metaprotocol": args.metaprotocol,
        "source": original.name,
        "source_sha256": sha256_file(original),
        "source_bytes": original_size,
        "max_bytes_per_inscription": args.max_bytes,
        "cover": {"file": cover_path.name, "bytes": len(cover_data),
                  "sha256": sha256_bytes(cover_data), "id": None},
        "chapters": entries,
    }
    (args.outdir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # 5) batch.yaml (fill in the ids by hand if you already have them)
    lines = [
        "# Generated by prepare_book.py",
        "mode: separate-outputs",
        "postage: 12345",
        "",
        "inscriptions:",
    ]
    for e in entries:
        lines.append(f"  - file: {e['file']}")
        lines.append(f"    metaprotocol: {args.metaprotocol}")
        lines.append("    metadata:")
        lines.append(f"      title: {json.dumps(e['title'], ensure_ascii=False)}")
        lines.append(f"      author: {json.dumps(args.author, ensure_ascii=False)}")
        lines.append(f"      sha256: {e['sha256']}")
        lines.append(f"      license: {args.license}")
        lines.append("")
    (args.outdir / "batch.yaml").write_text("\n".join(lines), encoding="utf-8")

    # 6) commands.sh
    cmds = [
        "#!/usr/bin/env bash",
        "# Generated by prepare_book.py — read ALL of it before running it.",
        "set -euo pipefail",
        'FEE_RATE="${FEE_RATE:-5}"',
        'cd "$(dirname "$0")"',
        "",
        "echo '1) Inscribing the cover (parent)...'",
        f'ord wallet inscribe --fee-rate "$FEE_RATE" --file {cover_path.name}',
        "echo",
        "echo '2) Copy the inscription ID that just appeared and export it:'",
        'echo "   export PARENT=<COVER_INSCRIPTION_ID>"',
        "echo",
        'if [ -z "${PARENT:-}" ]; then echo "PARENT is empty; aborting."; exit 1; fi',
        "",
    ]
    for e in entries:
        cmds.append(f'ord wallet inscribe --fee-rate "$FEE_RATE" --parent "$PARENT" '
                    f'--file {e["file"]}')
    cmds += [
        "",
        "echo '3) Verify each ID with: python3 ../scripts/verify.py <ID> --server http://127.0.0.1:80'",
    ]
    cmds_path = args.outdir / "commands.sh"
    cmds_path.write_text("\n".join(cmds) + "\n", encoding="utf-8")
    cmds_path.chmod(0o755)

    # 7) cost summary
    total = sum(e["bytes"] for e in entries) + len(cover_data)
    print(f"\nSummary: {len(entries)} chapter(s) + cover, {total:,} bytes in total.")
    for rate in (1, 5, 20):
        print(f"  estimated cost at {rate:>2} sat/vB: {int(total / 4 * rate):>12,} sats")
    print(f"\nFiles in {args.outdir.resolve()}/")
    print("  00-cover.html · chapters · manifest.json · batch.yaml · commands.sh")
    print("\nNext step: review the cover, then (with a node and a wallet):")
    print(f"  cd {args.outdir} && FEE_RATE=5 ./commands.sh")
    print("Before spending, simulate:  ord wallet inscribe --fee-rate 5 "
          f"--file {cover_path.name} --dry-run")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except BrokenPipeError:  # e.g. when piped into `head`
        sys.exit(0)
