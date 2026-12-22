"""One offline download inventory, checked separately against GitHub release data."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
REPO = "https://github.com/FerX/sparkline-studio"
SITE_DOMAIN = "sparkline.studio"
REVISION = (ROOT / "APP_REVISION").read_text().strip()
if not re.fullmatch(r"[1-9][0-9]*", REVISION):
    raise ValueError("Invalid APP_REVISION")
BETA_REVISION = "830"
BETA_TAG = f"v0.2.1-beta.{BETA_REVISION}"
BETA_PAGE = f"{REPO}/releases/tag/{BETA_TAG}"
BETA_COMMIT = "996ec69ab96f805b5eeef794f857ac313ea55885"
TAG = "v0.2.0"
PAGE = f"{REPO}/releases/tag/{TAG}"
BASE = f"{REPO}/releases/download/{TAG}/"
PACKAGES = {
    "mac-arm": f"SparkLine-Studio-macOS-arm64-{REVISION}.dmg",
    "mac-intel": f"SparkLine-Studio-macOS-x86_64-{REVISION}.dmg",
    "windows": f"SparkLine-Studio-Windows-x64-{REVISION}.zip",
    "linux-x64": f"SparkLine-Studio-Linux-x86_64-{REVISION}.tar.gz",
    "linux-arm": f"SparkLine-Studio-Linux-aarch64-{REVISION}.tar.gz",
}
INSTALLERS = {
    "win-setup": f"SparkLine-Studio-Windows-x64-{REVISION}-Setup.exe",
    "deb-x64": f"sparkline-studio_{TAG[1:]}-{REVISION}_amd64.deb",
    "deb-arm": f"sparkline-studio_{TAG[1:]}-{REVISION}_arm64.deb",
}
PORTABLE = {
    "mac-arm-zip": f"SparkLine-Studio-macOS-arm64-{REVISION}-Portable.zip",
    "mac-intel-zip": f"SparkLine-Studio-macOS-x86_64-{REVISION}-Portable.zip",
    "win-zip": f"SparkLine-Studio-Windows-x64-{REVISION}-Portable.zip",
    "app-x64": f"SparkLine-Studio-Linux-x86_64-{REVISION}.AppImage",
    "app-arm": f"SparkLine-Studio-Linux-aarch64-{REVISION}.AppImage",
}
PROOFS = {"SHA256SUMS", "SHA256SUMS.sig", "SparkLine-public.pem"}
DOWNLOADS = {**PACKAGES, **INSTALLERS, **PORTABLE}
SOURCE_COMMIT = "3b1b40bf9281c26517627760ff94fdb243135780"
SOURCE_URL = f"{REPO}/tree/{TAG}"
SOURCE = f"SparkLine-Studio-source-{REVISION}.tar.gz"


def inventory(digests):
    """Only recognize a matching source archive, never GitHub's automatic tag archive."""
    names = set(PACKAGES.values())
    if SOURCE in digests:
        names.add(SOURCE)
    expected = names | {name + ".sha256" for name in names}
    expected.update(INSTALLERS.values())
    expected.update(PORTABLE.values())
    if set(digests) != expected | PROOFS:
        raise ValueError(f"Missing, extra or mismatched assets for {TAG}")
    if not all(re.fullmatch(r"[a-f0-9]{64}", digest) for digest in digests.values()):
        raise ValueError("Invalid asset digest")
    return digests


def checked_inventory(digests, review):
    """Make source links conditional on the same reviewed package set."""
    inventory(digests)
    if SOURCE not in digests:
        if review is not None:
            raise ValueError("Stale source review without a source archive")
        return digests
    if not review or review.get("revision") != int(REVISION) or review.get("assets") != digests:
        raise ValueError("Missing or stale source review")
    if (not re.fullmatch(r"[a-f0-9]{40,64}", review.get("tree", ""))
            or not 0 < review.get("input_count", 0) <= review.get("files", 0)):
        raise ValueError("Incomplete source inventory")
    receipts = review.get("packages", [])
    if (len(receipts) != len(PACKAGES)
            or {item["name"] for item in receipts} != set(PACKAGES.values())
            or any(item["sha256"] != digests[item["name"]] or item["payloads"] <= 0
                   or not re.fullmatch(r"[a-f0-9]{40,64}", item["source_commit"])
                   for item in receipts)):
        raise ValueError("Wrong package receipts for the source archive")
    return digests


