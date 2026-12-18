#!/bin/sh
# Publish the built site: public/ becomes the next commit of the gh-pages
# branch, which GitHub Pages serves. Run it only on the operator's instruction.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
test -z "$(git -C "$root" status --porcelain)"
remote=$(git -C "$root" remote get-url origin)
test "$(git -C "$root" rev-parse HEAD)" = "$(git ls-remote "$remote" refs/heads/main | cut -f1)"
python3 "$root/build.py"
python3 "$root/tools/check-public-release.py"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp -R "$root/public/." "$work/"
cd "$work"
git init -q -b gh-pages
git fetch -q --no-tags --depth=1 "$remote" gh-pages
git reset -q --mixed FETCH_HEAD
git add -A
git diff --cached --quiet && exit 0
git -c user.name="$(git -C "$root" config user.name)" \
    -c user.email="$(git -C "$root" config user.email)" \
    commit -q -m "Publish the site at $(git -C "$root" rev-parse --short HEAD)"
git push -q "$remote" HEAD:refs/heads/gh-pages
echo "gh-pages updated"
if git cat-file -e "HEAD^:c695b63fa6f24192c59fbd2ac65252e5.txt" 2>/dev/null; then
    git diff --no-renames --name-only HEAD^ HEAD | python3 "$root/tools/indexnow.py"
fi
