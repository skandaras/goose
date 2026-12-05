#!/usr/bin/env bash
# Runs every case in cases.txt through check.py the way goose does (sh -c, JSON on stdin).
set -u
here="$(cd "$(dirname "$0")" && pwd)"
root="$(dirname "$here")"
pass=0
fail=0
while IFS= read -r line; do
  [[ -z "$line" || "$line" == \#* ]] && continue
  expected="${line%% | *}"
  command="${line#* | }"
  payload="$(python3 -c 'import json,sys; print(json.dumps({"event":"PreToolUse","session_id":"test","tool_name":"developer__shell","tool_input":{"command":sys.argv[1]}}))' "$command")"
  output="$(printf '%s' "$payload" | PLUGIN_ROOT="$root" sh -c 'python3 "${PLUGIN_ROOT}/scripts/check.py"')"
  status=$?
  actual="$(printf '%s' "$output" | python3 -c 'import json,sys; print(json.load(sys.stdin)["decision"])' 2>/dev/null || echo error)"
  if [[ $status -eq 0 && "$actual" == "$expected" ]]; then
    pass=$((pass + 1))
  else
    fail=$((fail + 1))
    echo "FAIL: expected $expected, got $actual (exit $status): $command"
  fi
done < "$here/cases.txt"
echo "$pass passed, $fail failed"
[[ $fail -eq 0 ]]
