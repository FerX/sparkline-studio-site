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
    if targets != list(PACKAGES):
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
            or response["draft"] or not response["prerelease"]):
        raise ValueError(f"Expected published beta {TAG}")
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
    site = "https://ferx.github.io/sparkline-studio-site/"
    available = SOURCE in DIGESTS
    lines = [
        "# SparkLine Studio", "",
        "SparkLine Studio è un’applicazione desktop per disegnare, progettare scatole, "
        "disporre i pezzi sul foglio e visualizzare l’anteprima di lavorazioni con controller GRBL.", "",
        f"La [beta {REVISION}]({PAGE}) è in sviluppo. Le verifiche sui sistemi operativi e "
        f"sui dispositivi sono in corso. Consulta la [guida alle funzioni]({site}) o segnala "
        f"i problemi ordinari nelle [Issues]({REPO}/issues). Evita di pubblicare progetti "
        "riservati, dati personali o dettagli di vulnerabilità.", "",
        (f"L’archivio qui sotto contiene i sorgenti corrispondenti ai cinque pacchetti della beta {REVISION}."
         if available else f"I sorgenti della beta {REVISION} non sono ancora disponibili in questo repository."),
        "", "## English", "",
        "SparkLine Studio is a desktop application for drawing, designing boxes, nesting parts "
        "and previewing jobs for GRBL controllers.", "",
        f"[Beta {REVISION}]({PAGE}) is under development. Operating system and device testing is ongoing. "
        f"See the [feature guide]({site}en/) and use [Issues]({REPO}/issues) for ordinary bugs. "
        "Keep private projects, personal information and vulnerability details out of public reports.", "",
        (f"The archive below contains the sources corresponding to the five beta {REVISION} packages."
         if available else f"The sources for beta {REVISION} are not yet available in this repository."),
        "", f"## Download · {TAG}", "",
        "| Sistema / System | File | Impronta / Checksum |", "| --- | --- | --- |",
    ]
    systems = {"mac-arm": "macOS Apple Silicon", "mac-intel": "macOS Intel", "windows": "Windows x64",
               "linux-x64": "Linux x86_64", "linux-arm": "Linux ARM64"}
    rows = [(systems[key], name) for key, name in PACKAGES.items()]
    if available:
        rows.append(("Sorgenti / Sources", SOURCE))
    for label, name in rows:
        lines.append(f"| {label} | [{name}]({BASE}{name}) | [SHA-256]({BASE}{name}.sha256) |")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("response", type=Path, help="GitHub release API response JSON")
    parser.add_argument("--archives", type=Path, help="Local archives and checksum files")
    parser.add_argument("--readme", action="store_true", help="Print a draft for the distribution repository")
    args = parser.parse_args()
    verify(json.loads(args.response.read_text()), args.archives)
    print(readme_section() if args.readme else f"{TAG}: {len(DIGESTS) + len(UPDATES)} assets verified")
