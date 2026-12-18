# 08 · Immutability and censorship, without the fairy tales

This is the part people get wrong when they repeat it. "It's immutable and uncensorable" is true, but **immutable is not the same as available**, and **uncensorable is not the same as unfilterable**. If you are going to entrust a book's memory to Bitcoin, you need all four distinctions.

---

## 1 · What "immutable" actually means

An inscription lives in the **witness of a transaction included in a block**. That block is chained by hash to the next, and that one to the next, up to today.

To alter your inscription you would have to:

1. Change the bytes of the transaction → its `txid` changes → the block's Merkle root changes → the block hash changes.
2. Since every block includes the previous block's hash, **every subsequent block would become invalid**.
3. You would have to redo all the mining work from that block onward, and outrun the current network.

That is a **reorg** of the entire history. In practice: impossible. Not because it is "very hard", but because the cost grows with all the energy accumulated since 2009.

**Practical consequence:** your inscription cannot be edited, cannot be deleted and cannot be replaced. You can only **add another one** saying "this replaces that" (and both will remain, forever, with their dates).

---

## 2 · What "available" means (the part nobody mentions)

Immutability protects **history**. Availability depends on **who keeps the bytes**.

- A **pruned** node (`prune=550`) keeps only the last ~550 MB of blocks. It cannot serve old inscriptions.
- A full node with `-blocksonly` or without `txindex` keeps the blocks but does not index inscriptions.
- **Indexers** (explorers) store the content in their own databases to serve it fast. If they shut down, the content is still on the chain, but nobody serves it over HTTP anymore.
- Bitcoin **does not pay** anyone to store. Storage is a voluntary (or commercial) act by nodes.

So the correct sentence is not "it's on Bitcoin forever" but:

> **The bytes are on the chain forever; whether someone serves them to you depends on nodes existing that keep the full chain.**

Operating translation for a preservation project:

| Measure | Why |
|---|---|
| Run a full, unpruned node | you are the one guaranteeing availability |
| Keep the content off-chain too (IPFS, disks, copies) | the node is a service point, not a backup |
| Publish the IDs in several places | an ID is a link; without distribution, the content is invisible even though it exists |
| Store the `sha256` values in the manifest | lets you verify any future copy |

This is not a flaw in Ordinals: it is how any chain works. The difference from a server is that **nobody can stop you from being the one who keeps it**.

---

## 3 · What "uncensorable" means

No actor can **eliminate** a confirmed inscription. There is no:

- company that closes the account,
- domain to hijack (though there is for *finding* it),
- administrator with a delete button,
- authority that issues a "remove".

But "uncensorable" does not mean "impossible to get in the way of". What **can** happen:

| Pressure | What it achieves | What it does not achieve |
|---|---|---|
| An explorer stops showing it | that you won't find it there | that you can't read it on your node |
| An ISP blocks explorer domains | making web access harder | blocking Bitcoin's P2P network |
| A miner refuses to include inscriptions | delaying/making confirmation costlier | preventing another miner from including it (mining is competition) |
| A country declares the content illegal | legal risk for whoever distributes it | erasing the bytes |
| A wallet hides it | that you don't see it in that app | that it isn't on the chain |
| A law forces a service not to serve it | that that service filters it | that every service does |

Censorship on Bitcoin is **economic, not administrative**: to exclude a transaction forever, someone would have to pay to mine empty blocks indefinitely and forgo the fees. As long as one rational miner exists, your transaction gets in.

**The key point:** censorship resistance protects **publication**, not **audience**. Publishing does not depend on permission. Being read depends on people knowing the ID and having something to open it with.

---

## 4 · The legitimate criticism (and why it matters for a book)

Ordinals is not free for the network: it takes block space that others would want to use for payments, and there are Bitcoin developers who consider it spam. It is a real discussion and we are not going to hide it:

- **In favour:** block space is a market; whoever pays the market fee has the right to use it. The same property that lets you inscribe a book lets you resist censorship of a payment.
- **Against:** growth of the UTXO set and of the full chain makes running a node more expensive, and nodes are the last line of defence for decentralization.

For your books project, the practical conclusion is simple: **inscribe little and well**. Text instead of scans, one chapter per inscription, no duplicates. A 300 kB book on the chain is a library; a 200 MB scan is a provocation.

---

## 5 · What Bitcoin does not give you

Be explicit with your audience about what you are **not** buying:

- **It does not give you authorship.** Anyone can inscribe your text and say it's theirs. The date helps, it does not prove identity.
- **It does not give you exclusivity.** Your book can be inscribed a thousand times.
- **It does not give you privacy.** The address that paid stays linked to the content, forever.
- **It does not give you automatic availability.** See §2.
- **It does not give you impunity.** Being impossible to delete does not make it legal. See [10](10-legal-and-ethics.md).
- **It does not give you a reader.** An inscribed PDF needs a viewer; an HTML file needs a browser; a `.md` needs tolerant eyes. That's why we recommend simple formats.

---

## 6 · Summary in one table

| Question | Short answer |
|---|---|
| Can an inscription be edited? | No. Never. |
| Can it be deleted? | No. The bytes stay. |
| Can it disappear from the internet? | Yes, from search engines and explorers. Not from the chain. |
| Can a government ban it? | It can ban distributing it; it cannot erase it. |
| Is it guaranteed that someone will serve it in 50 years? | No. It depends on nodes and copies. |
| Is it a sufficient backup on its own? | No. It is an anchor of verifiability, not a hard drive. |
| Does it make a book independent of a company? | Yes. That is exactly what it is for. |

Next: [costs →](09-costs.md)
