#!/usr/bin/env python3
"""Build the SparkLine Studio presentation site into public.

Standard library only. Content lives in content/<lang>/*.toml; styles,
scripts and images in static/. The scripts only animate: every word a visitor
reads comes from the content files, passed to them as a JSON block. Every internal link is relative, so the result works at a
domain root and under a GitHub Pages project path alike.

    python3 build.py            build
    python3 build.py --serve    build, then serve on http://localhost:4173
    python3 build.py --pending  build, then list the functions marked pending
"""

from __future__ import annotations

import functools
import hashlib
import html
import http.server
import json
import re
import shutil
import struct
import sys
import tomllib
import unicodedata
from pathlib import Path

import release
import showcase
from tools.screenshot_privacy import check_screenshots

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "public"
# The application revision the pages name: APP_REVISION is updated at each release.
REVISION = release.REVISION
VERIFICATION = tomllib.loads((ROOT / "content" / "verification.toml").read_text("utf-8"))
# The first language is served at the site root, the others under /<lang>/.
# Adding a language takes a content/<lang>/ folder and its screenshots.
LANGS = ["it", "en"]
PORT = 4173
# Public address of the site, without a trailing slash: when set, every page
# declares its canonical address and its translations with absolute links.
SITE_URL = f"https://{release.SITE_DOMAIN}"
# Screenshots live in static/img/screens/<lang>/<theme>/; each page declares
# the real size of the picture it shows, read from the file.
THEMES = ("dark", "light")
STUDIO_IMAGES = "static/img/studio/"
# Add public creator links only after checking their payment options as a visitor.
KOFI_URL = "https://ko-fi.com/sparklinestudio"
GITHUB_SPONSORS_URL = "https://github.com/sponsors/FerX"

e = html.escape


def load(lang: str, name: str) -> dict:
    return tomllib.loads((ROOT / "content" / lang / f"{name}.toml").read_text("utf-8"))