review_file = ROOT / "release-source.json"
DIGESTS = checked_inventory(json.loads((ROOT / "release-assets.json").read_text()),
                            json.loads(review_file.read_text()) if review_file.exists() else None)


def update_inventory(digests):
    """Update payloads are verified separately from manual download links."""
    expected = {f"SparkLine-Update-{target}-{REVISION}.{ext}"
                for target in ("macOS-arm64", "macOS-x86_64", "Windows-x64",
                               "Linux-aarch64", "Linux-x86_64")
                for ext in ("json", "zip")}
    if not isinstance(digests, dict) or set(digests) != expected or not all(
            isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value)
            for value in digests.values()):
        raise ValueError(f"Incomplete or invalid signed update inventory for {TAG}")
    return digests


update_file = ROOT / "update-assets.json"
UPDATES = update_inventory(json.loads(update_file.read_text())) if update_file.exists() else {}


def validate_buttons(actions):
    targets = [a["href"][5:] for a in actions if a["href"].startswith("@get:")]
    if targets != ["mac-arm", "mac-intel", *INSTALLERS]:
        raise ValueError("Download buttons must match the five platform keys in order")


def check_local(path, digests):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing local file or symlink: {path.name}")
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digests[path.name]:
            raise ValueError(f"Local digest mismatch: {path.name}")
    if path.name.endswith(".sha256"):
        archive = path.name.removesuffix(".sha256")
        if path.read_text().split() != [digests[archive], archive]:
            raise ValueError(f"Wrong checksum contents: {path.name}")


def verify(response, directory=None):
    if (response["tag_name"] != TAG or response["html_url"] != PAGE
            or response["draft"] or response["prerelease"]):
        raise ValueError(f"Expected published stable release {TAG}")
    expected = {**DIGESTS, **UPDATES}
    seen = set()
    for asset in response["assets"]:
        name = asset["name"]
        if (name not in expected or name in seen or asset["state"] != "uploaded"
                or asset["browser_download_url"] != BASE + name
                or asset["digest"] != "sha256:" + expected[name]):
            raise ValueError(f"Unexpected or modified asset: {name}")
        seen.add(name)
    if seen != set(expected):
        raise ValueError(f"Missing assets: {sorted(set(expected) - seen)}")
    if directory:
        for name in expected:
            check_local(directory / name, expected)


def readme_section():
    site = f"https://{SITE_DOMAIN}/"
    lines = [
        "# SparkLine Studio", "",
        f"[Download {TAG}]({PAGE}) · [User guide]({site}en/) · [Source]({SOURCE_URL})",
        f"[Guida italiana]({site}) · [Sorgenti]({SOURCE_URL})", "",
        "AGPL-3.0-only · [Component licenses](NOTICE.md)", "",
        "## Downloads", "",
        "Choose macOS Intel or Apple Silicon, Windows x64, or Linux x86_64 or ARM64.", "",
    ]
    lines.extend(f"- [{name}]({BASE}{name})" for name in sorted(DIGESTS))
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("response", type=Path, help="GitHub release API response JSON")
    parser.add_argument("--archives", type=Path, help="Local archives and checksum files")
    parser.add_argument("--readme", action="store_true", help="Print a draft for the distribution repository")
    args = parser.parse_args()
    verify(json.loads(args.response.read_text()), args.archives)
    print(readme_section() if args.readme else f"{TAG}: {len(DIGESTS) + len(UPDATES)} assets verified")
