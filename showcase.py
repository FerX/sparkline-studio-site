"""Static project previews and the small interactive sections of the site."""
from hashlib import sha256
from html import escape as e
import json
from pathlib import Path
import struct

import release

EXAMPLES = Path(__file__).parent / "static" / "examples"
SYSTEMS = {
    "macOS": (["mac-arm", "mac-intel", "mac-arm-zip", "mac-intel-zip"], [0, 1]),
    "Windows": (["win-setup", "win-zip", "windows"], [2]),
    "Linux": (["deb-x64", "deb-arm", "app-x64", "app-arm", "linux-x64", "linux-arm"], [3]),
}


def artwork(item):
    """Project the actual vector paths. Do not copy document strings or embed file data."""
    data = (EXAMPLES / (item["file"] + ".spark")).read_bytes()
    size = struct.unpack_from("<I", data, 8)[0]
    block = data[48:48+size]
    if data[:8] != b"SPARKPK5" or sha256(block).digest() != data[16:48]:
        raise ValueError(f'Corrupt demo: {item["file"]}')
    doc = json.loads(block)["document"]
    width, height = doc["pages"][0]["size"]
    shapes, cache = [], {}
    for obj in doc["objects"]:
        x, y = obj["origin"]
        w, h = obj["size"]
        shape = obj["geometry"]
        if shape == "Ellipse":
            body = f'<ellipse cx="{w/2:g}" cy="{h/2:g}" rx="{w/2:g}" ry="{h/2:g}"/>'
        else:
            segments = []
            for op in shape["Path"]["ops"]:
                if op == "Z":
                    segments.append("Z")
                    continue
                verb, points = next(iter(op.items()))
                if verb not in ("M", "L", "Q", "C"):
                    raise ValueError("Unsupported path command")
                pairs = [points] if verb in ("M", "L") else points
                segments.append(verb + " ".join(f"{a*w:.2f},{b*h:.2f}" for a, b in pairs))
            body = f'<path d="{"".join(segments)}"/>'
        key = (obj["layer_id"], body)
        css = f'pen-{obj["layer_id"]}' + (" solid" if obj["fill"] else "")
        if key in cache:
            element = f'<use href="#{cache[key]}"/>'
        else:
            name = f'art-{item["id"]}-{len(cache)}'
            cache[key] = name
            element = f'<g id="{name}" class="{css}">{body}</g>'
        shapes.append(f'<g transform="translate({x:g} {y:g})">{element}</g>')
    return (f'<svg class="drawing {item["id"]}" viewBox="0 0 {width:g} {height:g}" '
            f'role="img" aria-label="{e(item["name"])}" fill="none" fill-rule="evenodd">'
            + "".join(shapes) + "</svg>")


def options(labels, label, cls="", current=0):
    buttons = "".join(
        f'<button type="button" aria-pressed="{str(i == current).lower()}">{e(text)}</button>'
        for i, text in enumerate(labels)
    )
    return f'<div class="choices {cls}" role="group" aria-label="{e(label)}" hidden>{buttons}</div>'


def project_links(site, here, guided=False):
    w = site.t["workshop"]
    files = site.t["library"]["files"][:2]
    choices = options([w["one"], w["many"]], w["example"], "file-options") if guided else ""
    rows = ""
    for index, file in enumerate(files):
        href = site.root(here) + "static/examples/" + file["file"] + ".spark"
        note = f'<p>{e(w["series" if index else "trial"])}</p>' if guided else ""
        rows += (f'<div class="file-option">{note}<a class="button{" file-download" if guided else " small"}" '
                 f'download href="{href}">{e(file["name"])} · .spark</a></div>')
    return f'<div class="sample-files">{choices}<div aria-live="polite">{rows}</div></div>'


def library(site):
    here = site.path("library")
    p, w = site.t["library"], site.t["workshop"]
    items = ""
    for file in p["files"]:
        link = site.link(here, "features", file["area"]) + "#" + file["anchor"]
        href = site.root(here) + "static/examples/" + file["file"] + ".spark"
        items += f"""<article class="design" id="{file['id']}" data-kind="{file['kind']+1}">
<div class="blueprint">{artwork(file)}</div>
<div><p class="layer">{e(p['filter'][file['kind']])}</p>
<h2>{e(file['name'])}</h2><p>{e(file['caption'])}</p>
<a class="button" download href="{href}">{e(p['actions'][0])} · .spark</a>
<a class="feature-link go" href="{link}">{e(p['actions'][1])}</a></div></article>"""
    body = f"""<section class="library">
<p class="layer">{e(p['title'])} · .spark</p><h1>{e(p['headline'])}</h1>
<p class="lead">{e(p['lead'])}</p>
{options([p['all'], *p['filter']], p['type'], 'filters')}
<p class="fine">{e(p['art'])}</p>
<p class="safe-note">{e(p['note'])}</p>
{items}
<p class="fine"><a href="{site.root(here)}static/examples/Roboto-LICENSE.txt">{e(p['font'])}</a></p>
</section>
{site.gallery(here, dict(site.t['home']['gallery'], title=p['materials']))}
{site.pager(here, 'library')}"""
    site.layout(here, p["title"], p["lead"], body, "library")


