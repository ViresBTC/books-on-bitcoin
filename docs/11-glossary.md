# 11 · Glossary

Ordered by usefulness, not alphabetically. Terms in **bold** point to another entry.

| Term | What it is, in one sentence |
|---|---|
| **sat / satoshi** | The smallest unit of bitcoin: 1 BTC = 100,000,000 sats. |
| **inscription** | Arbitrary content written into a transaction's witness and tied to a sat. |
| **Ordinals** | The protocol (and the theory) that numbers sats and defines how they are inscribed and transferred. |
| **`ord`** | The reference program: index server, explorer, wallet and inscription tool. |
| **envelope** | The `OP_FALSE OP_IF "ord" … OP_ENDIF` construction that contains the inscription. |
| **commit** | The first transaction: it creates a Taproot output that commits to the script with the content. |
| **reveal** | The second transaction: it spends that output and publishes the content in the witness. |
| **witness** | The part of the transaction where signatures and data go; it gets a weight discount (1 byte = 1 WU). |
| **WU / weight unit** | The unit used to measure the size of a transaction. One block is 4,000,000 WU. |
| **sat/vB** | Unit of the fee: sats per vbyte. It is the price of block space. |
| **vB / vbyte** | Virtual byte: 4 WU = 1 vB. |
| **Taproot** | Bitcoin upgrade (2021) that made inscribing possible; it introduces script-path spending. |
| **content_type / MIME** | The field that says what the content is: `application/pdf`, `text/markdown`… |
| **content_encoding** | Field that says whether the body is compressed (`br`, `gzip`). |
| **parent / child** | Relationship recorded when the inscription is born: a chapter can declare which book it belongs to. |
| **delegate** | Field that makes one inscription serve the content of another, without duplicating it. |
| **recursion** | The ability of an inscribed HTML file to read other inscriptions through `/content/<id>`. |
| **sandbox** | Isolation of HTML/SVG inscriptions: they cannot load anything from outside the chain. |
| **inscription ID** | `txid` + `i` + index. The permanent address of the content. |
| **inscription number** | Sequential number in order of creation. Unique, but useless for locating without an index. |
| **cursed** | Inscriptions "malformed" according to the earliest versions of `ord`; they have negative numbers. |
| **postage** | Sats that stay tied to the inscribed sat (10,000 by default). They are not spent. |
| **dust** | An output too small to be economical to spend (~330 sats). |
| **mempool** | The waiting room for transactions that are not yet confirmed. |
| **block** | A set of transactions confirmed every ~10 minutes. |
| **reorg** | A rewrite of the most recent blocks. The only thing that could "undo" an inscription, and only in the first confirmations. |
| **full node** | A program that validates and stores the whole chain. The last line of defense. |
| **pruned node** | A node that discards old blocks; it cannot serve old inscriptions. |
| **indexer** | A service that builds a database of inscriptions to serve them over web/API. |
| **UTXO** | Unspent transaction output; where your sats and inscriptions actually live. |
| **sat control** | The ability of a wallet to move specific sats without spending them by mistake. |
| **metaprotocol** | A free-form label for grouping inscriptions (`book`, `brc-20`…). A convention, not a rule. |
| **CBOR** | Binary metadata format used in the inscription fields. |
| **public domain** | Works with no rights in force: they can be copied and published freely. |
| **CC0** | A license that waives all rights; equivalent to voluntary public domain. |
