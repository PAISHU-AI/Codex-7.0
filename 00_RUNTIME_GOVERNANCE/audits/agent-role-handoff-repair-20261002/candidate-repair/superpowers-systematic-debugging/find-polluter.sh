#!/usr/bin/env bash
# Sequential diagnostic helper adapted from the pinned MIT upstream.
# Usage: ./find-polluter.sh <file_or_dir_to_check> <test_pattern>
# Requires separate exact command/CWD authorization. Never removes pollution.
# Exit: 0=all matched tests succeeded without pollution, 1=polluter,
# 2=usage, 3=incomplete evidence/preexisting/no matches, 4=test failure.
set -u
if [ "$#" -ne 2 ] || [ -z "$1" ] || [ -z "$2" ]; then
  echo "Usage: $0 <file_or_dir_to_check> <test_pattern>" >&2
  exit 2
fi
POLLUTION_CHECK="$1"
TEST_PATTERN="${2#./}"
case "$POLLUTION_CHECK" in
  /*|..|../*|*/../*|*/..) echo "Relative in-CWD target required" >&2; exit 2 ;;
esac
if [ -e "$POLLUTION_CHECK" ] || [ -L "$POLLUTION_CHECK" ]; then
  echo "INCOMPLETE: pollution target already exists; no tests run" >&2
  exit 3
fi
TEST_LIST=$(mktemp "${TMPDIR:-/tmp}/paishu-find-polluter.XXXXXX") || exit 3
trap 'rm -f -- "$TEST_LIST"' EXIT
if ! find . -type f \( -path "./$TEST_PATTERN" -o -path "./${TEST_PATTERN//\*\*\//}" \) -print0 > "$TEST_LIST"; then
  echo "INCOMPLETE: test enumeration failed" >&2
  exit 3
fi
TEST_FILES=()
while IFS= read -r -d '' test_file; do
  TEST_FILES+=("$test_file")
done < "$TEST_LIST"
TOTAL=${#TEST_FILES[@]}
if [ "$TOTAL" -eq 0 ]; then
  echo "INCOMPLETE: no matching test files" >&2
  exit 3
fi
COUNT=0
for TEST_FILE in "${TEST_FILES[@]}"; do
  if [ -e "$POLLUTION_CHECK" ] || [ -L "$POLLUTION_CHECK" ]; then
    echo "INCOMPLETE: target appeared before next test" >&2
    exit 3
  fi
  COUNT=$((COUNT + 1))
  printf '[%s/%s] Testing: %s\n' "$COUNT" "$TOTAL" "$TEST_FILE"
  if npm test "$TEST_FILE" > /dev/null 2>&1; then
    test_status=0
  else
    test_status=$?
  fi
  if [ "$test_status" -ne 0 ]; then
    printf 'FAILED: test exited %s: %s\n' "$test_status" "$TEST_FILE" >&2
    if [ -e "$POLLUTION_CHECK" ] || [ -L "$POLLUTION_CHECK" ]; then
      echo "Pollution also detected; target preserved" >&2
    fi
    exit 4
  fi
  if [ -e "$POLLUTION_CHECK" ] || [ -L "$POLLUTION_CHECK" ]; then
    printf 'POLLUTER: %s; created target preserved\n' "$TEST_FILE"
    exit 1
  fi
done
printf 'CLEAN: %s matched tests succeeded; target absent\n' "$COUNT"
exit 0
