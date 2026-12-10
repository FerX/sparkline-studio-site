#!/bin/sh
# Publish the built site: public/ becomes the single commit of the gh-pages
# branch, which GitHub Pages serves. Run it only on the operator's instruction.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
python3 "$root/build.py"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp -R "$root/public/." "$work/"
cd "$work"
git init -q -b gh-pages
git add -A
git -c user.name="$(git -C "$root" config user.name)" \
    -c user.email="$(git -C "$root" config user.email)" \
    commit -q -m "Publish the site at $(git -C "$root" rev-parse --short HEAD)"
git push -q --force "$(git -C "$root" remote get-url origin)" gh-pages
echo "gh-pages updated"