def videos(site, cover):
    here = site.path("videos")
    p, h = site.t["videos"], site.t["home"]
    area = next(a for a in site.areas if a["scene"] == "assistente")
    film = next(g for g in area["group"] if g.get("film") == "assistant")
    link = site.link(here, "features", area["slug"]) + "#" + film["id"]
    alternate = "".join(f'<a href="{site.root(here)+lang.path("videos")}" hreflang="{lang.lang}">'
                        f'{e(p["other"])}</a>' for lang in site.sites if lang is not site)
    icons = {
        "basics": '<path d="M12 9h40v30H12z"/><path fill="var(--panel)" d="M9 6h6v6H9zM49 6h6v6h-6zM9 36h6v6H9zM49 36h6v6h-6z"/>',
        "projects": '<rect x="21" y="2" width="22" height="44" rx="5"/><circle cx="32" cy="12" r="5"/><rect x="25" y="26" width="5" height="10" rx="2"/><path d="M33 26h6l-4 10"/>',
    }
    courses = "".join(f'''<a href="https://www.youtube.com/playlist?list={e(p[key+'_id'])}" rel="noreferrer">
<svg viewBox="0 0 64 48" width="64" height="48" stroke="currentColor" stroke-width="2" fill="none" aria-hidden="true">{icon}</svg>
<span class="layer">{e(p[key+'_label'])}</span><h2>{e(p[key+'_title'])}</h2>
<p>{e(p[key+'_text'])}</p><span class="out">{e(p['watch_list'])}</span></a>''' for key, icon in icons.items())
    body = f"""<section class="watch-page">
<h1>{e(p['learn'])}</h1>
<div class="video-courses">{courses}</div>
<div class="film-lead"><div><p class="layer">{e(p['title'])} · {e(p['language'])} · 1:37</p>
<h2>{e(p['headline'])}</h2><p class="lead">{e(p['lead'])}</p>
<p class="actions"><a class="button primary out" href="{e(h['spot'])}" rel="noreferrer">{e(p['youtube'])}</a>
{alternate}</p></div>
<a class="cover" href="{e(h['spot'])}" aria-label="{e(p['youtube'])}" rel="noreferrer">
<img src="{cover}" alt="{e(h['share_alt'])}" width="1200" height="630" fetchpriority="high"></a></div>
<div class="companion"><a class="feature-link go" href="{site.link(here,'library')}">{e(p['project'])}</a>
{project_links(site, here)}</div><p class="fine">{e(site.t['workshop']['only'])}</p>
<div class="recording">{site.film(here, film['film'], film['alt'])}
<div><p class="layer">{e(p['recording'])}</p><h2>{e(p['example'])}</h2>
<p>{e(p['explain'])}</p><p class="fine">{e(p['silent'])}</p>
<a class="feature-link go" href="{link}">{e(p['more'])}</a></div></div>
<a class="button out" href="https://www.youtube.com/@SparklineStudioLaser" rel="noreferrer">{e(p['channel'])}</a>
</section>{site.pager(here, "videos")}"""
    site.layout(here, p["learn"], p["basics_text"] + " " + p["projects_text"], body, "videos")


