"""Contract for the localized film, project walkthrough and share cards."""
from html.parser import HTMLParser
import unittest
from unittest.mock import patch

import build
import release


class Elements(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.tags = {}
        self.feed(page)

    def handle_starttag(self, name, attrs):
        self.tags.setdefault(name, []).append(dict(attrs))

    def all(self, name):
        return self.tags.get(name, [])

    def metadata(self):
        return {m.get("property", m.get("name")): m.get("content") for m in self.all("meta")}


class HomeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sites = [build.Site(lang) for lang in build.LANGS]
        for site in cls.sites:
            site.sites = cls.sites
            site.build()

    def test_analytics_download_metadata(self):
        for site in self.sites:
            page = site.pages[site.path("download") + "index.html"]
            links = [a for a in Elements(page).all("a") if "data-package" in a]
            self.assertEqual(len(links), len(release.DOWNLOADS))
            for a in links:
                self.assertIn(a["data-system"], ("macOS", "Windows", "Linux"))
                self.assertTrue(a["href"].lower().endswith("." + a["data-format"]))
                self.assertIn(release.DOWNLOADS[a["data-package"]], a["href"])
                self.assertEqual(a["data-version"], release.TAG[1:])
                self.assertEqual(a["data-build"], release.REVISION)

    def test_blog_translations_and_consent(self):
        for site in self.sites:
            index = site.pages[site.path("blog") + "index.html"]
            for i, post in enumerate(site.t["blog"]["post"]):
                path = site.page("blog", i)
                self.assertIn(post["title"], index)
                article = site.pages[path + "index.html"]
                self.assertIn(site.star(), article)
                for other in self.sites:
                    self.assertIn(build.SITE_URL + "/" + other.page("blog", i), article)
            for key in ("home", "download"):
                self.assertIn(site.star(), site.pages[site.path(key) + "index.html"])
            for page in site.pages.values():
                self.assertIn('id="stats-choice"', page)
                self.assertIn('id="stats-settings"', page)
                self.assertEqual(page.count("static/analytics.js?"), 1)
                self.assertNotIn("googletagmanager.com", page)

    def test_support_uses_only_configured_channels_in_both_languages(self):
        for kofi, github in [("", ""), ("https://example.org/kofi", ""),
                              ("", "https://example.org/github"),
                              ("https://example.org/kofi", "https://example.org/github")]:
            with self.subTest(kofi=kofi, github=github), patch.object(build, "KOFI_URL", kofi), \
                    patch.object(build, "GITHUB_SPONSORS_URL", github):
                for lang in build.LANGS:
                    site = build.Site(lang)
                    pages = site.build()
                    s = site.t["support"]
                    home = pages[site.path("home") + "index.html"]
                    self.assertEqual(s["label"] in home, bool(kofi or github))
                    hero = home.split('class="hero-copy"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual('class="hero-support"' in hero, bool(kofi or github))
                    if kofi or github:
                        self.assertLess(hero.index('class="button primary"'), hero.index('class="hero-support"'))
                    self.assertEqual([a["href"] for a in Elements(hero).all("a") if a["href"] in (kofi, github)],
                                     [url for url in (kofi, github) if url])
                    if kofi or github:
                        self.assertIn(site.link(site.path("home"), "status") + "#" + s["id"], home)
                    for key in ("status", "download"):
                        page = pages[site.path(key) + "index.html"]
                        self.assertEqual(f'id="{s["id"]}"' in page, bool(kofi or github))
                        self.assertEqual(s["business"] in page, bool(github))
                        self.assertEqual(s["frequency"] in page, bool(kofi or github))
                        for label, url in (("kofi", kofi), ("github", github)):
                            self.assertEqual(s[label] in page, bool(url))
                            if url:
                                self.assertEqual(page.count(f'href="{url}"'), 1)

    def test_localized_privacy_and_contact_without_plaintext_email(self):
        for site in self.sites:
            path = site.path("privacy")
            page = site.pages[path + "index.html"]
            self.assertIn("data-privacy-contact", page)
            self.assertIn("profili aderenti" if site.lang == "it" else "participating profiles", page)
            self.assertIn("nuovo identificatore" if site.lang == "it" else "new identifier", page)
            self.assertIn(site.t["privacy"]["block"][0]["fallback"], page)
            self.assertNotIn("mailto:", page)
            self.assertNotRegex(page, r"[\w.+-]+@[\w.-]+\.[a-z]+")
            self.assertIn("static/privacy.js?", page)
            for file, html in site.pages.items():
                here = file.removesuffix("index.html") if file != "404.html" else ""
                self.assertIn(f'href="{site.link(here, "privacy")}"', html)
                if here != path:
                    self.assertNotIn("static/privacy.js?", html)

    def test_one_localized_film_link_and_no_remote_media(self):
        films = set()
        for site in self.sites:
            here = site.path("home")
            page = Elements(site.pages[here + "index.html"])
            links = [a["href"] for a in page.all("a")]
            film = site.t["home"]["spot"]
            self.assertRegex(film, r"^https://youtu\.be/[\w-]{11}$")
            self.assertEqual([url for url in links if "youtu.be/" in url], [film])
            films.add(film)
            self.assertIn(site.link(here, "download"), links)
            self.assertIn(site.link(here, "download") + "#demo", links)
            self.assertFalse(page.all("iframe") or page.all("video"))
            for tag in ("source", "img", "script"):
                for media in page.all(tag):
                    for attr in ("src", "srcset"):
                        if attr in media:
                            self.assertTrue(media[attr].startswith(site.root(here) + "static/"))
            self.assertEqual(len([i for i in page.all("img") if i.get("fetchpriority") == "high"]), 1)
        self.assertEqual(len(films), len(self.sites))

    def test_navigation_keeps_all_shortcuts_and_matches_panel_controls(self):
        for site in self.sites:
            for active in site.areas:
                here = site.path("features", active["slug"])
                nav = Elements(site.menubar(here, active["slug"]))
                controls = [button["aria-controls"] for button in nav.all("button")]
                panels = [div["id"] for div in nav.all("div") if div["class"] == "panel"]
                self.assertEqual(controls, panels)
                self.assertEqual(len(set(controls)), 4)
                self.assertTrue(all(b["aria-expanded"] == "false" for b in nav.all("button")))
                self.assertTrue(all(svg["aria-hidden"] == "true" for svg in nav.all("svg")))
                links = [a["href"] for a in nav.all("a")]
                selected = [a["href"] for a in nav.all("a") if a.get("aria-current") == "page"]
                self.assertEqual(selected, [site.link(here, "features", active["slug"])])
                for area in site.areas:
                    url = site.link(here, "features", area["slug"])
                    self.assertEqual(links.count(url), 1)
                    if "nav-" + area["menu"] in panels:
                        for group in area["group"]:
                            self.assertEqual(links.count(url + "#" + group["id"]), 1)

    def test_three_phase_project_and_four_materials_reach_real_groups(self):
        for site in self.sites:
            here = site.path("home")
            page = Elements(site.pages[here + "index.html"])
            phases = [i for i in page.all("input") if i["type"] == "radio"]
            self.assertEqual([i["id"] for i in phases], ["pick-setup", "pick-series", "pick-nesting"])
            self.assertEqual([i["id"] for i in phases if "checked" in i], ["pick-series"])
            panels = [d.get("id") for d in page.all("div")]
            for radio in phases:
                self.assertEqual(panels.count(radio["aria-controls"]), 1)
            home = site.t["home"]
            gallery = home["gallery"]["items"]
            self.assertEqual([g["key"] for g in gallery], ["wood", "paper", "acrylic", "metal"])
            for item in home["sample"]["phase"] + gallery:
                url = site.link(here, "features", item["area"]) + "#" + item["group"]
                self.assertIn(url, [a["href"] for a in page.all("a")])
                detail = site.pages[site.path("features", item["area"]) + "index.html"]
                self.assertIn(f'id="{item["group"]}"', detail)
            labels = {label.get("for") for label in page.all("label")}
            for control in page.all("input"):
                if control["type"] == "range":
                    self.assertIn(control["id"], labels)
            for name in release.DOWNLOADS.values():
                download = site.pages[site.path("download") + "index.html"]
                self.assertEqual(download.count(f'href="{release.BASE}{name}"'), 1)

    def test_share_artwork_follows_the_page_language_and_public_base(self):
        for site in self.sites:
            artwork = build.STUDIO_IMAGES + f"share-{site.lang}.jpg"
            self.assertEqual(build.jpeg_size(build.ROOT / artwork), (1200, 630))
            for path, html in site.pages.items():
                metadata = Elements(html).metadata()
                if path == "404.html":
                    self.assertNotIn("og:url", metadata)
                    continue
                self.assertEqual(metadata["og:url"], build.SITE_URL + "/" + path.removesuffix("index.html"))
                self.assertEqual(metadata["og:image"], build.SITE_URL + "/" + build.stamped(artwork))
                self.assertEqual(metadata["og:image:alt"], site.t["home"]["share_alt"])
                self.assertEqual(metadata["og:image:width"], "1200")
                self.assertEqual(metadata["og:image:height"], "630")
                self.assertEqual(metadata["twitter:card"], "summary_large_image")
            with patch.object(build, "SITE_URL", ""):
                self.assertEqual(site.social_card(site.path("home")), "")
