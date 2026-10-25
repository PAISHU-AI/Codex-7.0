#!/usr/bin/env bash
set -euo pipefail

src="/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.agents/skills/agently-mail"
dst="/Users/hinchamtsang/.agents/skills/agently-mail"

hash_file() {
  shasum -a 256 "$1" | awk '{print $1}'
}

expect_hash() {
  local file="$1"
  local expected="$2"
  local actual
  actual="$(hash_file "$file")"
  if [[ "$actual" != "$expected" ]]; then
    echo "preflight hash mismatch: $file expected=$expected actual=$actual" >&2
    exit 41
  fi
}

expect_hash "$src/SKILL.md" "c0b84b53a64c6432101618c56efc1dfea7c2aaa12995157bb10094788e38ab19"
expect_hash "$src/agents/openai.yaml" "8ff7c6c439f542bd5a6d29bd7db1aa604c07f4ea440bff0147a9a6d9d70bfc6a"
expect_hash "$src/references/setup-and-auth.md" "1dc6279b1080296b2906ab0f0bd2850af68a2a32661e6d53d945caf174d6b200"

if [[ ! -f "$dst/SKILL.md" ]]; then
  echo "live preflight failed: missing $dst/SKILL.md" >&2
  exit 42
fi
expect_hash "$dst/SKILL.md" "aa0a96ac4a903edfb50a0d6bced1ace03494a8bad52c784f2e20124e1a4c6aa5"

if [[ -e "$dst/agents" || -e "$dst/references" ]]; then
  echo "live preflight failed: agents/ or references/ already exists" >&2
  exit 43
fi

mkdir -p "$dst/agents" "$dst/references"
cp "$src/SKILL.md" "$dst/SKILL.md"
cp "$src/agents/openai.yaml" "$dst/agents/openai.yaml"
cp "$src/references/setup-and-auth.md" "$dst/references/setup-and-auth.md"

expect_hash "$dst/SKILL.md" "c0b84b53a64c6432101618c56efc1dfea7c2aaa12995157bb10094788e38ab19"
expect_hash "$dst/agents/openai.yaml" "8ff7c6c439f542bd5a6d29bd7db1aa604c07f4ea440bff0147a9a6d9d70bfc6a"
expect_hash "$dst/references/setup-and-auth.md" "1dc6279b1080296b2906ab0f0bd2850af68a2a32661e6d53d945caf174d6b200"

echo "bucket_a_agently_mail_live_sync=ok"