def download(site, here, revision, icon, sources, image):
    t = site.t
    p, w, page = t["packages"], t["workshop"], t["download"]
    portable, archives, _, guide, _ = page["block"]
    items = page["actions"][:-1] + portable["links"] + archives["links"]
    files = {item["href"][5:]: item for item in items}
    if set(files) != {key for keys, _ in SYSTEMS.values() for key in keys}:
        raise ValueError("Download selector out of sync with release")
    panels = ""
    for i, (system, (keys, indices)) in enumerate(SYSTEMS.items()):
        formats, links = "", ""
        for key in keys:
            item = files[key]
            name = e(item["label"])
            formats += f'<option value="{key}">{name}</option>'
            filename = release.DOWNLOADS[key]
            suffix = "tar.gz" if filename.endswith(".tar.gz") else filename.rsplit(".", 1)[1].lower()
            links += (f'<a class="button primary" data-system="{system}" data-package="{key}" '
                      f'data-format="{suffix}" data-version="{e(release.TAG[1:])}" '
                      f'data-build="{revision}" href="{e(site.url(here, item["href"]))}">'
                      f'{icon}<span>{e(p["start"])} {name}</span></a>')
        notes = "".join(f'<p><strong>{e(guide["row"][j]["name"])}</strong> · {e(guide["row"][j]["text"])}</p>'
                        for j in indices)
        store = ""
        if system == "Windows":
            store_locale = {"it": "it-IT", "en": "en-US"}[site.lang]
            store = f'<p><a class="button" href="https://apps.microsoft.com/detail/9nwgh9sg5fkc?hl={store_locale}">{e(p["store"])}</a></p>'
        panels += f"""<section class="packages"><h2>{system}</h2>
<p>{e(p['tip'][i])}</p><label hidden>{e(p['variant'])}
<select><option value="">{e(p['choose'])}</option>{formats}</select></label>
<div class="package-links" aria-live="polite">{links}</div>{store}
<details><summary>{e(p['guide'])}</summary>{notes}</details></section>"""
    more = "".join(f'<h3>{e(block["title"])}</h3><p>{e(block["text"][0])}</p>' for block in (portable, archives))
    return f"""<section class="get-app">
<div class="installer">
<p class="layer">SparkLine Studio · {release.TAG[1:]} · Build {revision}</p>
<h1>{e(p['headline'])}</h1><p>{e(p['availability'])}</p>
{options(SYSTEMS.keys(), p['os'], 'systems')}
{panels}
{site.star()}
<p class="fine">{e(p['backup'])}</p>
{site.updates_link(here)}
<a class="chip" href="#highlights-{release.REVISION}">{e(p["highlight_link"].format(build=release.REVISION))}</a>
<details class="archives"><summary>{e(p['all'])}</summary>{more}
<p>{e(page['under'].replace('{revision}', revision))}</p>
{site.buttons(here, page['actions'][-1:], main=False)}{sources}</details></div>
<aside class="first">
<img src="{image}" width="1672" height="941" alt="{e(t['home']['poster_alt'])}">
<div><p class="layer">{e(p['next'])}</p><h2>{e(w['try'])} <em>07.</em></h2>
{project_links(site, here, guided=True)}
<p class="fine">{e(w['only'])}</p>
<a class="feature-link go" href="#demo">{e(p['sim'])}</a></div></aside></section>"""


def workshop(site, here, image):
    t = site.t
    w, p = t["workshop"], t["status"]
    intro = f"""<section class="origin"><div><p class="layer">{e(p['title'])}</p>
<h1>{e(w['intro'])}</h1><p class="lead">{e(w['story'])}</p>
<a href="{e(site.url(here,t['home']['open']['actions'][0]['href']))}" class="feature-link go">{e(w['help'])}</a></div>
<img src="{image}" width="1104" height="622" alt=""></section>"""
    extra = ""
    for items in (t["home"]["fact"], t["home"]["principle"], t["home"]["open"]["item"]):
        extra += "".join(f'<div><h3>{e(item["title"])}</h3><p>{e(item["text"])}</p></div>' for item in items)
    return intro, f'<details class="background"><summary>{e(t["home"]["principles_layer"])}</summary>{extra}</details>'


def play(scene, copy):
    """Interactive models are illustrations. The original explanations follow in HTML."""
    if scene not in ("scatole", "testo-e-simboli", "nesting", "assistente"):
        return ""
    if scene == "scatole":
        choices = options(copy["models"], copy["label"])
        body = ""
        for kind, title, labels, value in [("box", "box", "assembly", 45), ("carton", "carton", "fold", 65)]:
            low, high = map(e, copy[labels])
            body += f"""<div class="model" data-model="{kind}">
<p>{e(copy[title])}</p>
<svg viewBox="0 0 400 216" role="img" aria-label="{e(copy[title])}"></svg>
<label for="move-{kind}"><span>{low}</span><span>{high}</span></label>
<input id="move-{kind}" type="range" min="0" max="100" value="{value}"></div>"""
    elif scene == "testo-e-simboli":
        choices = ""
        body = f"""<p>{e(copy['serial'])}</p>
<svg viewBox="0 0 400 216" aria-hidden="true"></svg>
<label for="room-number">{e(copy['number'])}
<input id="room-number" type="number" min="1" max="997" value="7"></label>
<output for="room-number" aria-live="polite"></output><small>{e(copy['serial_note'])}</small>"""
    else:
        nest = scene == "nesting"
        title = e(copy["place" if nest else "prompt"])
        choices = options(copy["nest" if nest else "ai"], title)
        notes = "".join(f'<p class="response">{e(line)}</p>' for line in copy["nesting" if nest else "prompts"])
        foot = "" if nest else f'<small>{e(copy["offline"])}</small>'
        body = f"""<p>{title}</p><svg viewBox="0 0 400 232" role="img" aria-label="{title}"></svg>
<div aria-live="polite">{notes}</div>{foot}"""
    return f"""<div class="experiment" data-play="{scene}" data-word="{e(copy['word'])}" hidden>
<div class="fine">{e(copy['label'])}</div>{choices}{body}</div>"""
