#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONTROL_FILE="$ROOT_DIR/DEBIAN/control"

package_name="$(awk '/^Package:[[:space:]]*/ { print $2; exit }' "$CONTROL_FILE")"
package_version="$(awk '/^Version:[[:space:]]*/ { print $2; exit }' "$CONTROL_FILE")"

if [[ -z "$package_name" || -z "$package_version" ]]; then
    echo "Unable to read package name or version from $CONTROL_FILE" >&2
    exit 1
fi

mkdir -p "$ROOT_DIR/dist"
output="$ROOT_DIR/dist/${package_name}-${package_version}.deb"

rm -f "$output"

stage_dir="$(mktemp -d)"
trap 'rm -rf "$stage_dir"' EXIT

cp -a "$ROOT_DIR/DEBIAN" "$stage_dir/DEBIAN"
if [[ -d "$ROOT_DIR/usr" ]]; then
    cp -a "$ROOT_DIR/usr" "$stage_dir/usr"
fi

chmod 0755 "$stage_dir/DEBIAN/postinst" "$stage_dir/DEBIAN/prerm"
dpkg-deb --build --root-owner-group "$stage_dir" "$output"

echo "Built $output"
