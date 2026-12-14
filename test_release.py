import copy
import hashlib
import io
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

import build
import release
import review_source


def response():
    return dict(tag_name=release.TAG, html_url=release.PAGE, draft=False, prerelease=True,
                assets=[dict(name=name, digest="sha256:" + digest, state="uploaded",
                             browser_download_url=release.BASE + name)
                        for name, digest in {**release.DIGESTS, **release.UPDATES}.items()])


class DownloadTests(unittest.TestCase):
    def test_distribution_readme_covers_both_languages_and_only_reviewed_assets(self):
        packages = {n: v for n, v in release.DIGESTS.items() if not n.startswith(release.SOURCE)}
        for sources in (False, True):
            assets = packages.copy()
            if sources:
                assets.update({release.SOURCE: '1' * 64, release.SOURCE + '.sha256': '2' * 64})
            with patch.object(release, "DIGESTS", assets):
                result = release.readme_section()
            self.assertIn("macOS Intel", result)
            self.assertIn("https://ferx.github.io/sparkline-studio-site/)", result)
            self.assertIn("https://ferx.github.io/sparkline-studio-site/en/)", result)
            self.assertIn(release.SOURCE_URL, result)
            self.assertIn("AGPL-3.0-only", result)
            self.assertEqual(result.count(release.BASE), len(assets))
            for name in assets:
                self.assertEqual(result.count(f']({release.BASE}{name})'), 1)

    def test_source_links_require_matching_receipts_and_archive_pair(self):
        packages = {k: v for k, v in release.DIGESTS.items() if not k.startswith(release.SOURCE)}
        assets = {**packages, release.SOURCE: "1" * 64, release.SOURCE + ".sha256": "2" * 64}
        proof = dict(revision=int(release.REVISION), files=12, input_count=10, tree="1" * 40,
                     assets=assets, packages=[dict(name=n, sha256=assets[n], payloads=1,
                                                  source_commit="a" * 40)
                                             for n in release.PACKAGES.values()])
        self.assertEqual(release.checked_inventory(assets, proof), assets)
        changed = copy.deepcopy(proof)
        changed["packages"][1]["sha256"] = "0" * 64
        for inventory, review in [(packages, proof), (assets, None), (assets, changed),
                                  (assets, dict(proof, input_count=0)),
                                  (assets, dict(proof, packages=proof["packages"][:-1])),
                                  ({**assets, release.SOURCE: "b" * 64}, proof)]:
            with self.assertRaises(ValueError):
                release.checked_inventory(inventory, review)

    def test_wrong_local_checksum_even_when_its_digest_matches(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / (release.SOURCE + ".sha256")
            path.write_text("a" * 64 + "  wrong.tar.gz\n")
            with self.assertRaisesRegex(ValueError, "checksum contents"):
                release.check_local(path, {path.name: hashlib.sha256(path.read_bytes()).hexdigest(),
                                           release.SOURCE: "a" * 64})

    def test_source_checks_bytes_mode_members_and_dirty_tree_without_extraction(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work) / "checkout"
            root.mkdir()
            review_source.git(root, "init", "-q", "--template=")
            (root / "reference").write_bytes(b"sample")
            review_source.git(root, "add", "reference")
            review_source.git(root, "-c", "user.name=Local", "-c", "user.email=test@example.invalid",
                              "-c", "core.hooksPath=/dev/null", "commit", "--no-gpg-sign", "-qm", "Test")
            archive = root.parent / "sample.tar.gz"
            def write(names, data=b"sample", mode=0o644):
                with tarfile.open(archive, "w:gz") as tar:
                    for name in names:
                        member = tarfile.TarInfo(name)
                        member.size, member.mode = len(data), mode
                        tar.addfile(member, io.BytesIO(data))
            write(["reference"])
            self.assertEqual(review_source.compare_archive(root, archive)[1], 1)
            for entries, data, mode in [([], b"", 0o644), (["reference"], b"broken", 0o644),
                                        (["reference"], b"sample", 0o755),
                                        (["reference"] * 2, b"sample", 0o644),
                                        (["reference", "../extra"], b"sample", 0o644)]:
                write(entries, data, mode)
                with self.assertRaises(ValueError):
                    review_source.compare_archive(root, archive)
            self.assertFalse((root.parent / "extra").exists())
            write(["reference"])
            (root / "reference").write_bytes(b"dirty")
            with self.assertRaisesRegex(ValueError, "clean"):
                review_source.compare_archive(root, archive)

    def test_signed_updates_require_all_targets_and_stay_out_of_downloads(self):
        assets = {f"SparkLine-Update-{target}-{release.REVISION}.{ext}": "a" * 64
                  for target in ("macOS-arm64", "macOS-x86_64", "Windows-x64",
                                 "Linux-aarch64", "Linux-x86_64")
                  for ext in ("json", "zip")}
        with patch.object(release, "UPDATES", release.update_inventory(assets)):
            release.verify(response())
            self.assertNotIn("SparkLine-Update", release.readme_section())
            data = response()
            data["assets"][-1]["digest"] = "sha256:" + "0" * 64
            with self.assertRaises(ValueError):
                release.verify(data)
            data["assets"].pop()
            with self.assertRaises(ValueError):
                release.verify(data)
        assets.popitem()
        with self.assertRaises(ValueError):
            release.update_inventory(assets)

    def test_exact_release(self):
        release.verify(response())
        for key in ("tag_name", "draft", "prerelease", "html_url"):
            data = response()
            data[key] = not data[key]
            with self.assertRaises(ValueError):
                release.verify(data)
        for key in ("digest", "state", "browser_download_url", "name"):
            data = response()
            data["assets"][0][key] = "incorrect"
            with self.assertRaises(ValueError):
                release.verify(data)
        data = response()
        data["assets"].pop()
        with self.assertRaises(ValueError):
            release.verify(data)

    def test_inventory_and_sources(self):
        packages = {key: value for key, value in release.DIGESTS.items()
                    if not key.startswith(release.SOURCE)}
        archive = {**packages, release.SOURCE: "a" * 64}
        with self.assertRaises(ValueError):
            release.inventory(archive)
        sources = release.inventory({**archive, release.SOURCE + ".sha256": "b" * 64})
        for lang in build.LANGS:
            for assets in (packages, sources):
                with patch.object(release, "DIGESTS", assets):
                    site = build.Site(lang)
                    site.simple("download")
                    site.simple("status")
                    for page in site.pages.values():
                        self.assertEqual(release.BASE + release.SOURCE in page, assets is sources)
                        self.assertEqual(release.SOURCE_URL in page, assets is packages)
                        self.assertIn("AGPL-3.0-only", page)
                        self.assertNotIn("SparkLine-Update-", page)
                    download = site.pages[site.path("download") + "index.html"]
                    for name in release.DOWNLOADS.values():
                        self.assertEqual(download.count(release.BASE + name + '"'), 1)
                    self.assertIn(release.PAGE, download)

    def test_bad_button_inventory(self):
        actions = build.Site("it").t["download"]["actions"]
        for invalid in [actions[1:], actions + [actions[0]], list(reversed(actions))]:
            with self.assertRaises(ValueError):
                release.validate_buttons(invalid)
