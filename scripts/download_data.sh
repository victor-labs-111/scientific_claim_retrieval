#!/usr/bin/env bash
# SciFact original release (same link as the allenai/scifact README,
# repo checked at 373976c, 2023-08-30). The S3 object is dated 2021-01-26.
set -euo pipefail
cd "$(dirname "$0")/.."
URL="https://scifact.s3-us-west-2.amazonaws.com/release/latest/data.tar.gz"
SHA="11c621288d41ac144d29b13b0f8503b3820b7d6e8b1f6ff24dff335c196d76be"

mkdir -p data
if [ ! -f data/scifact_data.tar.gz ]; then
  curl -L -o data/scifact_data.tar.gz "$URL"
fi
echo "$SHA  data/scifact_data.tar.gz" | sha256sum -c -
tmp=$(mktemp -d)
tar xzf data/scifact_data.tar.gz -C "$tmp"
mkdir -p data/scifact
cp "$tmp"/data/corpus.jsonl "$tmp"/data/claims_*.jsonl data/scifact/
rm -rf "$tmp"
sha256sum data/scifact/*.jsonl
