#!/usr/bin/env bash
# inscribe.sh — inscribes ONE file on Bitcoin with ord, showing the cost before you spend.
#
# Usage:
#   ./inscribe.sh book.md                        # asks before broadcasting
#   ./inscribe.sh book.md --fee-rate 4
#   ./inscribe.sh book.md --parent <PARENT_ID>   # chapter of a book
#   ./inscribe.sh book.md --simulate             # cost only, ord not required
#   ./inscribe.sh book.md --yes --fee-rate 8     # no questions (think twice!)
#
# Requirements: bash, curl, python3. To really inscribe: a synced bitcoind,
#               ord server running, and a wallet with sats.

set -euo pipefail

FILE=""
FEE_RATE=""
PARENT=""
POSTAGE="12345"
SIMULATE=0
NO_ASK=0
COMPRESS=0

usage() {
  sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'
  exit "${1:-0}"
}

while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage 0 ;;
    --fee-rate) FEE_RATE="${2:?missing value}"; shift 2 ;;
    --parent)   PARENT="${2:?missing parent ID}"; shift 2 ;;
    --postage)  POSTAGE="${2:?missing value}"; shift 2 ;;
    --simulate) SIMULATE=1; shift ;;
    --yes)      NO_ASK=1; shift ;;
    --compress) COMPRESS=1; shift ;;
    -*)         echo "Unknown option: $1" >&2; usage 1 ;;
    *)          FILE="$1"; shift ;;
  esac
done

[ -n "$FILE" ] || { echo "ERROR: missing file" >&2; usage 1; }
[ -f "$FILE" ] || { echo "ERROR: no such file '$FILE'" >&2; exit 1; }

BYTES=$(wc -c < "$FILE" | tr -d ' ')
HARD_LIMIT=390000
SAFE_LIMIT=380000
SAFE_LIMIT_PRETTY=380,000
HARD_LIMIT_PRETTY=390,000

echo "File  : $FILE"
echo "Size  : $BYTES bytes"

if [ "$BYTES" -gt "$HARD_LIMIT" ]; then
  cat >&2 <<EOF

x IT DOES NOT FIT. The safe maximum is ~$SAFE_LIMIT_PRETTY bytes (hard limit $HARD_LIMIT_PRETTY).
  This file is $BYTES bytes: $(( BYTES - SAFE_LIMIT )) over.

  Options:
    1. Convert to text:     pdftotext -layout "$FILE" book.txt
    2. Compress:            ord wallet inscribe --compress --file "$FILE"
    3. Split by chapters:
       python3 "$(dirname "$0")/prepare_book.py" "$FILE"
EOF
  exit 1
fi

if [ "$BYTES" -gt "$SAFE_LIMIT" ]; then
  echo "! Close to the limit ($SAFE_LIMIT_PRETTY). The reveal might not be relayed."
  echo "  Consider compressing or splitting before continuing."
fi

# --- fee ------------------------------------------------------------------
if [ -z "$FEE_RATE" ]; then
  echo -n "Asking mempool.space for the network fee… "
  if FEE_RATE=$(curl -sf -m 15 https://mempool.space/api/v1/fees/recommended \
      | python3 -c "import sys,json; print(json.load(sys.stdin)['halfHourFee'])" 2>/dev/null); then
    echo "${FEE_RATE} sat/vB (estimate for ~30 min)"
  else
    FEE_RATE=5
    echo "no network; using ${FEE_RATE} sat/vB as a default"
  fi
fi

# --- cost -----------------------------------------------------------------
python3 - "$BYTES" "$FEE_RATE" "$POSTAGE" <<'PY'
import sys
nbytes, rate, postage = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
reveal = nbytes // 4 * rate
commit = 150 * rate
print(f"\nFee        : {rate} sat/vB")
print(f"  reveal   : {reveal:>12,} sats   ({nbytes} bytes / 4 x {rate})")
print(f"  commit   : {commit:>12,} sats   (approx.)")
print(f"  postage  : {postage:>12,} sats   (not spent: it stays tied to the sat)")
print(f"  ------------------------------------------")
print(f"  TOTAL    : {reveal + commit:>12,} sats  (+ {postage:,} postage)")
print(f"  In BTC   : {(reveal + commit) / 1e8:.8f} BTC")
PY

# --- commands -------------------------------------------------------------
CMD=(ord wallet inscribe --fee-rate "$FEE_RATE" --postage "$POSTAGE" --file "$FILE")
[ -n "$PARENT" ] && CMD+=(--parent "$PARENT")
[ "$COMPRESS" -eq 1 ] && CMD+=(--compress)

echo
echo "Command:"
printf '  %q' "${CMD[@]}"; echo

if [ "$SIMULATE" -eq 1 ]; then
  echo
  echo "Simulation mode: nothing is signed or broadcast."
  if command -v ord >/dev/null 2>&1; then
    echo "Running ord's --dry-run for the exact numbers…"
    "${CMD[@]}" --dry-run || true
  else
    echo "(ord is not installed: this is only the estimated cost)"
  fi
  exit 0
fi

command -v ord >/dev/null 2>&1 || {
  echo "ERROR: 'ord' is not installed. Install it with:" >&2
  echo "  curl --proto '=https' --tlsv1.2 -fsLS https://ordinals.com/install.sh | bash -s" >&2
  exit 1
}

echo
echo "ord dry-run (broadcasts nothing)…"
"${CMD[@]}" --dry-run

if [ "$NO_ASK" -ne 1 ]; then
  echo
  read -r -p "Inscribe for real and pay the fee? [type 'yes'] " ANSWER
  [ "$ANSWER" = "yes" ] || { echo "Cancelled. Nothing was spent."; exit 0; }
fi

echo
"${CMD[@]}"

cat <<'EOF'

Done (broadcast). Now:
  1. Wait until the reveal has at least 1 confirmation:
       ord wallet transactions
  2. Save the inscription ID in your manifest
  3. Verify from the chain:
       python3 verify.py <ID> --server http://127.0.0.1:80 --expect <FILE>
EOF
