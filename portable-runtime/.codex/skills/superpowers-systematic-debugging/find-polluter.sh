#!/usr/bin/env bash
# Sequential diagnostic helper adapted from the pinned MIT upstream.
# Usage: ./find-polluter.sh <file_or_dir_to_check> <test_pattern>
# Requires exact CWD/target/runner authorization and an outer timeout/cancellation gate.
# Parent-link checks do not prevent concurrent races or constrain arbitrary npm behavior.
# Never removes pollution.
# Exit: 0=matched commands exited 0 and target absent (not assertions/skip proof), 1=polluter,
# 2=usage, 3=incomplete evidence/preexisting/no matches, 4=test failure.
set -u
if [ "$#" -ne 2 ] || [ -z "$1" ] || [ -z "$2" ]; then
  echo "Usage: $0 <file_or_dir_to_check> <test_pattern>" >&2
  exit 2
fi
POLLUTION_CHECK="$1"
TEST_PATTERN="${2#./}"
case "$POLLUTION_CHECK" in
  /*|*$'\n'*|*$'\r'*) echo "Relative single-line target required" >&2; exit 2 ;;
esac
IFS=/ read -r -a path_parts <<< "$POLLUTION_CHECK"
normalized_target=""
for part in "${path_parts[@]}"; do
  case "$part" in
    ''|.) continue ;;
    ..) echo "Parent traversal is forbidden" >&2; exit 2 ;;
  esac
  normalized_target="${normalized_target:+$normalized_target/}$part"
done
if [ -z "$normalized_target" ]; then
  echo "A non-root relative target is required" >&2; exit 2
fi
POLLUTION_CHECK="$normalized_target"
verify_target_path() {
  local cursor="." component
  for component in "${path_parts[@]}"; do
    case "$component" in ''|.) continue ;; esac
    cursor="$cursor/$component"
    # Test the link itself, including dangling links, without dereferencing it.
    if [ -L "$cursor" ]; then
      echo "INCOMPLETE: symlink target or parent component" >&2
      return 1
    fi
  done
  return 0
}
verify_target_path || exit 3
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
  verify_target_path || exit 3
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
  verify_target_path || exit 3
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
printf 'COMMANDS_OK: %s matched commands exited 0; target absent; runner assertions/skips not verified\n' "$COUNT"
exit 0
