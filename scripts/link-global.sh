#!/usr/bin/env bash
# Link every skill in this repository into the global OpenCode skills directory, and the
# hooks plugin into the global OpenCode plugins directory: hooks/opencode2/ as phdorp-skills
# (OpenCode 2 loads directories) and hooks/opencode.js as phdorp-skills.js (OpenCode 1).
# Existing links are replaced; real directories are never touched.
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source_dir="$repo_root/skills"
target_dir="${OPENCODE_SKILLS_DIR:-$HOME/.config/opencode/skills}"

mkdir -p "$target_dir"

for skill_dir in "$source_dir"/*/; do
  [ -f "$skill_dir/SKILL.md" ] || continue
  name="$(basename "$skill_dir")"
  target="$target_dir/$name"

  if [ -L "$target" ]; then
    rm "$target"
  elif [ -e "$target" ]; then
    echo "skip $name: $target exists and is not a symlink" >&2
    continue
  fi

  ln -s "$skill_dir" "$target"
  echo "linked $name -> $target"
done

# Link the hooks plugin, which runs hooks/*.py under OpenCode.
plugin_dir="${OPENCODE_PLUGINS_DIR:-$HOME/.config/opencode/plugins}"
mkdir -p "$plugin_dir"
link_plugin() {  # link_plugin <source> <link name>
  local plugin="$plugin_dir/$2"
  if [ -L "$plugin" ]; then
    rm "$plugin"
  fi
  if [ -e "$plugin" ]; then
    echo "skip hooks plugin: $plugin exists and is not a symlink" >&2
  else
    ln -s "$1" "$plugin"
    echo "linked hooks plugin -> $plugin"
  fi
}
link_plugin "$repo_root/hooks/opencode2" phdorp-skills
link_plugin "$repo_root/hooks/opencode.js" phdorp-skills.js
