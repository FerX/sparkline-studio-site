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
                beta, sim = build.VERIFICATION["release"], build.VERIFICATION["simulation"]
                self.assertNotIn("999999", html)
                self.assertIn(f'Build {beta["revision"]}', html)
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
            self.assertEqual(listing.count('data-alias="'), 383)
            for it, en in (("Backup del profilo", "Profile backups"),
                           ("Foto del piano e ricalco", "Work surface photos and tracing"),
                           ("Nesting su scarto", "Nest on scrap")):
                local, other = (it, en) if site.lang == "it" else (en, it)
                self.assertRegex(listing, f'data-alias="{other}"><a href="[^"]+#[^"]+"><strong>{local}</strong>')
        sites[1].areas[0]["group"][0]["features"].reverse()
        with self.assertRaisesRegex(ValueError, "translations"):
            sites[0].directory(sites[0].path("features"))

    def test_feature_availability_follows_download_revision_in_both_languages(self):
        for lang in build.LANGS:
            site = build.Site(lang)
            here = site.path("features")
            with patch.object(build, "REVISION", "783"):
                pages = site.build()
                news = site.updates(here)
                self.assertIn(news, pages[here + "index.html"])
                for page in ("home", "download"):
                    self.assertIn(site.updates_link(site.path(page)), pages[site.path(page) + "index.html"])
                links = re.findall(r'href="([^"]+#cmd-[^"]+)"', news)
                self.assertEqual(len(set(links)), 21)
                self.assertIn(site.t["updates"]["windows"], news)
                self.assertIn("793", news)
                html = "".join(pages.values())
                self.assertEqual(html.count('class="guide-preview"'), 4)
                for image in ("panel", "travel", "cube", "air"):
                    self.assertEqual(html.count(build.stamped(f"static/img/guide/{image}.webp")), 2)
                listing = site.directory(here)
                self.assertTrue(all(f'href="{link}"' in listing for link in links))
                self.assertEqual(listing.count('class="in-development"'), 16)
                self.assertEqual(sum(body.count('class="in-development"')
                                     for page, body in pages.items() if page != here + "index.html"), 16)
            with patch.object(build, "REVISION", "791"):
                self.assertEqual(site.directory(here).count('class="in-development"'), 5)
            with patch.object(build, "REVISION", "792"):
                self.assertNotIn('class="in-development"', site.directory(here))
                self.assertNotIn(site.t["updates"]["preview"], site.updates(here))
                self.assertTrue(all(f'href="{link}"' in site.updates(here) for link in links))

    def test_update_pictures_have_localised_captions_and_both_themes(self):
        for lang in build.LANGS:
            site = build.Site(lang)
            names = set()
            tours = 0
            for area in site.areas:
                here = site.path("features", area["slug"])
                for group in area["group"]:
                    for item in group["features"]:
                        if "since" not in item:
                            continue
                        picture = site.command_picture(here, item)
                        frames = item.get("steps", [item])
                        if "steps" in item:
                            tours += 1
                            self.assertEqual(len(frames), 3)
                            self.assertIn('class="walkthrough-bar" hidden', picture)
                            self.assertIn(site.t["features"]["play_steps"], picture)
                            self.assertEqual(picture.count("<figcaption"), len(frames))
                            for frame in frames:
                                self.assertIn(build.e(frame["label"]), picture)
                        for frame in frames:
                            names.add(frame["image"])
                            self.assertTrue(frame["alt"].strip())
                            for theme in build.THEMES:
                                path = f'static/img/screens/{lang}/{theme}/{frame["image"]}.jpg'
                                self.assertGreater(min(build.jpeg_size(build.ROOT / path)), 120)
                                self.assertEqual(picture.count(build.stamped(path)), 2)
            self.assertEqual((tours, len(names)), (4, 28))

    def test_translated_steps_cannot_silently_change_order(self):
        sites = [build.Site(lang) for lang in build.LANGS]
        for site in sites:
            site.sites = sites
        item = next(x for a in sites[1].areas for g in a["group"]
                    for x in g["features"] if "steps" in x)
        item["steps"].reverse()
        with self.assertRaisesRegex(ValueError, "translations"):
            sites[0].directory(sites[0].path("features"))

    def test_every_command_links_to_one_card_and_all_fragments_resolve(self):
        sites = [build.Site(lang) for lang in build.LANGS]
        for site in sites:
            site.sites = sites
            pages = site.build()
            listing = site.directory(site.path("features"))
            self.assertIn(listing, pages[site.path("features") + "index.html"])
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
