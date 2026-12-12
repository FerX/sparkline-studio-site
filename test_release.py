import unittest
from unittest.mock import patch

import build
import release


def response():
    return dict(tag_name=release.TAG, html_url=release.PAGE, draft=False, prerelease=True,
                assets=[dict(name=name, digest="sha256:" + digest, state="uploaded",
                             browser_download_url=release.BASE + name)
                        for name, digest in release.DIGESTS.items()])


class DownloadTests(unittest.TestCase):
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
                        self.assertEqual(site.t["sources"]["pending"].replace(
                            "{revision}", release.REVISION) in page, assets is packages)
                    download = site.pages[site.path("download") + "index.html"]
                    for name in release.PACKAGES.values():
                        self.assertEqual(download.count(release.BASE + name), 1)
                    self.assertIn(release.PAGE, download)

    def test_bad_button_inventory(self):
        actions = build.Site("it").t["download"]["actions"]
        for invalid in [actions[1:], actions + [actions[0]], list(reversed(actions))]:
            with self.assertRaises(ValueError):
                release.validate_buttons(invalid)
