"""Release-independent checks for the examples and local enhancements."""
import hashlib
import json
import struct
import unittest

import build
import release
import showcase
from test_home import Elements


def drawing(name):
    raw = (showcase.EXAMPLES / (name + ".spark")).read_bytes()
    end = 48 + struct.unpack_from("<I", raw, 8)[0]
    return raw, json.loads(raw[48:end]), end


class ShowcaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sites = [build.Site(lang) for lang in build.LANGS]
        for site in cls.sites:
            site.sites = cls.sites
            site.build()

    def test_examples_are_complete_and_do_not_include_working_files(self):
        names = {p["file"] for s in self.sites for p in s.t["library"]["files"]}
        self.assertEqual(names, {p.stem for p in showcase.EXAMPLES.glob("*.spark")})
        self.assertEqual(len(names), 10)
        for name in names:
            with self.subTest(name=name):
                raw, manifest, end = drawing(name)
                self.assertEqual(raw[:8], b"SPARKPK5")
                self.assertEqual(hashlib.sha256(raw[48:end]).digest(), raw[16:48])
                self.assertEqual(len(manifest["assets"]), struct.unpack_from("<I", raw, 12)[0])
                doc = manifest["document"]
                self.assertEqual(doc["linked_artwork"], [])
                self.assertEqual(doc["variable_templates"], [])
                self.assertNotRegex(raw[48:end].decode(), r'/(Users|home)/|https?://|imported_source|\.png|\.jpg')
                self.assertTrue(all(o["geometry"] == "Ellipse" or set(o["geometry"]) == {"Path"}
                                    for o in doc["objects"]))
                if not manifest["assets"]:
                    self.assertEqual(manifest["bindings"], [])
                    self.assertEqual(len(raw), end)
                    continue
                asset, = manifest["assets"]
                self.assertEqual(asset["kind"], "font_raw")
                asset_id = "ab44aafbd041c82f6609b3f3eda94ae6f0c257d9531ce12e37c3483459312cd6"
                self.assertEqual(asset["id"], asset_id)
                record = raw[end:]
                self.assertEqual(record[:32].hex(), asset_id)
                font = record[89:]
                self.assertEqual(struct.unpack_from("<BIIQQ", record, 32), (2, 0, 0, len(font), len(font)))
                self.assertEqual(record[57:89], hashlib.sha256(font).digest())
                self.assertEqual(hashlib.sha256(b"SparkLine asset v1\0" + record[32:41] + font).hexdigest(),
                                 asset_id)
                expected = [{"asset_id": asset_id, "location": {"slot": "content_text_font", "object_id": o["id"]}}
                            for o in doc["objects"] if "content_source" in o]
                self.assertEqual(manifest["bindings"], expected)

    def test_room_and_groups_are_editable_and_fit_on_the_sheet(self):
        for site in self.sites:
            for item in site.t["library"]["files"]:
                key = item["id"]
                if key == "rose":
                    continue
                doc = drawing(item["file"])[1]["document"]
                width, height = doc["pages"][0]["size"]
                for layer in doc["layers"]:
                    for stage in layer["program"]["stages"]:
                        self.assertEqual(stage["recipe"]["power_percent"], 1 if key == "room" else 0)
                for obj in doc["objects"]:
                    x, y = obj["origin"]
                    w, h = obj["size"]
                    self.assertTrue(0 <= x < x+w <= width and 0 <= y < y+h <= height)
                if key not in ("room", "series"):
                    continue
                objects = doc["objects"]
                single = key == "room"
                self.assertEqual(len(objects), 5 if single else 150)
                self.assertEqual(len(doc["groups"]), 0 if single else 30)
                for pos in range(0, len(objects), 5):
                    group = objects[pos:pos+5]
                    self.assertEqual(group[0]["size"], [74, 176])
                    number = "07" if single else f"{pos//5+1:02}"
                    self.assertEqual([o["content_source"]["Text"]["content"] for o in group[2:]],
                                     ["NON", "DISTURBARE", number])
                    self.assertEqual(sum("M" in op for op in group[0]["geometry"]["Path"]["ops"]), 2)
                    if not single:
                        self.assertEqual(doc["groups"][pos//5]["member_ids"], [o["id"] for o in group])
                        self.assertEqual(group[0]["origin"], [14+98*((pos//5)%10), 14+196*(pos//50)])

    def test_courses_point_to_the_two_playlists_in_the_page_language(self):
        expected = {"it": ["PLf0ltSfZpJm0", "PLN-A5EWlGVhQ"], "en": ["PLbcA2bw36iUA", "PLLr-CdxDP5Z8"]}
        for site in self.sites:
            here = site.path("videos")
            tags = Elements(site.pages[here+"index.html"])
            self.assertEqual(len(tags.all("h1")), 1)
            self.assertEqual([a["href"] for a in tags.all("a") if "playlist?" in a["href"]],
                             ["https://www.youtube.com/playlist?list="+p for p in expected[site.lang]])
            home = site.path("home")
            self.assertIn(f'href="{site.link(home, "videos")}">{site.t["videos"]["course"]} →</a>',
                          site.pages[home+"index.html"])

    def test_video_pages_are_local_except_the_approved_film_playlists_and_channel_links(self):
        for site in self.sites:
            for page in ("videos", "library"):
                here = site.path(page)
                tags = Elements(site.pages[here+"index.html"])
                anchors = [a["href"] for a in tags.all("a")]
                self.assertEqual({name for name in anchors if "youtu.be/" in name},
                                 {site.t["home"]["spot"]} if page == "videos" else set())
                self.assertFalse(tags.all("iframe"))
                for kind in ("source", "img", "video", "script"):
                    for attrs in tags.all(kind):
                        for attr in ("src", "srcset", "poster"):
                            if attr in attrs:
                                self.assertTrue(attrs[attr].startswith(site.root(here) + "static/"))
                count = 2 if page == "videos" else 5
                files = site.t["library"]["files"][:count]
                self.assertEqual([url for url in anchors if url.endswith(".spark")],
                                 [site.root(here) + "static/examples/" + f["file"] + ".spark" for f in files])
                for other in self.sites:
                    if other != site:
                        self.assertIn(site.root(here)+other.path(page), anchors)
                self.assertEqual(len(tags.all("video")), 2 if page == "videos" else 0)

    def test_packages_have_explicit_architectures_and_match_the_release(self):
        keys = [key for choices, _ in showcase.SYSTEMS.values() for key in choices]
        self.assertCountEqual(keys, release.DOWNLOADS)
        for site in self.sites:
            tags = Elements(site.pages[site.path("download") + "index.html"])
            locale = {"it": "it-IT", "en": "en-US"}[site.lang]
            self.assertEqual([a["href"] for a in tags.all("a") if "apps.microsoft.com" in a["href"]],
                             [f"https://apps.microsoft.com/detail/9nwgh9sg5fkc?hl={locale}"])
            self.assertEqual(len(tags.all("select")), 3)
            self.assertEqual([o["value"] for o in tags.all("option") if o["value"]], keys)
            self.assertEqual([a["href"] for a in tags.all("a") if a["href"].startswith(release.BASE)
                              and "SHA256SUMS" not in a["href"]],
                             [release.BASE + release.DOWNLOADS[k] for k in keys])

    def test_highlight_gallery_matches_localized_areas_and_uses_current_downloads(self):
        for site in self.sites:
            here = site.path("download")
            page = site.pages[here + "index.html"]
            self.assertLess(page.index(release.PAGE), page.index("guide836-" + site.lang))
            self.assertIn(release.BASE, page)
            for key in ["home", "features"]:
                self.assertIn(site.highlight_link(site.path(key)), site.pages[site.path(key) + "index.html"])
            cards = site.t["packages"]["highlight_cards"]
            for feature in ("guide", "report", "sim", "console", "macro"):
                self.assertIn(feature + "836-" + site.lang, {card[0] for card in cards})
            for asset, scene, alt, title, body in cards:
                area = next(a for a in site.areas if a["scene"] == scene)
                html = site.pages[site.path("features", area["slug"]) + "index.html"]
                self.assertTrue(alt and title and body)
                self.assertIn(asset + ".webp", html)
                self.assertIn(asset + ".webp", page)
                if "836" in asset or "826" in asset:
                    self.assertTrue(asset.endswith("-" + site.lang))

    def test_every_command_is_an_addressable_disclosure(self):
        for site in self.sites:
            for area in site.areas:
                page = site.pages[site.path("features", area["slug"]) + "index.html"]
                tags = Elements(page)
                expected = [build.feature_id(g, x) for g in area["group"] for x in g["features"]]
                self.assertEqual([d["id"] for d in tags.all("details") if d.get("id","").startswith("cmd-")],
                                 expected)
                if area["scene"] in ("nesting", "scatole", "assistente", "testo-e-simboli"):
                    self.assertIn('data-play="' + area["scene"] + '"', page)
