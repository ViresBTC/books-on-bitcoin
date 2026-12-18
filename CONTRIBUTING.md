# How to contribute

Thanks for wanting to improve this. It is a technical guide: **what matters most is accuracy.**

## What we appreciate

- **Data corrections**: a limit that changed, a fee that was miscalculated, an `ord` flag that no longer exists.
- **Explorers and services**: additions and removals (inscription services come and go fast).
- **Translations** of the docs (`docs/es/`, `docs/pt/`…).
- **Real examples** of inscribed books, with their inscription ID, so others can see them.

## House rules

1. **No links to pirated copies.** You can discuss Anna's Archive as a case study (that is what we do in the README), but this repository does not distribute third-party works.
2. **No figures without a source.** If you say "it costs X", link the endpoint, the block or the document that proves it.
3. **No promises.** If something is a hypothesis, write "not verified".
4. **Plain English.** First person, short sentences, no unexplained jargon. If a new word shows up, it goes in the [glossary](docs/11-glossary.md).

## How to test the scripts before sending a PR

```bash
# 1. Syntax
python3 -m py_compile scripts/*.py
bash -n scripts/inscribe.sh

# 2. Prepare a book (costs nothing, needs no network)
python3 scripts/prepare_book.py README.md --outdir /tmp/test

# 3. Simulate an inscription (does not broadcast)
scripts/inscribe.sh README.md --simulate

# 4. Read an inscription against a fake server
python3 /path/to/fake_ord.py 8099 &
python3 scripts/verify.py <ID> --server http://127.0.0.1:8099
```

If your change touches `prepare_book.py`, check that **no chunk exceeds the limit** and that
the sum of bytes in the chunks is ≈ the extracted text (only spaces are lost at the cuts).

## Document format

- `#` title only once per file.
- Tables for comparisons; lists for steps.
- Code blocks with the language marked.
- At the end of every document, a **"Next"** section with links to the next step.

## License of your contribution

By sending a PR you agree that your text is published under **CC0 1.0** and your code under **MIT**.
