"""One offline download inventory, checked separately against GitHub release data."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
REPO = "https://github.com/FerX/sparkline-studio"
REVISION = (ROOT / "APP_REVISION").read_text().strip()
if not re.fullmatch(r"[1-9][0-9]*", REVISION):
    raise ValueError("Invalid APP_REVISION")
TAG = f"v0.1.0-beta.{REVISION}"
PAGE = f"{REPO}/releases/tag/{TAG}"
BASE = f"{REPO}/releases/download/{TAG}/"
PACKAGES = {
    "mac-arm": f"SparkLine-Studio-macOS-arm64-{REVISION}.dmg",
    "mac-intel": f"SparkLine-Studio-macOS-x86_64-{REVISION}.dmg",
    "windows": f"SparkLine-Studio-Windows-x64-{REVISION}.zip",
    "linux-x64": f"SparkLine-Studio-Linux-x86_64-{REVISION}.tar.gz",
    "linux-arm": f"SparkLine-Studio-Linux-aarch64-{REVISION}.tar.gz",
}
SOURCE = f"SparkLine-Studio-source-{REVISION}.tar.gz"


def inventory(digests):
    """Only recognize a matching source archive, never GitHub's automatic tag archive."""
    names = set(PACKAGES.values())
    if SOURCE in digests:
        names.add(SOURCE)
    if set(digests) != names | {name + ".sha256" for name in names}:
        raise ValueError(f"Missing, extra or mismatched assets for {TAG}")
    if not all(re.fullmatch(r"[a-f0-9]{64}", digest) for digest in digests.values()):
        raise ValueError("Invalid asset digest")
    return digests


DIGESTS = inventory(json.loads((ROOT / "release-assets.json").read_text()))


def validate_buttons(actions):
    targets = [a["href"][5:] for a in actions if a["href"].startswith("@get:")]
    if targets != list(PACKAGES):
        raise ValueError("Download buttons must match the five platform keys in order")


def verify(response, directory=None):
    if (response["tag_name"] != TAG or response["html_url"] != PAGE
            or response["draft"] or not response["prerelease"]):
        raise ValueError(f"Expected published beta {TAG}")
    seen = set()
    for asset in response["assets"]:
        name = asset["name"]
        if (name not in DIGESTS or name in seen or asset["state"] != "uploaded"
                or asset["browser_download_url"] != BASE + name
                or asset["digest"] != "sha256:" + DIGESTS[name]):
            raise ValueError(f"Unexpected or modified asset: {name}")
        seen.add(name)
    if seen != set(DIGESTS):
        raise ValueError(f"Missing assets: {sorted(set(DIGESTS) - seen)}")
    if directory:
        for name, digest in DIGESTS.items():
            path = directory / name
            with path.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                    raise ValueError(f"Local digest mismatch: {name}")
            if name.endswith(".sha256"):
                archive = name.removesuffix(".sha256")
                if path.read_text().split() != [DIGESTS[archive], archive]:
                    raise ValueError(f"Wrong checksum contents: {name}")


def readme_section():
    lines = [f"## [SparkLine Studio · {TAG}]({PAGE})", "",
             "macOS Apple Silicon and Intel, Windows x64, Linux x86_64 and ARM64.", ""]
    names = list(PACKAGES.values())
    if SOURCE in DIGESTS:
        names.append(SOURCE)
    else:
        lines.extend(["Corresponding application sources are not yet available here.", ""])
    for name in names:
        lines.append(f"- [{name}]({BASE}{name}) · [SHA-256]({BASE}{name}.sha256)")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("response", type=Path, help="GitHub release API response JSON")
    parser.add_argument("--archives", type=Path, help="Local archives and checksum files")
    parser.add_argument("--readme", action="store_true", help="Print a draft for the distribution repository")
    args = parser.parse_args()
    verify(json.loads(args.response.read_text()), args.archives)
    print(readme_section() if args.readme else f"{TAG}: {len(DIGESTS)} assets verified")