def jpeg_size(path: Path) -> tuple[int, int]:
    """Width and height of a JPEG, from its frame header."""
    raw = path.read_bytes()
    at = 2
    while at < len(raw):
        marker, length = raw[at + 1], struct.unpack(">H", raw[at + 2:at + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", raw[at + 5:at + 9])
            return width, height
        at += 2 + length
    raise ValueError(f"{path}: not a JPEG with a frame header")


@functools.cache
def stamped(path: str) -> str:
    """A file under site/ with a mark of its contents, so that a browser never
    shows an old style sheet, script or screenshot after the site changes."""
    mark = hashlib.sha1((ROOT / path).read_bytes()).hexdigest()[:8]
    return f"{path}?v={mark}"


def data(strings: dict) -> str:
    """Translated strings for the page scripts, as an inert JSON block."""
    text = json.dumps(strings, ensure_ascii=False).replace("</", "<\\/")
    return f'<script id="strings" type="application/json">{text}</script>'


THEME = (
    '<script>document.documentElement.classList.add("js");'
    'try{var t=localStorage.getItem("theme");'
    'if(t)document.documentElement.dataset.theme=t}catch(e){}</script>'
)
THEME_ICON = (
    '<svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true">'
    '<circle cx="10" cy="10" r="7.25" fill="none" stroke="currentColor" stroke-width="1.5"/>'
    '<path d="M10 2.75a7.25 7.25 0 0 1 0 14.5z" fill="currentColor"/></svg>'
)
DOWNLOAD_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'width="19" height="19" aria-hidden="true">'
    '<path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4"/></svg>'
)

# Each glyph has a drawing stroke and an accent for the operation or control point.
MENU_STROKES = {
    "library": ("M3 5h7l2 3h9v12H3z", "m8 15 3-3 3 3 3-3"),
    "videos": ("M3 4h18v16H3z", "m10 8 6 4-6 4Z"),
    "plan": ("M7 3h14v14H7zM3 7v14h14", "M11 8h6m-6 4h4"),
    "ai": ("M10 4c0 6 3 9 9 9-6 0-9 3-9 9 0-6-3-9-9-9 6 0 9-3 9-9Z", "M19 2v6m-3-3h6"),
    "disegnare": ("M3 19C10 19 9 5 20 5M3 19h6M14 5h6", "M2 17h4v4H2zM18 3h4v4h-4zM10 10h4v4h-4z"),
    "modificare": ("M3 3h13v13H3z", "M21.5 15a6.5 6.5 0 1 1-13 0 6.5 6.5 0 1 1 13 0Z"),
    "testo-e-simboli": ("M3 8V4h14v4M10 4v15M6 19h8", "M17 11h5m-2.5 0v9M17 20h5"),
    "immagini": ("M3 4h18v16H3zM3 16l5-5 4 4 3-3 6 6", "M18 8.5a2 2 0 1 1-4 0 2 2 0 1 1 4 0Z"),
    "importare": ("M3 10V4h7l2 3h9v13H3v-6", "M2 13h12m-4-4 4 4-4 4"),
    "scatole": ("M2.5 7 12 2l9.5 5v10L12 22l-9.5-5zM2.5 7l9.5 5 9.5-5M12 12v10", "M7 4.7l9.5 5v4"),
    "nesting": ("M3 3h7v7H3zM3 13h7v8H3zM13 3h8v7h-8z", "M13 13h8v8h-8z"),
    "lavorazione": ("M7 2v5l3 4h4l3-4V2M7 6h10M3 21h18", "M12 11v6m-5-3 2 2m8-2-2 2M8 19h8"),
    "macchina": ("M3 4h18v16H3zM3 9h6m6 0h6M9 7h6v5H9z", "M12 12v4m-5 1h10"),
    "project": ("M12 2 2 7l10 5 10-5zM2 12l10 5 10-5", "M2 17l10 5 10-5"),
    "architecture": ("M12 8v4M5 16v-4h14v4M2 16h6v5H2zM16 16h6v5h-6z", "M9 3h6v5H9z"),
}


def menu_icon(key: str) -> str:
    drawing, accent = MENU_STROKES[{"pagine": "plan", "assistente": "ai"}.get(key, key)]
    return (
        '<svg class="nav-icon" width="30" height="30" viewBox="0 0 24 24" '
        'fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" '
        f'stroke-width="1.55" aria-hidden="true"><path d="{drawing}"/><path d="{accent}"/></svg>'
    )


def command_layout(areas: list[dict]) -> list:
    """Validate the shared translation order before pairing localized names."""
    return [(area["scene"], [[(item.get("image"), item.get("keys"), item.get("since"),
                               [step["image"] for step in item.get("steps", [])])
                              for item in group["features"]] for group in area["group"]])
            for area in areas]


def feature_id(group: dict, feature: dict) -> str:
    """The same fragment in the command index and on the target card."""
    name = unicodedata.normalize("NFKD", feature["name"]).encode("ascii", "ignore").decode()
    slug = re.sub("[^a-z0-9]+", "-", name.lower()).strip("-")
    return f'cmd-{group["id"]}-{slug}'


class Site:
    def __init__(self, lang: str) -> None:
        self.lang = lang
        self.t = {**load(lang, "site"), **load(lang, "studio"), "privacy": load(lang, "privacy")}
        self.t["blog"] = load(lang, "blog")
        self.t["paths"]["blog"] = "blog"
        self.technical, = (b for b in self.t["status"]["block"] if "architecture" in b)
        if len(self.technical["architecture"]["step"]) != 3:
            raise ValueError(f"{lang}: expected three rosette steps")
        release.validate_buttons(self.t["download"]["actions"])
        self.areas = load(lang, "areas")["area"]
        self.base = "" if lang == LANGS[0] else f"{lang}/"
        self.pages: dict[str, str] = {}
        # Every language, this one included; filled in by build().
        self.sites: list[Site] = [self]

    # -- paths ------------------------------------------------------------

    def path(self, key: str, slug: str = "") -> str:
        """Output directory of a page, relative to OUT, with a trailing slash."""
        if key == "home":
            return self.base
        directory = f"{self.base}{self.t['paths'][key]}/"
        return f"{directory}{slug}/" if slug else directory

    @staticmethod
    def root(here: str) -> str:
        return "../" * here.count("/") or "./"

    def link(self, here: str, key: str, slug: str = "") -> str:
        return self.root(here) + self.path(key, slug)

    def page(self, key: str, area: int = -1) -> str:
        """Path of a page named without words: areas go by position, not by slug."""
        if key == "blog" and area >= 0:
            return self.path(key, self.t["blog"]["post"][area]["slug"])
        return self.path(key, self.areas[area]["slug"] if area >= 0 else "")

    def languages(self, here: str, key: str, area: int) -> tuple[str, str, str]:
        """The same page in the other languages: head links, then the switch of
        the top bar (short) and the one of the footer (spelled out)."""
        head, switch, named = "", "", ""
        if SITE_URL:
            head += f'<link rel="canonical" href="{SITE_URL}/{self.page(key, area)}">\n'
        for site in self.sites:
            target = site.page(key, area)
            url = f"{SITE_URL}/{target}" if SITE_URL else self.root(here) + target
            head += f'<link rel="alternate" hreflang="{site.lang}" href="{url}">\n'
            if site is not self:
                link = f'href="{self.root(here) + target}" hreflang="{site.lang}" lang="{site.lang}"'
                switch += f'<a class="lang" {link} title="{e(site.t["language"])}">{site.lang.upper()}</a>'
                named += f'<li><a class="chip small" {link}>{e(site.t["language"])}</a></li>'
        return head, switch, named

    # -- shared layout ----------------------------------------------------

    def url(self, here: str, target: str) -> str:
        """A link written in the content files: @name is one of the site's own
        addresses, @name#part a place in that page, @get:file a package of the
        current release; anything else is taken as it is."""
        if target.startswith("@get:"):
            return release.BASE + release.DOWNLOADS[target[5:]]
        named = {
            "@source": release.REPO, "@releases": release.PAGE, "@issues": release.REPO + "/issues",
            "@download": self.link(here, "download"), "@features": self.link(here, "features"),
            "@status": self.link(here, "status"), "@privacy": self.link(here, "privacy"),
        }
        name, mark, part = target.partition("#")
        if name in named:
            return named[name] + mark + part
        return target

    def buttons(self, here: str, items: list[dict], main: bool = True) -> str:
        """A row of buttons from the content files. In a main row the first one
        is the action of the page; the others are small. A button that leaves the
        site, or that leads further down the same page, says so with its arrow."""
        links = ""
        for i, b in enumerate(items):
            target = self.url(here, b["href"])
            kind = (" primary" if i == 0 and main else "") + (" small" if not main else "")
            kind += " out" if target.startswith("http") else " down" if target.startswith("#") else ""
            links += f'<a class="button{kind}" href="{e(target)}">{e(b["label"])}</a>'
        return f'<p class="actions">{links}</p>'

    def tour(self) -> list[tuple[str, int]]:
        """Every page in reading order: home, the areas, the project, download.
        A visitor who keeps pressing the button at the foot of a page sees them all."""
        areas = [("features", index) for index in range(len(self.areas))]
        return [("home", -1), ("videos", -1), ("library", -1), *areas, ("status", -1), ("download", -1)]

    def pager(self, here: str, key: str, area: int = -1) -> str:
        """The foot of a page: where it stands in the tour, the way on and the way back."""
        t, n = self.t, self.t["nav"]
        stops = self.tour()
        at = stops.index((key, area))

        def turn(index: int, way: str, label: str) -> str:
            """A pager button: what it does in small type, the name of the page
            and, on the way forward, what the page is about."""
            stop, number = stops[index]
            if number >= 0:
                a = self.areas[number]
                name, about, url = a["title"], a["short"], self.link(here, "features", a["slug"])
            elif stop == "home":
                name, about, url = n["home"], "", self.link(here, "home")
            else:
                name, about, url = t[stop]["title"], t[stop]["short"], self.link(here, stop)
            more = f"<em>{e(about)}</em>" if about and way == "go" else ""
            return (
                f'<a class="button turn {way}" href="{url}"><small>{e(label)}</small>'
                f"<span>{e(name)}</span>{more}</a>"
            )

        back = turn(at - 1, "back", n["tour_previous"]) if at else ""
        # After the last page the way on leads back to the start.
        on = turn(at + 1, "go", n["tour_next"]) if at + 1 < len(stops) else turn(0, "go", n["tour_restart"])
        count = n["tour_count"].replace("{n}", str(at + 1)).replace("{total}", str(len(stops)))
        return (
            f'<nav class="pager" aria-label="{e(n["tour_label"])}">'
            f'<p class="fine pager-count">{e(count)}</p>{back}{on}</nav>'
        )

    def menubar(self, here: str, active: str) -> str:
        """Top bar: one drop-down per menu, listing its areas and their groups."""
        t, current = self.t, ' aria-current="page"'
        items = []

        def label(icon, title, hint):
            return (menu_icon(icon) + f'<span>{e(title)}'
                    f'<small aria-hidden="true">{e(hint)}</small></span>')

        def dropdown(key, heading, on, content):
            return (
                f'<div class="menu {key}-menu"><button type="button" class="item{" on" if on else ""}" '
                f'aria-expanded="false" aria-controls="nav-{key}">{heading}</button>'
                f'<div class="panel" id="nav-{key}">{content}</div></div>'
            )

        def entry(icon, url, title, subtitle, selected=False):
            return (
                f'<a class="entry" href="{url}"{current if selected else ""}>'
                f'{menu_icon(icon)}<strong>{e(title)}</strong><small>{e(subtitle)}</small></a>'
            )

        for menu in t["menu"]:
            areas = [a for a in self.areas if a["menu"] == menu["key"]]
            on = any(a["slug"] == active for a in areas)
            icon = menu["key"] if len(areas) == 1 else areas[0]["scene"]
            heading = label(icon, menu["title"], menu["lead"])
            if len(areas) == 1:
                slug = areas[0]["slug"]
                items.append(
                    f'<a class="item" href="{self.link(here, "features", slug)}"'
                    f'{current if on else ""}>{heading}</a>'
                )
                continue
            columns = ""
            for a in areas:
                url = self.link(here, "features", a["slug"])
                groups = "".join(
                    f'<li><a href="{url}#{g["id"]}">{e(g["title"])}</a></li>'
                    for g in a["group"]
                )
                columns += (
                    '<div class="col">'
                    + entry(a["scene"], url, a.get("nav_title", a["title"]), a["short"], a["slug"] == active)
                    + f'<ul class="nav-links">{groups}</ul></div>'
                )
            items.append(dropdown(
                menu["key"], heading, on,
                f'<p class="panel-lead"><span>{e(menu["lead"])}</span>'
                f'<a class="go" href="{self.link(here, "features")}">{e(t["nav"]["all"])}</a></p>'
                f'<div class="cols">{columns}</div>'
            ))
        project = self.link(here, "status")
        on = active in ("status", "library", "videos", "blog")
        items.append(dropdown(
            "project", label("project", t["nav"]["status"], t["workshop"]["menu_hint"]), on,
            entry("project", project, t["nav"]["status_long"], t["status"]["short"], active == "status")
            + entry("videos", self.link(here, "videos"), t["videos"]["title"], t["videos"]["short"], active == "videos")
            + entry("library", self.link(here, "library"), t["library"]["title"], t["library"]["short"], active == "library")
            + entry("project", self.link(here, "blog"), "Blog", t["blog"]["short"], active == "blog")
            + entry("architecture", project + "#" + e(self.technical["id"]),
                    self.technical["title"], self.technical["architecture"]["summary"])
        ))
        # On a wide screen Download is the button at the end of the bar.
        items.append(
            f'<a class="item narrow" href="{self.link(here, "download")}"'
            f'{current if active == "download" else ""}>{DOWNLOAD_ICON}{e(t["nav"]["download"])}</a>'
        )
        return "".join(items)

    def support_link(self) -> list[dict]:
        if not (KOFI_URL or GITHUB_SPONSORS_URL):
            return []
        s = self.t["support"]
        return [{"label": s["label"], "href": "@status#" + s["id"]}]

    def support_options(self) -> list[dict]:
        s = self.t["support"]
        return [{"label": s[key], "href": url} for key, url in
                (("kofi", KOFI_URL), ("github", GITHUB_SPONSORS_URL)) if url]

    def hero_support(self) -> str:
        links = "".join(
            f'<a href="{e(item["href"])}" rel="noreferrer">{e(item["label"])}</a>'
            for item in self.support_options()
        )
        if not links:
            return ""
        s = self.t["support"]
        return f"""<div class="hero-support" role="group" aria-label="{e(s['label'])}">
<span><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor"
stroke-width="1.8" stroke-linejoin="round" aria-hidden="true">
<path d="M12 21 3.6 12.5C-1 7.6 5.2.1 10.1 4.7L12 6.6l1.9-1.9c4.9-4.6 11.1 2.9 6.5 7.8Z"/></svg>
{e(s['title'])}</span>{links}</div>"""

    def support(self, here: str) -> str:
        s = self.t["support"]
        options = self.support_options()
        if not options:
            return ""
        business = f'<p class="fine">{e(s["business"])}</p>' if GITHUB_SPONSORS_URL else ""
        return f"""<section class="participate backing" id="{e(s['id'])}">
<div><p class="layer">{e(s['label'])}</p><h2>{e(s['title'])}</h2></div>
<div><p>{e(s['text'])}</p><p><strong>{e(s['frequency'])}</strong></p>
{self.buttons(here, options, main=False)}{business}</div></section>"""

    def footer(self, here: str, active: str, languages: str) -> str:
        """Bottom of every page: the same destinations as the top bar, as buttons."""
        t = self.t
        f = t["footer"]

        def chip(label: str, url: str, on: bool = False, kind: str = "") -> str:
            kind += " out" if url.startswith("http") else ""
            mark = ' aria-current="page"' if on else ""
            return f'<li><a class="chip small{kind}" href="{e(url)}"{mark}>{e(label)}</a></li>'

        areas = "".join(
            chip(a["title"], self.link(here, "features", a["slug"]), a["slug"] == active) for a in self.areas
        ) + chip(t["nav"]["all"], self.link(here, "features"), active == "features", " go")
        project = (
            chip(t["nav"]["download"], self.link(here, "download"), active == "download")
            + chip("Blog", self.link(here, "blog"), active == "blog")
            + chip(t["videos"]["title"], self.link(here, "videos"), active == "videos")
            + chip(t["library"]["title"], self.link(here, "library"), active == "library")
            + chip(t["nav"]["status_long"], self.link(here, "status"), active == "status")
            + "".join(chip(b["label"], self.url(here, b["href"])) for b in self.support_link())
            + chip(t["privacy"]["title"], self.link(here, "privacy"), active == "privacy")
            + chip(self.technical["title"], self.link(here, "status") + "#" + self.technical["id"])
            + chip(f["source"], release.REPO)
            + chip(f["issues"], release.REPO + "/issues")
            + chip(f["channel"], "https://www.youtube.com/@SparklineStudioLaser")
        )
        return f"""<footer class="foot" id="site-links">
<div class="foot-in">
<div class="foot-brand">
<a class="brand" href="{self.link(here, 'home')}"><img src="{self.root(here)}static/img/icon.png" width="26" height="26" alt="">{e(t['name'])}</a>
<p>{e(f['line'])}</p>
<p class="fine">{e(f['revision'].replace('{revision}', REVISION))}</p>
</div>
<nav aria-label="{e(t['nav']['features'])}"><h2>{e(t['nav']['features'])}</h2><ul>{areas}</ul></nav>
<nav aria-label="{e(f['project'])}"><h2>{e(f['project'])}</h2><ul>{project}</ul>
<h2>{e(f['language'])}</h2><ul>{languages}</ul>
<button id="stats-settings" class="chip small" hidden>{e(t['blog']['settings'])}</button></nav>
</div>
</footer>
<aside id="stats-choice" aria-label="{e(t['blog']['settings'])}" hidden>
<p>{e(t['blog']['consent'])} <a href="{self.link(here, 'privacy')}">{e(t['privacy']['title'])}</a></p>
<div><button class="button small" value="no">{e(t['blog']['no'])}</button>
<button class="button small" value="yes">{e(t['blog']['yes'])}</button></div>
</aside>"""

    def social_card(self, here: str) -> str:
        """Localized artwork with a stable page URL and a versioned image URL."""
        if not SITE_URL:
            return ""
        image = f"{STUDIO_IMAGES}share-{self.lang}.jpg"
        width, height = jpeg_size(ROOT / image)
        return (
            f'<meta property="og:url" content="{SITE_URL}/{here}">\n'
            f'<meta property="og:site_name" content="{e(self.t["name"])}">\n'
            f'<meta property="og:image" content="{SITE_URL}/{stamped(image)}">\n'
            f'<meta property="og:image:type" content="image/jpeg">\n'
            f'<meta property="og:image:width" content="{width}">\n'
            f'<meta property="og:image:height" content="{height}">\n'
            f'<meta property="og:image:alt" content="{e(self.t["home"]["share_alt"])}">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n'
        )

    def layout(
        self,
        here: str,
        title: str,
        description: str,
        body: str,
        active: str,
        scripts: tuple[str, ...] = (),
        strings: dict | None = None,
        area: int = -1,
    ) -> None:
        """The frame around every page: top bar with the menus, page, footer."""
        t, root = self.t, self.root(here)
        key = "features" if area >= 0 and active != "blog" else "home" if active == "missing" else active
        alternates, switch, named = self.languages(here, key, area)
        full_title = title if active == "home" else f"{title} · {t['name']}"
        tags = "".join(
            f'<script src="{root}{stamped("static/" + name)}"></script>\n' for name in ("chrome.js", "studio.js", "analytics.js", *scripts)
        )
        card = self.social_card(here) if active != "missing" else ""
        base = f'<base href="{SITE_URL}/">\n' if SITE_URL and active == "missing" else ""
        name = "404.html" if active == "missing" else here + "index.html"
        if name == "index.html":
            base += '<meta name="msvalidate.01" content="747784AB0BF6E9E8BA2676E963A4653F" />\n'
        self.pages[name] = f"""<!doctype html>
<html lang="{self.lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{base}<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">
<meta property="og:type" content="{'article' if active == 'blog' and area >= 0 else 'website'}">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(description)}">
{card}{alternates if active != "missing" else ""}<link rel="icon" href="{root}static/img/icon.png">
{THEME}
<link rel="stylesheet" href="{root}{stamped('static/style.css')}">
<link rel="stylesheet" href="{root}{stamped('static/studio.css')}">
</head>
<body>
<a class="skip" href="#main">{e(t['skip'])}</a>
<header class="top">
<a class="brand" href="{self.link(here, 'home')}"><img src="{root}static/img/icon.png" width="26" height="26" alt=""><span>{e(t['name'])}</span></a>
<button type="button" class="burger" id="burger" aria-expanded="false" aria-controls="menubar" aria-label="{e(t['nav']['open'])}" data-close="{e(t['nav']['close'])}"><span>{e(t['nav']['open'])}</span></button>
<noscript><a class="burger" href="#site-links">{e(t['nav']['open'])}</a></noscript>
<nav class="menubar" id="menubar" aria-label="{e(t['nav']['label'])}">{self.menubar(here, active)}</nav>
<a class="theme find-link" href="{self.link(here, 'features')}#search" aria-label="{e(t['search']['label'])}" title="{e(t['search']['label'])}"><svg width="19" height="19" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="8" cy="8" r="5.8"/><path d="M12.5 12.5 18 18"/></svg></a>
{switch}<button type="button" class="theme" id="theme" aria-label="{e(t['nav']['theme'])}" title="{e(t['nav']['theme'])}">{THEME_ICON}</button>
<a class="button primary small wide-only" href="{self.link(here, 'download')}">{DOWNLOAD_ICON}{e(t['nav']['download'])}</a>
</header>
<main id="main"{' class="home"' if active == "home" else ""}>
{body}
</main>
{self.footer(here, active, named)}
<dialog class="lightbox" id="lightbox" aria-label="{e(t['features']['zoom'])}">
<form method="dialog">
<button type="button" class="scale" aria-label="{e(t['features']['actual_size'])}" title="{e(t['features']['actual_size'])}" aria-pressed="false">1:1</button>
<button class="close" aria-label="{e(t['nav']['close'])}">×</button>
</form><div class="frame"><img alt=""></div></dialog>
{data(strings) if strings else ''}
{tags}</body>
</html>
"""

    def overview(self, here: str) -> str:
        """Every area with its groups, gathered by menu: the whole program at a glance."""
        blocks, f = "", self.t["features"]
        for menu in self.t["menu"]:
            cards = ""
            for a in self.areas:
                if a["menu"] != menu["key"]:
                    continue
                url = self.link(here, "features", a["slug"])
                groups = "".join(
                    f'<li><a class="chip small" href="{url}#{g["id"]}">{e(g["title"])}</a></li>'
                    for g in a["group"]
                )
                # The button names its page for a screen reader; its hit area is the whole card.
                cards += (
                    f'<article class="card">{menu_icon(a["scene"])}<h3>{e(a["title"])}</h3>'
                    f'<p>{e(a["summary"])}</p><ul class="groups">{groups}</ul>'
                    f'<a class="button small go card-go" href="{url}" '
                    f'aria-label="{e(f["open"])}: {e(a["title"])}">{e(f["open"])}</a></article>'
                )
            blocks += (
                f'<div class="family"><p class="layer">{e(menu["title"])} '
                f'<span>— {e(menu["lead"])}</span></p><div class="cards">{cards}</div></div>'
            )
        return blocks

    def film(self, here: str, name: str, alt: str) -> str:
        """A short silent recording of the application at work, one per site
        theme. chrome.js plays the one in view; without it the controls do."""
        films = ""
        for theme in THEMES:
            base = f"static/film/{self.lang}/{theme}/{name}"
            width, height = jpeg_size(ROOT / f"{base}.jpg")
            root = self.root(here)
            films += (
                f'<video class="{theme}" width="{width}" height="{height}" muted loop playsinline controls '
                f'preload="none" poster="{root}{stamped(base + ".jpg")}" aria-label="{e(alt)}">'
                f'<source src="{root}{stamped(base + ".mp4")}" type="video/mp4"></video>'
            )
        return f'<figure class="shot film">{films}<figcaption>{e(alt)}</figcaption></figure>'

    def shot(self, here: str, name: str, alt: str, caption: str = "", eager: bool = False,
             small: bool = False) -> str:
        """A real screenshot of the application; a click enlarges it in the page,
        and a small button in its corner says so. A small one is the picture of a
        single function, shown in a fixed frame beside its description.

        One picture per site theme; the style sheet shows the one in use and the
        browser never fetches the other, because a hidden lazy image is not loaded.
        """
        pictures, wide = "", False
        for theme in THEMES:
            path = f"static/img/screens/{self.lang}/{theme}/{name}.jpg"
            width, height = jpeg_size(ROOT / path)
            # A small picture fills a 3:2 frame from its top; a strip wider than
            # the frame keeps its own shape instead of losing its sides.
            wide = small and width > height * 1.55
            src = self.root(here) + stamped(path)
            # Only the dark picture can be eager: it is the one shown before the
            # script has read the visitor's choice of theme.
            loading = "" if eager and theme == THEMES[0] else ' loading="lazy"'
            pictures += (
                f'<a class="{theme}" href="{src}" title="{e(self.t["features"]["zoom"])}">'
                f'<img src="{src}" width="{width}" height="{height}" alt="{e(alt)}"{loading}>'
                f'<span class="chip small zoom" aria-hidden="true">'
                f'{"" if small else e(self.t["features"]["zoom_short"])}</span></a>'
            )
        note = f'<figcaption aria-hidden="true">{e(caption)}</figcaption>' if caption else ""
        kind = " thumb wide" if wide else " thumb" if small else ""
        return f'<figure class="shot{kind}">{pictures}{note}</figure>'

    @staticmethod
    def head(title: str, lead: str, before: str = "", plain: bool = True, after: str = "", note: str = "") -> str:
        return f"""<section class="page-head{' plain' if plain else ''}">
<div>
{before}<h1>{e(title)}</h1>
<p class="lead">{e(lead)}</p>
{note}</div>
{after}</section>"""

    def star(self) -> str:
        return f'<a class="star-link" href="{release.REPO}"><span aria-hidden="true">☆</span> {e(self.t["blog"]["star"])}</a>'

    def blog(self) -> None:
        b = self.t["blog"]
        index = self.path("blog")
        entries = []
        for i, post in enumerate(b["post"]):
            here = self.page("blog", i)
            title, lead, kind = (e(post[k]) for k in ("title", "lead", "kind"))
            image = stamped(f'static/img/screens/{self.lang}/light/{post["image"]}.jpg')
            entries.append(f"""<a class="post-link" href="{self.root(index) + here}">
<img src="{self.root(index) + image}" alt="" loading="lazy">
<div><span class="layer">{kind}</span><h2>{title} ↗</h2><p>{lead}</p></div></a>""")
            sections = "".join(f'<h2>{e(h)}</h2><p>{e(p)}</p>' for h, p in post["sections"])
            if "example" in post:
                example = next(f for f in self.t["library"]["files"] if f["id"] == post["example"])
                sections += f'<p><a download href="{self.root(here)}static/examples/{e(example["file"])}.spark">{e(example["name"])} · .spark</a></p>'
            if "source" in post:
                sections += f'<p><a href="https://docs.lightburnsoftware.com/latest/GetStarted/InstallLightBurn/">{e(post["source"])}</a></p>'
            body = f"""<article class="article">
<a href="{self.link(here, 'blog')}">← {e(b['back'])}</a>
<p class="layer">{kind}</p><h1>{title}</h1><p class="lead">{lead}</p>
{self.shot(here, post['image'], post['alt'])}
{sections}
<div class="actions"><a class="button primary" href="{self.link(here, 'download')}">{e(self.t['nav']['download'])}</a>
<a class="button" href="{self.link(here, 'features', post['area'])}">{e(b['guide'])}</a>{self.star()}</div>
</article>"""
            self.layout(here, post["title"], post["lead"], body, "blog", area=i)
        body = self.head(b["title"], b["lead"]) + '<div class="posts">' + "".join(entries) + '</div>'
        self.layout(index, b["title"], b["lead"], body, "blog")

    def opening(self, here: str, h: dict) -> str:
        """Use the film artwork, with live text and a plain link to the localized film."""
        image = self.root(here) + stamped(STUDIO_IMAGES + "laser.webp")
        small = self.root(here) + stamped(STUDIO_IMAGES + "laser-small.webp")
        return f"""<section class="hero">
<picture class="hero-art">
<source media="(max-width: 600px)" srcset="{small}">
<img src="{image}" width="1672" height="941" fetchpriority="high" alt="{e(h['poster_alt'])}">
</picture>
<div class="hero-copy">
<p class="layer">{e(h['tag'])}</p>
<h1>{e(h['title'])} <span>{e(h['accent'])}</span></h1>
<p class="lead">{e(h['lead'])}</p>
<div class="actions">
<a class="button primary" href="{self.link(here, 'download')}">
{DOWNLOAD_ICON}{e(h['download'])}</a>
<a class="button watch" href="{e(h['spot'])}" rel="noreferrer" title="YouTube">
<svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" width="20" height="20" aria-hidden="true">
<circle cx="12" cy="12" r="9.5" fill="none"/><path d="M10 8l6 4-6 4Z"/></svg>
{e(h['watch'])} <time datetime="PT1M37S">1:37</time></a>
</div>
<p class="fine">{e(h['under'])}</p>
<div class="hero-links">
<a href="{self.link(here, 'videos')}">{e(self.t['videos']['course'])} →</a>
{self.star()}<a href="{self.link(here, 'blog')}">Blog →</a></div>
{self.hero_support()}
</div></section>"""

    def sample(self, here: str, sample: dict) -> str:
        """A single project in three states. Native radio buttons also work offline."""
        choices, phases = "", ""
        zoom = self.t["features"]
        for item in sample["phase"]:
            key = e(item["image"])
            src = self.root(here) + stamped(STUDIO_IMAGES + key + ".webp")
            link = self.link(here, "features", item["area"]) + "#" + item["group"]
            checked = " checked" if key == "series" else ""
            choices += (
                f'<label><input type="radio" name="phase" id="pick-{key}" '
                f'aria-controls="phase-{key}"{checked}><span>{e(item["label"])}</span></label>'
            )
            note = f'<figcaption>{e(sample["note"])}</figcaption>' if sample["note"] else ""
            phases += f"""<div class="phase" id="phase-{key}">
<h3>{e(item['label'])}</h3>
<figure class="shot"><a href="{src}" title="{e(zoom['zoom'])}">
<img src="{src}" width="1600" height="1000" loading="lazy" alt="{e(item['alt'])}">
<span class="chip small zoom" aria-hidden="true">{e(zoom['zoom_short'])}</span></a>{note}</figure>
<div class="phase-copy">
<p>{e(item['text'])}</p>
<a class="go feature-link" href="{e(link)}">{e(item['link'])}</a></div>
</div>"""
        return f"""<section class="sample" id="{e(sample['id'])}">
<div class="sample-heading">
<p class="layer">{e(sample['layer'])}</p>
<h2>{e(sample['title'])}</h2>
<p class="sample-story">{e(sample['story'])}</p>
<fieldset aria-label="{e(sample['choose'])}">{choices}</fieldset>
</div>
<div class="phases" aria-live="polite">{phases}</div>
<div class="sample-get">{showcase.project_links(self, here)}
<a class="feature-link go" href="{self.link(here, 'videos')}">{e(self.t['workshop']['film'])}</a></div>
</section>"""

    def gallery(self, here: str, gallery: dict) -> str:
        """Each material links to the group that explains the associated tool."""
        sheet = self.root(here) + stamped(STUDIO_IMAGES + "materials.webp")
        items = ""
        for item in gallery["items"]:
            link = self.link(here, "features", item["area"]) + "#" + item["group"]
            items += (
                f'<li><a href="{e(link)}"><span class="material material-{e(item["key"])}">'
                f'<img src="{sheet}" width="1536" height="1024" alt="" loading="lazy"></span>'
                f'<strong>{e(item["title"])}</strong><span class="feature-link go">{e(item["link"])}</span>'
                f'</a></li>'
            )
        return f"""<section class="gallery">
<p class="layer">{e(gallery['layer'])}</p>
<h2>{e(gallery['title'])}</h2>
<ul>{items}</ul><p class="fine">{e(gallery['note'])}</p></section>"""

    # -- pages ------------------------------------------------------------

    def home(self) -> None:
        t, here = self.t, self.path("home")
        h = t["home"]
        by_slug = {a["slug"]: a for a in self.areas}
        total = len(h["step"])

        def step(index: int, s: dict, last: bool) -> str:
            label = h["step_label"].replace("{n}", str(index)).replace("{total}", str(total))
            parts = [
                f'<p class="layer">{e(label)} · {e(s["label"])}</p>',
                f'<h3>{e(s["title"])}</h3>',
            ]
            parts += [f"<p>{e(text)}</p>" for text in s["text"]]
            if s.get("controls"):
                ranges = {"w": (60, 140, 5, 100), "d": (40, 110, 5, 70), "h": (20, 60, 5, 40), "n": (1, 3, 1, 2)}
                parts.append('<form class="controls">' + "".join(
                    f'<div><label for="i-{key}">{e(h["controls"][key])}</label>'
                    f'<output for="i-{key}" id="o-{key}"></output>'
                    f'<input type="range" id="i-{key}" min="{lo}" max="{hi}" step="{by}" value="{value}"></div>'
                    for key, (lo, hi, by, value) in ranges.items()
                ) + '</form><p class="readout" id="summary"></p>')
            parts += [
                f'<p class="readout" id="{name}"{" aria-live=polite" if name == "nest-out" else ""}></p>'
                for name in s.get("readouts", [])
            ]
            if s.get("links"):
                links = "".join(
                    f'<a class="chip go" href="{self.link(here, "features", slug)}">'
                    f'{e(by_slug[slug]["title"])}</a>'
                    for slug in s["links"]
                )
                parts.append(f'<p class="fine more-label">{e(h["links_label"])}</p><p class="more">{links}</p>')
            inner = f'<div class="pin">{"".join(parts)}</div>' if last else "".join(parts)
            return (
                f'<section class="step{" last" if last else ""}" id="s{index}" data-layer="{index}">'
                f"{inner}</section>"
            )

        steps = "".join(step(i, s, i == total) for i, s in enumerate(h["step"], 1))
        # One button per step beside the stage: where the story is, and a way to jump.
        stepper = "".join(
            f'<a class="chip small" href="#s{i}" aria-label="{i} · {e(s["label"])}">'
            f'<b>{i}</b><span>{e(s["label"])}</span></a>'
            for i, s in enumerate(h["step"], 1)
        )
        w = t["workshop"]
        areas = [w["overview"], *[x["label"] for x in h["highlight"]]]
        controls = showcase.options(areas, h["workspace"], "tour-choices")
        highlights = ""
        for x in h["highlight"]:
            points = "".join(f"<li>{e(point)}</li>" for point in x["points"])
            highlights += (
                f'<section class="highlight"><div class="highlight-text">'
                f'<h3>{e(x["title"])}</h3><p>{e(x["text"])}</p><ul class="ticks">{points}</ul>'
                f'<a class="feature-link go" href="{self.link(here, "features", x["area"])}">'
                f'{e(x["link"])}</a></div>{self.shot(here, x["image"], x["alt"])}</section>\n'
            )
        faq = "".join(
            f'<details><summary>{e(x["q"])}</summary><p>{e(x["a"])}</p></details>' for x in h["faq"]
        )
        o = h["open"]
        inlay = self.root(here) + stamped(STUDIO_IMAGES + "inlay.webp")
        body = f"""{self.opening(here, h)}
<div class="home-content">
{self.sample(here, h['sample'])}
<div class="material-strip">
{self.gallery(here, h['gallery'])}
<a class="feature-link go" href="{self.link(here, 'library')}">{e(w['gallery'])}</a></div>
<section class="tool-tour" id="{e(h['areas_id'])}">
<div class="tour-heading"><h2>{e(h['workspace'])}</h2>
<a class="feature-link go" href="{self.link(here,'features')}">{e(w['contents'])}</a></div>
<div class="release-links">{self.updates_link(here)}{self.highlight_link(here)}</div>
{controls}
<div class="tour-pages">
<section class="highlight workspace">
<div class="highlight-text"><h3>{e(h['workspace_title'])}</h3>
<p>{e(h['workspace_lead'])}</p>
<a class="feature-link go" href="{self.link(here,'download')}#demo">{e(h['actions'][0]['label'])}</a>
</div>{self.shot(here, h['image'], h['image_alt'])}</section>
{highlights}</div>
</section>
<details class="walk" id="{e(h['story_id'])}">
<summary>{menu_icon('scatole')}<span>{e(w['tour'])}<small>{e(h['story_lead'])}</small></span></summary>
<div class="story">
<div class="stage-col"><div class="stage-sticky">
<div class="stage-head"><p class="caption" id="caption" aria-hidden="true"></p>
<nav class="stepper" id="stepper" aria-label="{e(h['steps_label'])}">{stepper}</nav></div>
<div class="stage" id="stage" role="img" aria-label="{e(h['stage_label'])}"><div class="scene" id="scene"></div></div>
</div></div>
<div class="steps">
<section class="step intro" id="s0" data-layer="0">
<p class="layer">{e(h['story_layer'])}</p>
<h2>{e(h['story_title'])}</h2>
<p class="lead">{e(h['story_lead'])}</p>
<p class="fine">{e(h['fine'])}</p>
</section>
{steps}
</div>
</div>
</details>
<section class="after faq" id="faq">
<div><p class="layer">{e(h['faq_layer'])}</p><h2>{e(h['faq_title'])}</h2></div>
<div>{faq}</div></section>
<section class="participate"><div><p class="layer">{e(o['layer'])}</p><h2>{e(w['join'])}</h2></div>
<div><p>{e(w['ask'])}</p>{self.buttons(here, o['actions'] + self.support_link(), main=False)}</div></section>
<section class="closing">
<div>
<h2>{e(h['closing_title'])}</h2>
<p class="lead wide">{e(h['closing_text'])}</p>
{self.buttons(here, h['closing_actions'])}
</div><img src="{inlay}" loading="lazy" width="1104" height="622" alt="">
</section>
{self.pager(here, "home")}</div>"""
        title = f"{t['name']} — {h['title']} {h['accent']}"
        self.layout(here, title, h["description"], body, "home", ("story.js",), h["strings"])

    def availability(self, feature: dict) -> str:
        if feature.get("since", 0) <= int(REVISION):
            return ""
        return f'<span class="in-development">{e(self.t["updates"]["preview"])} · {feature["since"]}</span>'

    def highlight_link(self, here: str) -> str:
        href = self.link(here, "download") + "#highlights-" + release.REVISION
        return f'<a class="feature-link go" href="{href}">{e(self.t["packages"]["highlight_news"])}</a>'

    def highlight_gallery(self, here: str, scene: str = "") -> str:
        cards = []
        for name, area, alt, title, body in self.t["packages"]["highlight_cards"]:
            if scene and scene != area:
                continue
            src = self.root(here) + stamped(STUDIO_IMAGES + name + ".webp")
            cards.append(
                f'<figure><a href="{src}"><img loading="lazy" src="{src}" alt="{e(alt)}"></a>'
                f'<figcaption><strong>{e(title)}</strong>{e(body)}</figcaption></figure>'
            )
        if not cards:
            return ""
        grid = '<div>' + "".join(cards) + '</div>'
        if not scene:
            return grid
        return (f'<section class="beta-preview"><h2>{release.TAG[1:]} · Build {release.REVISION}</h2>'
                f'{grid}{self.highlight_link(here)}</section>')

    def updates_link(self, here: str) -> str:
        u = self.t["updates"]
        return (f'<a class="feature-link go" href="{self.link(here, "features")}#{e(u["id"])}">'
                f'{e(u["link"])}</a>')

    def updates(self, here: str) -> str:
        u = self.t["updates"]
        commands = [(x["since"], self.link(here, "features", a["slug"]) + "#" + feature_id(g, x), x["name"])
                    for a in self.areas for g in a["group"] for x in g["features"] if "since" in x]
        guide_links = "".join(
            f'<li><a href="{self.link(here, "features", a["slug"])}#{feature_id(g, x)}">{e(x["guide_title"])}</a></li>'
            for a in self.areas for g in a["group"] for x in g["features"] if "guide_image" in x
        )
        commands.sort(key=lambda row: -row[0])
        groups = []
        for preview in (False, True):
            links = [f'<li><a href="{url}">{e(name)}</a></li>'
                     for rev, url, name in commands
                     if (rev > int(REVISION)) == preview]
            if not links:
                continue
            title = u["preview"] if preview else u["released"].format(revision=REVISION)
            note = f'<p>{e(u["notice"].format(revision=REVISION))}</p>' if preview else ""
            compatibility = "" if preview else f'<p class="fine">{e(u["compatibility"])}</p>'
            groups.append(f'<div><h3>{e(title)}</h3>{note}<ul>{"".join(links)}</ul>{compatibility}</div>')

        return f"""<section class="updates" id="{e(u['id'])}">
<h2>{e(u['title'])}</h2>
{self.highlight_link(here)}
<div class="update-groups"><div><h3>{e(u["guide"])}</h3><p>{e(u["intro"])}</p></div>
<div><ul>{guide_links}</ul><p>{e(u["windows"])}</p></div></div>
{self.scan_example()}
<div class="update-groups">{''.join(groups)}</div></section>"""

    def scan_example(self) -> str:
        u = self.t["updates"]
        # Rounded software estimates in seconds for the same two 20 mm squares.
        options, views = "", ""
        for gap, times in ((1, (216, 221)), (80, (611, 222))):
            checked = " checked" if gap == 80 else ""
            options += (f'<label><input type="radio" name="gap" aria-controls="gap-{gap}"'
                        f' value="{gap}"{checked}><span>{gap} mm</span></label>')
            bars = ""
            for mode, seconds in zip(("together", "individual"), times):
                bars += (f'<div><span>{e(u[mode])}</span><b>{seconds // 60} min {seconds % 60:02} s</b></div>'
                         f'<meter min="0" max="611" value="{seconds}" aria-label="{e(u[mode])}"></meter>')
            winner = u["together"] if times[0] < times[1] else u["individual"]
            x = (180 - gap - 40) / 2
            views += f"""<div class="scan-view" id="gap-{gap}">
<svg viewBox="0 0 180 32" fill="none" aria-hidden="true">
<path stroke="var(--cut)" stroke-width=".6" stroke-dasharray="2 1" d="M{x+20} 16h{gap}"/>
<g stroke="var(--shape)" stroke-width=".6" fill="url(#hatch)">
<rect x="{x}" y="6" width="20" height="20"/><rect x="{x+20+gap}" y="6" width="20" height="20"/>
</g></svg>
{bars}<p>{e(u['chosen'])} · <strong>{e(winner)}</strong></p></div>"""
        status = u["preview"] if int(REVISION) < 787 else u["released"].format(revision=REVISION)
        return f"""<div class="scan-example">
<div><p class="layer">{e(u['example'])} · {e(status)}</p>
<h3>{e(u['question'])}</h3><p>{e(u['explanation'])}</p><p class="fine">{e(u['setup'])}</p></div>
<fieldset><legend>{e(u['gap'])}</legend>{options}
<svg width="0" height="0" aria-hidden="true"><defs>
<pattern id="hatch" width="2" height="2" patternUnits="userSpaceOnUse">
<path stroke="var(--shape)" stroke-width=".45" d="M0 1h2"/></pattern></defs></svg>
{views}</fieldset></div>"""

    def directory(self, here: str) -> str:
        labels = self.t["search"]
        links = []
        others = [site for site in self.sites if site is not self]
        for site in others:
            if command_layout(site.areas) != command_layout(self.areas):
                raise ValueError(f"Command translations do not align: {self.lang} and {site.lang}")
        for i, area in enumerate(self.areas):
            url = self.link(here, "features", area["slug"])
            for j, group in enumerate(area["group"]):
                for k, feature in enumerate(group["features"]):
                    fragment = feature_id(group, feature)
                    aliases = " ".join(site.areas[i]["group"][j]["features"][k]["name"] for site in others)
                    words = " ".join(feature.get(field, "") for field in ("text", "how", "after", "guide_title", "guide_text"))
                    key = f'<kbd>{e(feature["keys"])}</kbd>' if feature.get("keys") else ""
                    links.append(
                        f'<li data-words="{e(words)}" data-alias="{e(aliases)}"><a href="{url}#{fragment}">'
                        f'<strong>{e(feature["name"])}</strong>{key}'
                        f'<small>{e(area["title"])} · {e(group["title"])}</small>{self.availability(feature)}</a></li>'
                    )
        return f"""<section class="finder" id="search" aria-label="{e(labels['label'])}">
<div role="search" hidden>
<label for="query">{e(labels['label'])}</label>
<div class="query-row"><input id="query" type="search" autocomplete="off" maxlength="120"
 aria-controls="matches" placeholder="{e(labels['placeholder'])}">
<button class="chip" type="button" id="clear" hidden>{e(labels['clear'])}</button></div>
<p class="fine" id="result-count" role="status" data-none="{e(labels['none'])}"
 data-count="{e(labels['count'])}">{e(labels['hint'])}</p></div>
<details><summary>{e(labels['all'])} ({len(links)})</summary>
<ul id="matches">{''.join(links)}</ul></details></section>"""

    @staticmethod
    def rosette(annotated: bool = False) -> str:
        """One schematic for the example file and the three project illustrations."""
        petals = "".join(
            f'<use href="#petal" transform="rotate({i * 22.5} 100 100)"/>' for i in range(16)
        )
        highlight = """
<g class="accent" transform="rotate(-45 100 100)" stroke-linecap="round">
<use href="#petal-curve" stroke-width="1.7"/>
<g class="handles">
<path d="M145 100L160 92.6L178 100L160 107.4Z" stroke-width=".55" stroke-dasharray="1.4 1.2"/>
<g fill="var(--paper)" stroke-width=".84"><circle cx="145" cy="100" r="1.75"/><circle cx="178" cy="100" r="1.75"/>
<circle cx="160" cy="92.6" r="1.15"/><circle cx="160" cy="107.4" r="1.15"/></g></g>
<g stroke-width="1.45" transform="rotate(-90 100 100)">
<circle class="trace" cx="100" cy="100" r="80.2" pathLength="1"/>
<circle class="front" cx="100" cy="100" r="88.6" pathLength="1"/>
</g></g>""" if annotated else ""
        return f"""<svg viewBox="0 0 200 200" stroke="currentColor" stroke-width=".8" fill="none" aria-hidden="true">
<defs><g id="petal"><path id="petal-curve" d="M145 100Q160 92.6 178 100Q160 107.4 145 100Z"/>
<circle cx="184.5" cy="100" r="2.1"/>
<g transform="rotate(11.25 100 100)"><circle cx="184.5" cy="100" r="2.1"/>
<path fill="currentColor" d="M156 100Q166 94 176 100Q166 106 156 100 M120 100Q130 91 140 100Q130 109 120 100"/></g></g></defs>
<circle cx="100" cy="100" r="92"/><circle cx="100" cy="100" r="42.5"/>
<circle cx="100" cy="100" r="80.2"/><circle cx="100" cy="100" r="88.6"/>
<circle cx="100" cy="100" r="3.2"/>{petals}{highlight}</svg>"""

    def demo(self, here: str) -> str:
        demo = self.t["demo"]
        path = self.root(here) + "static/examples/" + demo["file"]
        steps = "".join(f"<li>{e(step)}</li>" for step in demo["steps"])
        return f"""<section class="demo" id="demo">
<div><p class="layer">{e(demo['label'])}</p><h2>{e(demo['title'])}</h2>
<p class="fine">{e(demo['meta'])}</p>
<a class="button primary" href="{e(path)}" download>{e(demo['download'])} · .spark</a>
<ol>{steps}</ol></div>{self.rosette()}</section>"""

    def architecture(self, here: str) -> str:
        """Keep release checks and historical simulator runs on their own revisions."""
        block, demo = self.technical, self.t["demo"]
        a = block["architecture"]
        beta, sim = VERIFICATION["release"], VERIFICATION["simulation"]
        example = self.root(here) + "static/examples/" + demo["file"]

        def count(n: int) -> str:
            return f"{n:,}".replace(",", a["separator"])

        steps = "".join(
            f'<details name="rosette"{" open" if i == 1 else ""}>'
            f'<summary><span aria-hidden="true">{i:02}</span>{e(item["title"])}</summary>'
            f'<p>{e(item["text"])}</p></details>'
            for i, item in enumerate(a["step"], 1)
        )
        captions = "".join(f'<span>{e(item["caption"])}</span>' for item in a["step"])
        components = "".join(
            f'<dt>{e(row["tools"])}</dt><dd><strong>{e(row["name"])}</strong>{e(row["text"])}</dd>'
            for row in a["component"]
        )
        results = "".join(
            f'<p><strong>{e(count(beta[field]))}</strong>{e(a[label])}</p>'
            for field, label in (("workspace", "rust"), ("scripts", "scripts"))
        )
        stream = a["stream_result"].format(lines=count(sim["stream_lines"]))
        duration = a["duration_result"].format(lines=count(sim["session_lines"]), cycles=count(sim["hold_cycles"]))
        return f"""<section class="group architecture" id="{e(block['id'])}">
<div class="workflow">
<div class="intro"><h2>{e(block['title'])}</h2><p>{e(a['intro'])}</p></div>
<div class="stages">{steps}</div>
<figure>{self.rosette(annotated=True)}
<figcaption>{e(a['diagram'])}<span class="captions">{captions}</span></figcaption></figure>
</div>
<div class="technical-row" id="{e(a['engine'])}">
<div><h3>{e(a['technology'])}</h3><p>{e(a['native'])}</p></div>
<dl>{components}</dl></div>
<div class="technical-row" id="{e(a['performance'])}">
<div><p class="layer">{e(a['version'].format(revision=beta['revision']))}</p>
<h3>{e(a['tests'])}</h3>
<time datetime="{beta['checked'].isoformat()}">{e(a['date'].format(date=beta['checked']))}</time></div>
<div><div class="test-counts">{results}</div><p>{e(a['scope'])}</p>
<details class="simulator-tests"><summary>{e(a['method'])}</summary>
<p class="layer">{e(a['history'].format(revision=sim['revision']))}</p>
<h4>{e(a['stream'])}</h4><p>{e(stream)}</p>
<h4>{e(a['duration'])}</h4><p>{e(duration)}</p>
<p>{e(a['limit'])}</p></details></div></div>
<div class="technical-row">
<div><h3>{e(a['example'])}</h3><p>{e(a['try'])}</p></div>
<div class="more"><a class="button primary" download href="{e(example)}">{e(demo['download'])} · .spark</a>
<a class="button" href="{self.link(here, 'download')}#demo">{e(a['guide'])}</a></div>
</div></section>"""

    def features(self) -> None:
        t, here = self.t, self.path("features")
        f = t["features"]
        body = f"""{self.head(f['title'], f['lead'])}
{self.directory(here)}
{self.updates(here)}
<section class="section">{self.overview(here)}</section>"""
        self.layout(here, f["title"], f["description"], body, "features", ("search.js",))

    def command_picture(self, here: str, feature: dict) -> str:
        """Keep each step readable and zoomable even without scripting."""
        steps = feature.get("steps")
        if not steps:
            if not feature.get("image"):
                return ""
            return self.shot(here, feature["image"], feature["alt"], small=True)
        f = self.t["features"]
        buttons = "".join(f'<button type="button">{e(step["label"])}</button>' for step in steps)
        frames = "".join(self.shot(here, step["image"], step["alt"], step["alt"], small=True)
                         for step in steps)
        return f"""<div class="walkthrough">
<div class="walkthrough-bar" hidden>
<div class="choices" role="group" aria-label="{e(feature['name'])}">{buttons}</div>
<button type="button" class="replay" data-play-label="{e(f['play_steps'])}"
 data-pause-label="{e(f['pause_steps'])}">{e(f['play_steps'])}</button>
</div>{frames}</div>"""

    def area(self, index: int) -> None:
        t, a = self.t, self.areas[index]
        here = self.path("features", a["slug"])
        f = t["features"]
        menu = next(m for m in t["menu"] if m["key"] == a["menu"])

        def row(x: dict, fragment: str) -> str:
            key = f' <kbd>{e(x["keys"])}</kbd>' if x.get("keys") else ""
            use = "".join(
                f"<dt>{e(f[label])}</dt><dd>{e(x[label])}</dd>" for label in ("how", "after") if x.get(label)
            )
            picture = self.command_picture(here, x)
            preview = ""
            if "guide_image" in x:
                src = self.root(here) + stamped(f'static/img/guide/{x["guide_image"]}.webp')
                title = e(x["guide_title"])
                words = e(x["guide_text"])
                preview = f"""<div class="guide-preview">
<p class="layer">{e(t["updates"]["guide"])}</p><h4>{title}</h4><p>{words}</p>
<figure class="shot"><a href="{src}" title="{e(f['zoom'])}">
<img src="{src}" alt="{title}" loading="lazy"><span class="chip small zoom" aria-hidden="true">{e(f['zoom_short'])}</span></a>
<figcaption>{e(t["updates"]["intro"])}</figcaption></figure></div>"""
                preview += f'<p class="layer">{e(t["updates"]["earlier"])}</p>'
            notes = f'<dl class="use">{use}</dl>' if use else ""
            return (f'<li><details id="{fragment}"><summary><strong>{e(x["name"])}{key}{self.availability(x)}</strong></summary>'
                    f'<div>{preview}<p>{e(x["text"])}</p>{notes}{picture}</div></details></li>')

        sections = ""
        for g in a["group"]:
            rows = "".join(row(x, feature_id(g, x)) for x in g["features"])
            w = t["workshop"]
            toggle = (f'<button type="button" class="expand" hidden data-close="{e(w["hide"])}">'
                      f'{e(w["show"])}</button>') if len(g["features"]) > 1 else ""
            picture = self.shot(here, g["image"], g["alt"], g["alt"]) if g.get("image") else ""
            if g.get("film"):
                picture = self.film(here, g["film"], g["alt"])
            sections += (
                f'<section class="group" id="{g["id"]}">'
                f'<h2>{e(g["title"])}</h2><p class="lead wide">{e(g["text"])}</p>'
                f'{picture}{toggle}<ul class="specs manual">{rows}</ul></section>\n'
            )
        toc = "".join(f'<a class="chip" href="#{g["id"]}">{e(g["title"])}</a>' for g in a["group"])
        # The index of the page stays in view under the top bar; chrome.js marks
        # the group being read.
        local = (
            f'<nav class="local" aria-label="{e(f["toc"])}"><span class="fine">{e(f["toc"])}</span>'
            f'<div class="more">{toc}</div></nav>\n'
        )
        before = (
            f'<p class="crumb"><a class="chip small back" href="{self.link(here, "features")}">'
            f'{e(t["nav"]["all"])}</a><span class="layer">{e(menu["title"])}</span></p>\n'
        )
        scene = (
            f'<figure class="sheet" data-scene="{a["scene"]}" role="img" '
            f'aria-label="{e(f["scene_label"])}: {e(a["title"])}" data-replay="{e(t["workshop"]["replay"])}">'
            f'<figcaption class="fine">{e(f["scene_fine"])}</figcaption></figure>\n'
        )

        interactive = showcase.play(a["scene"], t["play"])
        if interactive:
            scene = interactive
        body = f"""{self.head(a['title'], a['summary'], before, plain=False, after=scene)}
{local}{sections}{self.highlight_gallery(here, a["scene"])}{self.pager(here, "features", index)}"""
        self.layout(here, a["title"], a["summary"], body, a["slug"],
                    () if interactive else ("scenes.js",), None if interactive else t["scenes"], area=index)

    def simple(self, key: str) -> None:
        """A text page: heading, lead, then titled blocks of paragraphs, rows,
        commands and links."""
        t, here = self.t, self.path(key)
        p = t[key]
        blocks = []
        for block in p["block"]:
            if key == "download" and (block in p["block"][:2] or "row" in block):
                continue
            if "architecture" in block:
                blocks.append(self.architecture(here))
                continue
            parts = [f"<h2>{e(block['title'])}</h2>"]
            if "lead" in block:
                parts.append(f'<p class="lead">{e(block["lead"])}</p>')
            parts += [f"<p>{e(text)}</p>" for text in block.get("text", [])]
            if "contact" in block:
                parts.append(f'<p data-privacy-contact="{e(block["contact"])}">{e(block["fallback"])}</p>')
            if "row" in block:
                rows = "".join(
                    f"<tr><th scope=\"row\">{e(r['name'])}</th>"
                    f"<td>{e(r['text'].replace('{revision}', REVISION))}</td></tr>"
                    for r in block["row"]
                )
                parts.append(f'<div class="table"><table>{rows}</table></div>')
            if "code" in block:
                # chrome.js shows the button where the browser can copy.
                parts.append(
                    f'<div class="code"><button type="button" class="chip small copy" hidden '
                    f'data-done="{e(t["nav"]["copied"])}">{e(t["nav"]["copy"])}</button>'
                    f'<pre><code>{e(chr(10).join(block["code"]))}</code></pre></div>'
                )
            if "links" in block:
                parts.append(self.buttons(here, block["links"], main=False))
            mark = f' class="group" id="{e(block["id"])}"' if "id" in block else ""
            blocks.append(f"<section{mark}>{''.join(parts)}</section>")
        # A long text page gets the same index as an area page: jump or scroll.
        named = [block for block in p["block"] if "id" in block]
        local = ""
        if len(named) > 3:
            toc = "".join(
                f'<a class="chip" href="#{e(b["id"])}">{e(b.get("short", b["title"]))}</a>' for b in named
            )
            label = t["features"]["toc"]
            local = (
                f'<nav class="local" aria-label="{e(label)}"><span class="fine">{e(label)}</span>'
                f'<div class="more">{toc}</div></nav>\n'
            )
        lead = p["lead"].replace("{revision}", REVISION)
        note = ""
        if key in ("download", "status"):
            source = t["sources"]
            if release.SOURCE in release.DIGESTS:
                note += self.buttons(here, [
                    {"label": source["available"].replace("{revision}", REVISION),
                     "href": release.BASE + release.SOURCE},
                    {"label": "SHA-256", "href": release.BASE + release.SOURCE + ".sha256"},
                ], main=False)
            else:
                note += self.buttons(here, [
                    {"label": source["available"].replace("{revision}", REVISION),
                     "href": release.SOURCE_URL},
                    {"label": "SHA256SUMS", "href": release.BASE + "SHA256SUMS"},
                    {"label": "Ed25519", "href": release.BASE + "SHA256SUMS.sig"},
                ], main=False)
        prose = "prose project" if key == "status" else "prose"
        if key == "download":
            image = self.root(here) + stamped(STUDIO_IMAGES + "laser.webp")
            head = showcase.download(self, here, REVISION, DOWNLOAD_ICON, note, image)
            beta = t["packages"]
            head += f"""<section class="beta-preview" id="highlights-{release.REVISION}"><span id="beta-836"></span><span id="beta-837"></span><span id="beta-803"></span><span id="beta-804"></span><span id="beta-826"></span><span id="beta-830"></span>
<p class="layer">SparkLine Studio · {release.TAG[1:]} · Build {release.REVISION}</p>
<h2>{e(beta['highlight_title'])}</h2><p>{e(beta['highlight_intro'])}</p>
<a class="button" href="{release.PAGE}">{e(beta['highlight_action'])}</a>
{self.highlight_gallery(here)}<h3>{e(beta["highlight_heading"])}</h3><p>{e(beta['highlight_more'])}</p></section>"""
            blocks.insert(0, self.demo(here))
        elif key == "privacy":
            head = self.head(p["title"], lead, before=f'<p class="fine">{e(p["updated"])}</p>')
        else:
            image = self.root(here) + stamped(STUDIO_IMAGES + "inlay.webp")
            head, background = showcase.workshop(self, here, image)
            blocks.insert(1, background + note)
            w = t["workshop"]
            blocks.insert(-2, f'<div class="join"><h2>{e(w["join"])}</h2><p>{e(w["ask"])}</p></div>')
        pager = self.pager(here, key) if key != "privacy" else ""
        body = f"""{head}
{local}<div class="{prose}">{''.join(blocks)}</div>
{self.support(here) if key in ("status", "download") else ""}{pager}"""
        self.layout(here, p["title"], lead, body, key, ("privacy.js",) if key == "privacy" else ())

    def missing(self) -> None:
        """The page a wrong address gets; the first language only."""
        m = self.t["missing"]
        body = self.head(m["title"], m["lead"], note=self.buttons("", m["actions"]))
        self.layout("", m["title"], m["lead"], body, "missing")

    def build(self) -> dict[str, str]:
        self.home()
        self.blog()
        showcase.library(self)
        cover = self.root(self.path("videos")) + stamped(STUDIO_IMAGES + f"share-{self.lang}.jpg")
        showcase.videos(self, cover)
        self.features()
        for index in range(len(self.areas)):
            self.area(index)
        self.simple("download")
        self.simple("status")
        self.simple("privacy")
        if self.lang == LANGS[0]:
            self.missing()
        return self.pages


def check_links(pages: dict[str, str]) -> list[str]:
    """Every relative href and src must resolve to a generated file."""
    problems = []
    anchors = {}
    for page, text in pages.items():
        ids = re.findall(r'\sid="([^"]+)"', text)
        if len(set(ids)) != len(ids):
            problems.append(f"{page}: duplicate element ID")
        anchors[page] = set(ids)
    for page, text in pages.items():
        folder = (OUT / page).parent
        for target in re.findall(r'(?:href|src)="([^"]+)"', text):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            path, _, fragment = html.unescape(target).partition("#")
            resolved = (folder / path.split("?")[0]).resolve() if path else OUT / page
            if resolved.is_dir():
                resolved = resolved / "index.html"
            if (not resolved.is_relative_to(OUT) or not resolved.is_file()
                    or fragment and fragment not in anchors.get(resolved.relative_to(OUT).as_posix(), set())):
                problems.append(f"{page}: {target}")
    return problems


def build() -> int:
    check_screenshots(ROOT / "static")
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT / "static")
    (OUT / ".nojekyll").write_text("", "utf-8")
    # tools/pages.sh replaces the entire published tree, including the Pages domain.
    (OUT / "CNAME").write_text(release.SITE_DOMAIN + "\n", "utf-8")
    pages: dict[str, str] = {}
    sites = [Site(lang) for lang in LANGS]
    problems = []
    for site in sites:
        site.sites = sites
        # Pages are paired across languages by position: the structure must match.
        if [len(a["group"]) for a in site.areas] != [len(a["group"]) for a in sites[0].areas]:
            problems.append(f"content/{site.lang}/areas.toml: areas and groups differ from {LANGS[0]}")
        if [p["slug"] for p in site.t["blog"]["post"]] != [p["slug"] for p in sites[0].t["blog"]["post"]]:
            raise ValueError("Blog translations are out of sync")
        pages.update(site.build())
    for page, text in pages.items():
        target = OUT / page
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, "utf-8")
    if SITE_URL:
        urls = [f"{SITE_URL}/{page.removesuffix('index.html')}" for page in pages if page.endswith("index.html")]
        (OUT / "sitemap.xml").write_text(
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"<url><loc>{e(url)}</loc></url>\n" for url in urls) + "</urlset>\n", "utf-8")
        key = "c695b63fa6f24192c59fbd2ac65252e5"
        (OUT / f"{key}.txt").write_text(key, "utf-8")
        (OUT / "robots.txt").write_text(f"Sitemap: {SITE_URL}/sitemap.xml\n", "utf-8")
    problems += check_links(pages)
    for problem in problems:
        print(f"broken link — {problem}", file=sys.stderr)
    print(f"{len(pages)} pages written to {OUT.relative_to(ROOT.parent)}")
    # The pages make no difference between tested and untested functions:
    # this line is the reminder of what still awaits the operator's test.
    pending = [
        f"{a['title']}: {x['name']}"
        for a in load(LANGS[0], "areas")["area"] for g in a["group"] for x in g["features"]
        if x.get("pending")
    ]
    if pending:
        print(f"{len(pending)} described functions are still marked pending in areas.toml"
              + (":" if "--pending" in sys.argv[1:] else " (list them with --pending)"))
        if "--pending" in sys.argv[1:]:
            print("\n".join(f"  {line}" for line in pending))
    return 1 if problems else 0


class Preview(http.server.SimpleHTTPRequestHandler):
    """The local preview never lets the browser keep a page: a rebuilt site is
    what the next reload shows."""

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def main() -> int:
    status = build()
    if status == 0 and "--serve" in sys.argv[1:]:
        handler = functools.partial(Preview, directory=str(OUT))
        print(f"http://localhost:{PORT}/  (Ctrl+C to stop)")
        with http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler) as server:
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
    return status


if __name__ == "__main__":
    sys.exit(main())
