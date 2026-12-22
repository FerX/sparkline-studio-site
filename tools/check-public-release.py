"""Cross-check a local site build against public GitHub data, without credentials."""
import json
from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import release


def get(url):
    with urllib.request.urlopen(url, timeout=30) as response:
        return response.read()


def check():
    if (ROOT / "public" / "CNAME").read_text().strip() != release.SITE_DOMAIN:
        raise ValueError("Unexpected GitHub Pages domain")
    api = "https://api.github.com/repos/FerX/sparkline-studio"
    releases = json.loads(get(api + "/releases?per_page=30"))
    current = next(r for r in releases if not r["draft"] and not r["prerelease"])
    release.verify(current)
    tag = json.loads(get(api + "/git/ref/tags/" + release.TAG))
    if tag["object"]["sha"] != release.SOURCE_COMMIT:
        raise ValueError("Check the source tag against the compilation receipts")
    raw = "https://raw.githubusercontent.com/FerX/sparkline-studio/"
    beta = json.loads(get(api + "/releases/tags/" + release.BETA_TAG))
    if beta["tag_name"] != release.BETA_TAG:
        raise ValueError("Unexpected beta release tag")
    if beta["draft"] or not beta["prerelease"] or beta["html_url"] != release.BETA_PAGE:
        raise ValueError("Expected a published beta")
    ref = json.loads(get(api + "/git/ref/tags/" + release.BETA_TAG))
    if ref["object"]["sha"] != release.BETA_COMMIT:
        raise ValueError("Unexpected beta commit")
    for ref, revision in ((release.SOURCE_COMMIT, release.REVISION),
                          (release.BETA_COMMIT, release.BETA_REVISION),
                          ("main", release.BETA_REVISION)):
        base = raw + ref + "/"
        if get(base + "BUILD_REVISION").decode().strip() != revision:
            raise ValueError(f"Different build revision at {ref}")
        if 'license = "AGPL-3.0-only"' not in get(base + "Cargo.toml").decode().split("[workspace]")[0]:
            raise ValueError(f"Unexpected license at {ref}")
    for page in ("download", "en/download", "progetto", "en/project"):
        html = (ROOT / "public" / page / "index.html").read_text()
        if release.SOURCE_URL not in html or "AGPL-3.0-only" not in html:
            raise ValueError(f"Missing license or source URL on {page}")
        if page.endswith("download"):
            if html.count(f'href="{release.BETA_PAGE}"') != 1:
                raise ValueError(f"Missing or duplicate beta link on {page}")
            for name in release.DOWNLOADS.values():
                if html.count(f'href="{release.BASE}{name}"') != 1:
                    raise ValueError(f"Missing or duplicate {name} on {page}")
    print(f"{release.TAG} matches the published tag, license and {len(current['assets'])} assets")


if __name__ == "__main__":
    check()
