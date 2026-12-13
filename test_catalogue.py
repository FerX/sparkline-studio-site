"""Catalogue links and both native demonstration projects."""
import hashlib
import json
from pathlib import Path
import re
import struct
import tempfile
import unittest
from unittest.mock import patch

import build


class CatalogueTests(unittest.TestCase):
    def test_project_keeps_legacy_targets_and_links_the_section_in_both_languages(self):
        sites = [build.Site(lang) for lang in build.LANGS]
        for site, section, old in zip(sites, ("architettura-e-test", "architecture-and-tests"),
                                      (("motore", "prestazioni"), ("engine", "performance"))):
            site.sites = sites
            site.simple("status")
            page = site.pages[site.path("status") + "index.html"]
            for anchor in (section, *old):
                self.assertEqual(page.count(f'id="{anchor}"'), 1)
            self.assertIn(f'href="#{section}"', page)
            for render in (site.menubar("", "home"), site.footer("", "home", "")):
                self.assertIn(f'href="{site.link("", "status")}#{section}"', render)

    def test_project_and_download_share_the_same_example(self):
        for lang in build.LANGS:
            site = build.Site(lang)
            here = site.path("status")
            html = site.architecture(here)
            path = site.root(here) + "static/examples/" + site.t["demo"]["file"]
            for body in (html, site.demo(here)):
                self.assertIn(f'href="{path}"', body)
                self.assertEqual(body.count('href="#petal"'), 16)
            self.assertIn(f'href="{site.link(here, "download")}#demo"', html)
            self.assertEqual(html.count('<details name="rosette"'), 3)
            self.assertEqual(html.count('<details name="rosette" open>'), 1)

    def test_download_revision_does_not_relabel_test_results(self):
        with patch.object(build, "REVISION", "999999"):
            for lang, separator in (("it", "."), ("en", ",")):
                site = build.Site(lang)
                html = site.architecture(site.path("status"))
                beta, sim = build.VERIFICATION["beta"], build.VERIFICATION["simulation"]
                self.assertNotIn("999999", html)
                self.assertIn(f'Beta {beta["revision"]}', html)
                self.assertIn(f'datetime="{beta["checked"]}"', html)
                current, history = html.split('<details class="simulator-tests">')
                self.assertIn(str(sim["revision"]), history)
                for value in (beta["workspace"], beta["scripts"]):
                    self.assertIn(f'<strong>{value:,}</strong>'.replace(",", separator), current)
                for value in (sim["stream_lines"], sim["session_lines"], sim["hold_cycles"]):
                    self.assertIn(f"{value:,}".replace(",", separator), history)

    def test_demo_tools_are_free_of_personal_checkout_paths(self):
        for path in (Path(__file__).parent / "tools").glob("*.py"):
            with self.subTest(path=path.name):
                self.assertFalse(re.search(r'/(Users|home)/[^/\s]+/', path.read_text(encoding="utf-8")))

    def test_command_names_are_paired_without_changing_the_link_language(self):
        sites = [build.Site(lang) for lang in build.LANGS]
        for site, alias, name in zip(sites, ("Duplicate", "Duplica"), ("Duplica", "Duplicate")):
            site.sites = sites
            listing = site.directory(site.path("features"))
            self.assertRegex(listing, f'data-alias="{alias}"><a href="[^"]+"><strong>{name}</strong>')
            self.assertEqual(listing.count('data-alias="'), 360)
        sites[1].areas[0]["group"][0]["features"].reverse()
        with self.assertRaisesRegex(ValueError, "translations"):
            sites[0].directory(sites[0].path("features"))

    def test_every_command_links_to_one_card_and_all_fragments_resolve(self):
        sites = [build.Site(lang) for lang in build.LANGS]
        for site in sites:
            site.sites = sites
            pages = site.build()
            listing = pages[site.path("features") + "index.html"]
            links = re.findall(r'href="([^"]+#cmd-[^"]+)"', listing)
            expected = sum(len(group["features"]) for a in site.areas for group in a["group"])
            self.assertEqual(len(links), expected)
            self.assertEqual(len(set(links)), expected)
            for url in links:
                path, fragment = url.split("#")
                page = (build.ROOT / site.path("features") / path / "index.html").resolve()
                self.assertEqual(pages[page.relative_to(build.ROOT).as_posix()].count(
                    f'id="{fragment}"'), 1)
            self.assertIn("<details><summary>", listing)
            self.assertIn('href="' + site.link(site.path("home"), "download") + '#demo"',
                          pages[site.path("home") + "index.html"])

    def test_missing_and_duplicate_targets_fail_the_build(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(build, "OUT", Path(folder).resolve()):
            (build.OUT / "index.html").touch()
            page = '<a href="#gone"></a><p id="a"></p><p id="a"></p>'
            self.assertEqual(build.check_links({"index.html": page}),
                             ["index.html: duplicate element ID", "index.html: #gone"])

    def test_demo_has_real_container_integrity_and_expected_objects(self):
        for lang in build.LANGS:
            file = build.Site(lang).t["demo"]["file"]
            data = (build.ROOT / "static/examples" / file).read_bytes()
            self.assertEqual(data[:8], b"SPARKPK5")
            self.assertEqual(struct.unpack("<II", data[8:16]), (len(data) - 48, 0))
            self.assertEqual(hashlib.sha256(data[48:]).digest(), data[16:48])
            document = json.loads(data[48:])["document"]
            self.assertEqual(document["pages"][0]["size"], [200, 200])
            self.assertEqual(len(document["objects"]), 54)
            self.assertEqual(len(document["layers"]), 3)
            self.assertEqual(document["linked_artwork"], [])
