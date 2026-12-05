#!/usr/bin/env python3
"""goose PreToolUse hook: block shell commands listed in blacklist.txt.

Reads the hook payload (JSON) on stdin and prints a decision:
  {"decision": "allow"}  or  {"decision": "block", "reason": "..."}
Any crash exits non-zero, which the hook's `on_failure: block` turns into a
denial, so a broken rules file never lets commands through.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

PLUGIN_ROOT = Path(os.environ.get("PLUGIN_ROOT") or Path(__file__).resolve().parents[1])
BLACKLIST = PLUGIN_ROOT / "blacklist.txt"

SEPARATORS = re.compile(r"\$\(|`|\)|;|&&|\|\||\||&|\n")
WRAPPER = re.compile(
    r"^(?:"
    r"sudo(?:\s+(?:-[ugCpUrth]\s+\S+|-\S+))*"
    r"|doas|command|builtin|exec|nohup|time|stdbuf(?:\s+-\S+)*"
    r"|nice(?:\s+-n\s*\S+|\s+-\d+)?"
    r"|ionice(?:\s+-\S+)*"
    r"|env(?:\s+-\S+)*"
    r"|[A-Za-z_][A-Za-z0-9_]*=\S*"
    r"|(?:\S*/)?(?:ba|z|da|k)?sh(?:\s+-[a-z]+)*\s+-c"
    r"|eval|\{|!|then|do|else"
    r")\s+"
)
VIEWERS = {
    "grep", "egrep", "fgrep", "rg", "ag", "ack", "cat", "less", "more", "head",
    "tail", "bat", "wc", "nl", "file", "stat", "ls", "tree", "which", "type",
    "man", "echo", "printf",
}
VIEWER_GIT = re.compile(r"^git\s+(?:-C\s+\S+\s+)?(?:log|show|diff|grep|blame|status)\b")


class Rule:
    def __init__(self, label: str, pattern: str):
        self.label = label
        self.regex = re.compile(pattern)
        self.anchored = pattern.removeprefix("(?i)").startswith("^")


def load_rules() -> list[Rule]:
    rules = []
    for number, line in enumerate(BLACKLIST.read_text().splitlines(), start=1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        label, sep, pattern = line.partition("::")
        if not sep:
            raise ValueError(f"{BLACKLIST}:{number}: expected 'label :: regex'")
        rules.append(Rule(label.strip(), pattern.strip()))
    return rules


def collect_strings(value) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [s for v in value.values() for s in collect_strings(v)]
    if isinstance(value, list):
        return [s for v in value for s in collect_strings(v)]
    return []


def normalise(text: str) -> str:
    text = text.replace("\\\n", " ")
    text = re.sub(r"[\"']", "", text)
    text = text.replace("\\", "")
    return text


def strip_wrappers(segment: str) -> str:
    segment = re.sub(r"\s+", " ", segment).strip()
    while True:
        stripped = WRAPPER.sub("", segment, count=1)
        if stripped == segment:
            break
        segment = stripped
    return re.sub(r"^\S*/(?=\S)", "", segment, count=1)


def is_viewer(segment: str) -> bool:
    if ">" in segment:
        return False
    first = segment.split(" ", 1)[0]
    return first in VIEWERS or bool(VIEWER_GIT.match(segment))


def check(command_text: str, rules: list[Rule]) -> str | None:
    text = normalise(command_text)
    segments = [s for s in (strip_wrappers(part) for part in SEPARATORS.split(text)) if s]
    # sh -c and eval wrap a second command line; unwrap it once more.
    segments = [
        s2 for s in segments for s2 in (strip_wrappers(p) for p in SEPARATORS.split(s)) if s2
    ]
    active = [s for s in segments if not is_viewer(s)]
    whole = " ; ".join(active)

    for rule in rules:
        if rule.anchored:
            if any(rule.regex.search(s) for s in segments):
                return rule.label
        elif any(rule.regex.search(s) for s in active) or rule.regex.search(whole):
            return rule.label
    return None


def main() -> int:
    payload = json.load(sys.stdin)
    rules = load_rules()
    texts = collect_strings(payload.get("tool_input") or {})
    for text in texts:
        label = check(text, rules)
        if label:
            print(json.dumps({
                "decision": "block",
                "reason": f"Blocked by command blacklist: {label}. "
                          "Ask the user to run this themselves if it is really needed.",
            }))
            return 0
    print(json.dumps({"decision": "allow"}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
