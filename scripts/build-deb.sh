#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
package_root="$project_dir/build/testgame-checkers_1.0.0_all"
output_dir="$project_dir/dist"

rm -rf "$package_root"
mkdir -p \
  "$package_root/DEBIAN" \
  "$package_root/usr/games" \
  "$package_root/usr/share/applications" \
  "$package_root/usr/share/icons/hicolor/scalable/apps" \
  "$package_root/usr/share/doc/testgame-checkers"

install -m 0644 "$project_dir/packaging/control" "$package_root/DEBIAN/control"
install -m 0755 "$project_dir/checkers.py" "$package_root/usr/games/testgame-checkers"
install -m 0644 "$project_dir/packaging/testgame-checkers.desktop" \
  "$package_root/usr/share/applications/testgame-checkers.desktop"
install -m 0644 "$project_dir/packaging/testgame-checkers.svg" \
  "$package_root/usr/share/icons/hicolor/scalable/apps/testgame-checkers.svg"
install -m 0644 "$project_dir/README.md" \
  "$package_root/usr/share/doc/testgame-checkers/README.md"
install -m 0644 "$project_dir/LICENSE" \
  "$package_root/usr/share/doc/testgame-checkers/copyright"

mkdir -p "$output_dir"
dpkg-deb --root-owner-group --build "$package_root" \
  "$output_dir/testgame-checkers_1.0.0_all.deb"
