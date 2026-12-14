# SparkLine Studio website

English · [Italiano](README.it.md)

[Visit the guide](https://ferx.github.io/sparkline-studio-site/en/) · [Application source](https://github.com/FerX/sparkline-studio) · [Downloads](https://github.com/FerX/sparkline-studio/releases)

The static site includes a bilingual feature catalog, example projects and
download links. Use Python 3.11 or newer. Building the site works offline
and requires no application checkout or third-party Python packages.

```sh
python3 build.py --serve
```

Open [the English preview](http://localhost:4173/en/) or
[the Italian preview](http://localhost:4173/). Edit the matching files under
`content/en` and `content/it`. Generated pages live in `public/`.

## Release checks

```sh
python3 build.py --pending
python3 -B -m unittest discover
python3 tools/check-public-release.py
```

The last command needs network access. It checks the public beta, source tag,
application license, release digests and manual download links. Update
`APP_REVISION`, the release metadata in `release.py`, the two asset inventories
and the measured test results in `content/verification.toml` for each release.
Use the commit in the build receipts. Never infer test results from a version number.

Maintainers publish only after pushing the reviewed site to main.
`tools/pages.sh` repeats release checks and fast-forwards the existing
gh-pages branch. Keep screenshots synthetic and check them for private details.
