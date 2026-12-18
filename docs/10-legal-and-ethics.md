# 10 · Legal and ethics

> This is not legal advice. It is documented common sense so that you don't make an irreversible decision by accident. If you are going to inscribe third-party works, consult a lawyer in your jurisdiction.

Inscribing is **publishing**. It is not "keeping it in a drawer": it is writing to the most public and most permanent registry that exists, with a date, with the address that paid, and with no possibility of withdrawal.

---

## 1 · What inscribing means legally

In almost every jurisdiction, inscribing a protected work involves at least:

| Act | What it is |
|---|---|
| **Reproduction** | copying the work (the bytes end up stored) |
| **Communication to the public / distribution** | making it available to anyone with the ID |
| **Transformation** (sometimes) | if you convert it from PDF to Markdown, you create a derivative version |

Copyright does not protect "the file", it protects the work. Changing the format does **not** remove the right.

---

## 2 · What you can inscribe without a problem

| Case | Requirement |
|---|---|
| **Your own work** | you are the author and you did not assign it exclusively |
| **Public domain** | the author died 70+ years ago (EU/Spain) or 95 years from publication (US, depending on the case); verify case by case |
| **Creative Commons / free license** | respect the license: some require attribution, others forbid commercial use, some forbid derivative works |
| **With written permission** | keep the permission; better still if you inscribe it too |
| **Official documents** | laws, judgments and official acts are usually excluded from protection (varies by country) |
| **Orphan works** | grey area: no locatable rights holder. Your risk, not the protocol's |

Reliable public domain sources: [Project Gutenberg](https://www.gutenberg.org), [Standard Ebooks](https://standardebooks.org), [Biblioteca Virtual Miguel de Cervantes](https://www.cervantesvirtual.com), [Biblioteca Nacional de España](https://www.bne.es), [Internet Archive](https://archive.org) (filtering by public domain).

---

## 3 · What you must NOT inscribe (even if you technically can)

- A book that is on sale, current, by a living author.
- A book you bought: buying a copy does **not** give you the right to redistribute it.
- A text you found on a forum, in a Telegram group or on a mirror site.
- Other people's translations of public domain works (the translation has its own right).
- Library scans: the scan is a copy, and the scan itself may carry rights (in the EU, reproductions of public domain works do not generate new rights — *PD Art* —, but critical editions and digitizations with editorial work can).

---

## 4 · What nobody can take away from you… or give back

| Consequence | Detail |
|---|---|
| **There is no withdrawal** | there is no "delete". Neither you, nor a judge, nor the author can remove it |
| **There is no correction** | a typo stays forever; you can only inscribe a version 2 |
| **It is evidence** | the date, the content and the address that paid are public and correlatable |
| **It can make the case worse** | inscribing someone else's work is proof of distribution that is hard to argue with |
| **It affects third parties** | if you inscribe personal data, that data stays there (and GDPR has no delete button on Bitcoin) |

That last row is the one most often ignored: **do not inscribe other people's personal data**. Ever.

---

## 5 · The Anna's Archive case, honestly

What happened (2025–2026): the team lost access to its servers through an enforcement action and the `.org` domain was suspended. An archive of tens of millions of books, accessible only while a particular infrastructure stayed standing, stopped being so.

There are three legitimate readings and it is worth holding them at the same time:

1. **Preservation.** A good part of those books is not available anywhere else: theses, out-of-print manuals, works from countries without bookstores. Losing them is a real cultural loss.
2. **Rights.** Many of those files are protected works, distributed without permission. Authors and translators also live off that, and "a volunteer uploaded it" is not a license.
3. **Infrastructure.** The technical problem is independent of the legal debate: **a centralized archive is a single point of failure**, whether that is right or not.

This repository works on the third layer, which is the only one that can be taught without ambiguity: **how to build an archive that does not depend on a server**. It does not include links to infringing content, nor instructions for circumventing technological measures, nor lists of pirated works.

If your goal is to preserve works at risk, the legitimate and most effective path is:

1. Identify works **in the public domain** or **out of print** (start there: there are millions).
2. Ask permission from rights holders of out-of-print works: many small publishers grant it, because they earn nothing from them.
3. Work with libraries and universities: they have legal teams and collections.
4. Inscribe your own catalog if you are an author or a publisher.
5. Document the license **inside** the inscribed file, not only on the cover.

---

## 6 · 20-second decision rule

```
Did I write it?                        → go ahead
Is it verifiably public domain?        → go ahead
Does it have a compatible CC license?  → go ahead, respecting the terms
Do I have written permission?          → go ahead, keep it
Did I buy it / download it / find it?  → NO
Am I not sure?                         → NO, and ask
```

---

## 7 · Publishing ethics, beyond the law

Three questions before signing:

1. **Does this harm a real person?** (personal data, works by living authors who depend on their sales)
2. **Does this help preserve something that was going to be lost?** (out-of-print books, historical documents, minority languages)
3. **Could I defend it in public with my name?** If the answer is no, don't inscribe it.

Immutability is a technical property. Using it well is a human decision, and it is the only part of this process that Bitcoin cannot automate.

Next: [glossary →](11-glossary.md)
