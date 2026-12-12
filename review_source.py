"""Verify a local source archive against a clean app snapshot and the five packages."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile

import release


def git(checkout, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.check_output(["git", *args], cwd=checkout, env=env)


def compare_archive(checkout, archive):
    if (git(checkout, "status", "--porcelain") or
            Path(git(checkout, "rev-parse", "--show-toplevel").decode().strip()).resolve()
            != checkout.resolve()):
        raise ValueError("Expected the root of a clean source checkout")
    tree = git(checkout, "rev-parse", "HEAD^{tree}").decode().strip()
    files = {}
    directories = set()
    for row in git(checkout, "ls-tree", "-r", "-z", tree).split(b"\0"):
        if not row:
            continue
        meta, name = row.decode().split("\t", 1)
        mode, kind, oid = meta.split()
        if kind != "blob" or mode not in ("100644", "100755"):
            raise ValueError(f"Unsupported source entry: {name}")
        files[name] = (mode == "100755", oid)
        directories.update(str(d) for d in Path(name).parents if str(d) != ".")
    count = len(files)
    with tarfile.open(archive, "r:gz") as source:
        for entry in source:
            if entry.isdir() and entry.name in directories:
                directories.remove(entry.name)
                continue
            if not entry.isfile() or entry.name not in files:
                raise ValueError(f"Unexpected source entry: {entry.name}")
            executable, oid = files.pop(entry.name)
            path = checkout / entry.name
            if (entry.size != path.stat().st_size or bool(entry.mode & 0o111) != executable
                    or entry.mode & 0o7000):
                raise ValueError(f"Source size or mode mismatch: {entry.name}")
            blob = hashlib.new("sha1" if len(oid) == 40 else "sha256")
            blob.update(f"blob {entry.size}\0".encode())
            with source.extractfile(entry) as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    blob.update(block)
            if blob.hexdigest() != oid:
                raise ValueError(f"Changed source bytes: {entry.name}")
    if files:
        raise ValueError("Incomplete source archive")
    return tree, count


def review(checkout, archive, app, archives):
    if archive.name != release.SOURCE or (checkout / "BUILD_REVISION").read_text().strip() != release.REVISION:
        raise ValueError("Source revision mismatch")
    assets = dict(release.DIGESTS)
    paths = (archive, archive.with_name(archive.name + ".sha256"))
    for path in paths:
        with path.open("rb") as stream:
            assets[path.name] = hashlib.file_digest(stream, "sha256").hexdigest()
    for path in paths:
        release.check_local(path, assets)
    tree, files = compare_archive(checkout, archive)
    # Use the development verifier, never run scripts supplied by an archive.
    output = subprocess.check_output([
        sys.executable, "-B", str(app / "scripts/verify_release.py"),
        "--directory", str(archives), "--source", str(checkout),
        "--assets", str(release.ROOT / "release-assets.json")])
    report = dict(json.loads(output), tree=tree, files=files, assets=assets)
    release.checked_inventory(assets, report)
    if git(checkout, "status", "--porcelain") or git(checkout, "rev-parse", "HEAD^{tree}").decode().strip() != tree:
        raise ValueError("Source changed during verification")
    for path in paths:
        release.check_local(path, assets)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("app", "checkout", "archive", "archives"):
        parser.add_argument("--" + option, type=Path, required=True)
    print(json.dumps(review(**vars(parser.parse_args())), indent=2))
