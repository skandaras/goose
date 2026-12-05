#!/usr/bin/env bash
# Installs this fork's user-level pieces:
#   - the command-blacklist hook plugin into ~/.agents/plugins/ (applies to every project)
#   - the goose-rofi launcher script into ~/.local/bin/
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
plugins_dir="${HOME}/.agents/plugins"
bin_dir="${HOME}/.local/bin"

command -v python3 >/dev/null || { echo "python3 is required by the command-blacklist hook" >&2; exit 1; }

mkdir -p "$plugins_dir" "$bin_dir"

target="$plugins_dir/command-blacklist"
staging="$(mktemp -d "$plugins_dir/.command-blacklist.XXXXXX")"
cp -R "$here/plugins/command-blacklist/." "$staging/"
if [[ -e "$target/blacklist.txt" && "${1:-}" != "--reset-blacklist" ]]; then
  cp "$target/blacklist.txt" "$staging/blacklist.txt"
  echo "Kept your existing blacklist.txt (pass --reset-blacklist to replace it)."
fi
rm -rf "$target.old"
[[ -e "$target" ]] && mv "$target" "$target.old"
mv "$staging" "$target"
rm -rf "$target.old"
echo "Installed hook plugin: $target"

rm -f "$bin_dir/goose-rofi"
cp "$here/bin/goose-rofi" "$bin_dir/goose-rofi"
chmod +x "$bin_dir/goose-rofi"
echo "Installed launcher script: $bin_dir/goose-rofi"

"$target/tests/run.sh" | tail -1
