#!/usr/bin/env python3
"""Build the horosa.org home pages (four languages) from one template.

    python3 _src/build.py          # writes index.html (English), zh-hans/, zh-hant/, ja/, sitemap.xml
    python3 _src/build.py --check  # exit 1 if the committed pages differ from a fresh build

Content lives in content_<lang>.py. Traditional Chinese is converted from the
Simplified content with OpenCC (s2twp, Taiwan phrasing like the app's README), then patched with HANT_FIX. Screenshot
captions come from captions.json, extracted from the app's public READMEs.
Legal pages (privacy / terms / support) are hand-written and not touched here.
"""
import copy, html, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from links import CHATGPT  # noqa: E402
SITE = "https://horosa.org"
ASSET_V = "20261219"

from content_hans import C as HANS  # noqa: E402
from content_en import C as EN  # noqa: E402
from content_ja import C as JA  # noqa: E402
import plugin_tools  # noqa: E402

CAPS = json.load(open(os.path.join(HERE, "captions.json"), encoding="utf-8"))
for _lang, _caps in CAPS.items():
    for _cap in _caps.values():
        # the navigation caption repeats its own title ("Title — text"); drop the repeat
        _c = _cap["caption"]
        for _sep in ("——", " — ", " - "):
            if _c.startswith(_cap["title"] + _sep):
                _c = _c[len(_cap["title"] + _sep):]
        if _lang == "en" and _c[:1].islower():
            _c = _c[0].upper() + _c[1:]
        _cap["caption"] = _c

# OpenCC s2t leaves a few app terms or brand forms that the Traditional UI spells differently
HANT_FIX = [("佔", "占"), ("天文臺", "天文台"), ("週日小限", "周日小限"), ("迴歸", "回歸"), ("引數", "參數"),
            ("型別", "類型"), ("擴充套件", "擴展"), ("寫明瞭", "寫明了"), ("智慧體", "智能體"), ("指令碼", "腳本"),
            ("重新整理", "更新"), ("執行時", "運行時"), ("數字文本", "數位文本"),
            ("總檯", "總台"), ("工作臺", "工作台"), ("反饋", "回饋"), ("只讀", "唯讀"), ("通過 MCP", "透過 MCP"),
            ("聯網", "連網"), ("關鍵詞", "關鍵字"), ("訪問日誌", "存取記錄"),
            ("隻影響", "只影響"), ("賬號", "帳號"), ("表示服務線上", "表示服務正常運作"), ("返回", "回傳"), ("外掛庫", "外掛目錄"),
            ("示例請求", "範例請求"), ("時間口徑", "時間計算方式"), ("MCP 地址", "MCP 端點"), ("分段文本", "分段文字"),
            ("或日誌", "或記錄檔"), ("Horosa 星闕", "Horosa 星阙")]


def to_hant(obj):
    flat = json.dumps(obj, ensure_ascii=False)
    out = subprocess.run(["opencc", "-c", "s2twp"], input=flat, capture_output=True, text=True, check=True).stdout
    for a, b in HANT_FIX:
        out = out.replace(a, b)
    return json.loads(out)


def make_hant():
    c = to_hant(copy.deepcopy(HANS))
    keep = {k: HANS[k] for k in ("path", "locale", "og_locale", "html_lang", "lang", "shots", "lang_name")}
    c.update(keep)
    c.update({"lang": "hant", "html_lang": "zh-Hant", "path": "/zh-hant/", "locale": "zh-TW", "og_locale": "zh_TW",
              "shots": "hant", "lang_name": "繁體中文"})
    c["ui"]["hint_self"] = "這個頁面有繁體中文版"
    return c


PAGES = None


def pages():
    global PAGES
    if PAGES is None:
        PAGES = [EN, HANS, make_hant(), JA]
    return PAGES


def e(s):
    return html.escape(s, quote=True)


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s)


def lang_attr(c):
    return {"hans": "zh-Hans", "hant": "zh-Hant", "en": "en", "ja": "ja"}[c["lang"]]


def head(c):
    alts = "\n".join(f'<link rel="alternate" hreflang="{lang_attr(p)}" href="{SITE}{p["path"]}">' for p in pages())
    alts += f'\n<link rel="alternate" hreflang="x-default" href="{SITE}/">'
    caps = CAPS[c["lang"]] if c["lang"] in CAPS else CAPS["en"]
    shots_dir = f'/assets/shots/{c["shots"]}'
    app = {
        "@context": "https://schema.org", "@type": "SoftwareApplication",
        "name": "Horosa", "alternateName": ["星阙", "星闕"], "url": SITE + c["path"],
        "description": c["description"], "applicationCategory": "LifestyleApplication",
        "operatingSystem": "macOS 12+, Windows 10/11, Linux",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "license": "https://www.gnu.org/licenses/agpl-3.0.html",
        "downloadUrl": "https://github.com/Horace-Maxwell/Horosa-MacOS/releases/latest",
        "screenshot": [f"{SITE}{shots_dir}/{k}-light.webp" for k in ("astrology", "bazi", "ziwei", "qimen")],
        "inLanguage": ["zh-Hans", "zh-Hant", "en"],
        "author": {"@type": "Person", "name": "Hongxu Dong"},
    }
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": lang_attr(c),
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}}
                          for q, a in c["faq"]["items"]]}
    ld = json.dumps([app, faq], ensure_ascii=False).replace("</", "<\\/")
    first = c["tour"]["order"][0]
    return f"""<!doctype html>
<html lang="{lang_attr(c)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(c["title"])}</title>
<meta name="description" content="{e(c["description"])}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#16130f">
<link rel="canonical" href="{SITE}{c["path"]}">
{alts}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Horosa">
<meta property="og:title" content="{e(c["title"])}">
<meta property="og:description" content="{e(c["description"])}">
<meta property="og:url" content="{SITE}{c["path"]}">
<meta property="og:image" content="{SITE}/assets/img/social-preview.png">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="640">
<meta property="og:locale" content="{c["og_locale"]}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<link rel="preload" as="image" href="{shots_dir}/{first}-light.webp" media="(prefers-color-scheme: light)">
<link rel="preload" as="image" href="{shots_dir}/{first}-dark.webp" media="(prefers-color-scheme: dark)">
<link rel="stylesheet" href="/assets/bar.css?v={ASSET_V}">
<link rel="stylesheet" href="/assets/site.css?v={ASSET_V}">
<script type="application/ld+json">{ld}</script>
</head>"""


def topbar(c):
    nav = "".join(f'<a href="{h}">{e(t)}</a>' for h, t in c["nav"])
    legal = "".join(f'<a href="{h}">{e(t)}</a>' for t, h in c["plugin"]["docs"][:3])
    mlegal = "".join(f'<a href="{h}">{e(t)}</a>' for t, (_, h) in zip(c["ui"]["mlegal"], c["plugin"]["docs"][:3]))
    cur = ' aria-current="page"'
    langs = "".join(
        f'<li><a href="{p["path"]}" lang="{lang_attr(p)}" hreflang="{lang_attr(p)}"{cur if p["lang"] == c["lang"] else ""}>{e(p["lang_name"])}</a></li>'
        for p in pages())
    return f"""<a class="skip" href="#content">{e(c["skip"])}</a>
<header class="bar">
<div class="wrap">
<a class="brand" href="{c["path"]}"><img src="/icon.svg" alt="" width="26" height="26">{e(c["brand"])}<span lang="en">Horosa</span></a>
<nav aria-label="{e(c["ui"]["nav"])}">{nav}<span class="legal">{legal}</span></nav>
<nav class="mnav" aria-label="{e(c["ui"]["nav"])}"><a href="#chatgpt">{e(c["nav"][0][1])}</a>{mlegal}</nav>
<details class="langs"><summary><span class="vh">{e(c["ui"]["langs"])}: </span>{e(c["lang_name"])}</summary><ul>{langs}</ul></details>
</div>
</header>
<div class="hint" id="hint" hidden><div class="wrap"><a href="/"></a><button type="button">{e(c["ui"]["close"])}</button></div></div>"""


LEGAL = ("privacy.html", "terms.html", "support.html")
BAR_START, BAR_END = "<!-- site bar: written by _src/build.py -->", "<!-- /site bar -->"


def legal_bar(page):
    """The home page's top bar, for the policy pages (in English, the site's default language)."""
    c, here = EN, "/" + page[:-5]
    cur = lambda h: ' aria-current="page"' if h == here else ""
    nav = "".join(f'<a href="/{h}">{e(t)}</a>' for h, t in c["nav"])
    legal = "".join(f'<a href="{h}"{cur(h)}>{e(t)}</a>' for t, h in c["plugin"]["docs"][:3])
    mlegal = "".join(f'<a href="{h}"{cur(h)}>{e(t)}</a>' for t, (_, h) in zip(c["ui"]["mlegal"], c["plugin"]["docs"][:3]))
    langs = "".join(f'<li><a href="{p["path"]}" lang="{lang_attr(p)}" hreflang="{lang_attr(p)}">{e(p["lang_name"])}</a></li>' for p in pages())
    return f"""{BAR_START}
<header class="bar">
<div class="wrap">
<a class="brand" href="/"><img src="/icon.svg" alt="" width="26" height="26">{e(c["brand"])}<span lang="en">Horosa</span></a>
<nav aria-label="Site" lang="en">{nav}<span class="legal">{legal}</span></nav>
<nav class="mnav" aria-label="Site" lang="en"><a href="/#chatgpt">{e(c["nav"][0][1])}</a>{mlegal}</nav>
<details class="langs"><summary><span class="vh">Choose language: </span>{e(c["lang_name"])}</summary><ul>{langs}</ul></details>
</div>
</header>
{BAR_END}"""


def hero(c):
    h = c["hero"]
    p, s = h["primary"], h["secondary"]
    return f"""<section class="hero" aria-labelledby="h1">
<div class="wrap">
<div class="mast"><h1 id="h1" lang="{"ja" if c["lang"] == "ja" else ("zh-Hant" if c["lang"] == "hant" else "zh-Hans")}">{e(h["h1"])}<span class="latin" lang="en"> Horosa</span></h1><span class="seal" aria-hidden="true">命卜</span></div>
<div class="copy">
<p class="name" lang="en">{e(h["name"])}</p>
<p class="tagline">{"".join(f'<span class="ph">{e(x)}</span>' for x in h["tagline"].split("|"))}</p>
<p class="lede">{e(h["lede"])}</p>
<div class="actions">
<a class="btn primary" id="primary-dl" href="{p[2]}"><span>{e(p[0])}</span><small>{e(p[1])}</small></a>
<a class="btn ghost" href="{s[2]}"><span>{e(s[0])}</span><small>{e(s[1])}</small></a>
</div>
<p class="actions"><a class="textlink" href="#chatgpt">{e(h["chatgpt"])}</a></p>
</div>
<figure class="dialbox">
<svg class="dial" id="dial" viewBox="0 0 600 600" role="img" aria-label="{e(c["dial"]["label"])}"></svg>
<figcaption id="dialcap"><noscript>{e(c["dial"]["label"])}</noscript></figcaption>
<p class="dialnote">{e(c["dial"]["note"])}</p>
</figure>
</div>
</section>
<section class="ledger" aria-label="{e(c["ui"]["ledger"])}"><div class="wrap"><ul>{"".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in c["ledger"])}</ul></div></section>"""


_TOOL_NAMES = {}


def tool_text(lang):
    """Tool names and place wording for one page language (Traditional is converted from Simplified)."""
    if lang not in _TOOL_NAMES:
        src = "hans" if lang == "hant" else lang
        names = {tid: n[src] for _, ts in plugin_tools.GROUPS for tid, n, _ in ts}
        place = {k: v[src] for k, v in plugin_tools.PLACE.items()}
        if lang == "hant":
            names, place = to_hant(names), to_hant(place)
        _TOOL_NAMES[lang] = (names, place)
    return _TOOL_NAMES[lang]


def has_cjk(s):
    return re.search(r"[\u3400-\u9fff]", s) is not None


def text_lang(x, c):
    """lang attribute for a quoted prompt that may be in another language than the page."""
    if "<" in x:
        return ""
    zh = "zh-Hant" if c["lang"] == "hant" else "zh-Hans"
    if has_cjk(x):
        return "" if c["lang"] in ("hans", "hant") else f' lang="{zh}"'
    return "" if c["lang"] == "en" else ' lang="en"'


def plugin(c):
    g = c["plugin"]
    names, place = tool_text(c["lang"])
    facts = "".join(f"<li>{e(x)}</li>" for x in g["facts"])
    docs = "".join(f'<li><a href="{h}">{e(t)}</a></li>' for t, h in g["docs"])
    pts = []
    for p in g["points"]:
        body = "".join(f"<p>{x}</p>" for x in p.get("p", []))
        if p.get("ul"):
            body += "<ul>" + "".join(f"<li{text_lang(x, c)}>{x}</li>" for x in p["ul"]) + "</ul>"
        pts.append(f'<div class="point"><h3>{e(p["h3"])}</h3>{body}</div>')
    rows = []
    for key, ts in plugin_tools.GROUPS:
        rows.append(f'<tr class="grp"><th colspan="3" scope="colgroup">{e(g["groups"][key])}</th></tr>')
        for tid, _, pc in ts:
            rows.append(f'<tr><td><code>{tid}</code></td><td>{e(names[tid])}</td><td>{e(place[pc])}</td></tr>')
    a, b, d = g["cols"]
    table = (f'<table><thead><tr><th scope="col">{e(a)}</th><th scope="col">{e(b)}</th><th scope="col">{e(d)}</th></tr></thead>'
             f'<tbody>{"".join(rows)}</tbody></table>')

    samples = "".join(f"<li><q{text_lang(x, c)}>{e(x)}</q><span>{e(y)}</span></li>" for x, y in g["samples"])
    return f"""<section class="sec plug" id="chatgpt" aria-labelledby="chatgpt-h">
<div class="wrap">
<div class="plug-top">
<div class="head"><h2 id="chatgpt-h">{e(g["h2"])}</h2><p>{e(g["p"])}</p>
<ul class="facts">{facts}</ul>
<p class="go"><a class="btn primary" href="{CHATGPT}"><span>{e(g["open"])}</span></a></p></div>
<aside class="docs" aria-labelledby="docs-h"><h3 id="docs-h">{e(g["docs_h"])}</h3><ul>{docs}</ul></aside>
</div>
<div class="grid3 plug-points">{"".join(pts)}</div>
<h3 class="plug-h" id="tools-h">{e(g["tools_h"])}</h3><p class="plug-p">{g["tools_p"]}</p>
<div class="tools" role="region" aria-labelledby="tools-h" tabindex="0">{table}</div>
<h3 class="plug-h">{e(g["samples_h"])}</h3><p class="plug-p">{e(g["samples_p"])}</p>
<ul class="samples">{samples}</ul>
</div>
</section>"""


def tour(c):
    t = c["tour"]
    caps = CAPS.get(c["lang"], CAPS["en"])
    shots = f'/assets/shots/{c["shots"]}'
    btns = []
    for i, k in enumerate(t["order"]):
        cap = caps[k]
        btns.append(
            f'<button type="button" role="tab" id="tab-{k}" aria-controls="shot" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}" '
            f'data-base="{shots}/{k}" data-title="{e(cap["title"])}" data-cap="{e(cap["caption"])}">{e(t["short"][k])}</button>')
    k0 = t["order"][0]
    c0 = caps[k0]
    return f"""<section class="sec" id="tour" aria-labelledby="tour-h">
<div class="wrap">
<div class="head"><h2 id="tour-h">{e(t["h2"])}</h2><p>{e(t["p"])}</p></div>
<div class="tabs" role="tablist" aria-label="{e(t["h2"])}">{"".join(btns)}</div>
<figure class="shot" id="shot" role="tabpanel" tabindex="0" aria-labelledby="tab-{k0}">
<div class="frame"><picture><source id="shot-src" media="(prefers-color-scheme: dark)" srcset="{shots}/{k0}-dark.webp"><img id="shot-img" src="{shots}/{k0}-light.webp" alt="{e(c0["title"])}" width="1440" height="900"></picture></div>
<figcaption><h3 id="shot-title">{e(c0["title"])}</h3><p id="shot-cap">{e(c0["caption"])}</p><p class="count" id="shot-n">1 / {len(t["order"])}</p></figcaption>
</figure>
</div>
</section>"""


def features(c):
    f = c["features"]
    groups = []
    for g in f["groups"]:
        mods = "".join(
            f'<details class="mod"><summary><b>{e(n)}</b><span>{e(one)}</span></summary><ul>{"".join(f"<li>{e(x)}</li>" for x in items)}</ul></details>'
            for n, one, items in g["mods"])
        groups.append(f'<div class="group"><h3><span class="glyph" aria-hidden="true">{e(g["glyph"])}</span>{e(g["title"])}</h3>{mods}</div>')
    return f"""<section class="sec alt" id="features" aria-labelledby="features-h">
<div class="wrap">
<div class="head"><h2 id="features-h">{e(f["h2"])}</h2><p>{e(f["p"])}</p></div>
<div class="groups">{"".join(groups)}</div>
<button type="button" class="expand" id="expand-all">{e(f["expand"])}</button>
</div>
</section>"""


def points(sec_id, d, cls="grid2", alt=False):
    out = []
    for p in d["points"]:
        body = "".join(f"<p>{x}</p>" for x in p["p"])
        if p.get("chips"):
            body += '<ul class="chips">' + "".join(f"<li>{e(x)}</li>" for x in p["chips"]) + "</ul>"
        if p.get("link"):
            body += f'<p><a href="{p["link"][1]}">{e(p["link"][0])}</a></p>'
        out.append(f'<div class="point"><h3>{e(p["h3"])}</h3>{body}</div>')
    lede = f'<p>{e(d["p"])}</p>' if d.get("p") else ""
    return f"""<section class="sec{" alt" if alt else ""}" id="{sec_id}" aria-labelledby="{sec_id}-h">
<div class="wrap">
<div class="head"><h2 id="{sec_id}-h">{e(d["h2"])}</h2>{lede}</div>
<div class="{cls}">{"".join(out)}</div>
</div>
</section>"""


def ai(c):
    a = c["ai"]
    def lst(items):
        return '<ul class="list">' + "".join(f"<li><b>{e(b)}</b><span>{e(s)}</span></li>" for b, s in items) + "</ul>"
    r = a["right"]
    pl = r["plugin"]
    links = " · ".join(f'<a href="{h}">{e(t)}</a>' for t, h in r["links"])
    return f"""<section class="sec dark" id="ai" aria-labelledby="ai-h">
<div class="wrap">
<div class="head"><h2 id="ai-h">{e(a["h2"])}</h2><p>{e(a["p"])}</p></div>
<div class="ai">
<div><h3>{e(a["left"]["h3"])}</h3>{lst(a["left"]["items"])}</div>
<div><h3>{e(r["h3"])}</h3>{lst(r["items"])}
<pre class="term">{r["term"]}</pre>
<p class="muted" style="margin:.8rem 0 0;font-size:.9rem">{links}</p>
<div class="plugin"><h3>{e(pl["h3"])}</h3><p>{e(pl["p"])}</p><ul>{"".join(f"<li>{e(x)}</li>" for x in pl["ul"])}</ul>
<a class="btn primary" href="{pl["btn"][1]}"><span>{e(pl["btn"][0])}</span></a></div>
</div>
</div>
</div>
</section>"""


def download(c):
    d = c["download"]
    cards = []
    for k in d["cards"]:
        tag = f'<span class="tag">{e(k["tag"])}</span>' if k.get("tag") else ""
        links = "".join(f'<a class="{"b" if pri else ""}" href="{h}">{e(t)}</a>' for t, h, pri in k["links"])
        cards.append(f'<div class="card{" main" if k.get("main") else ""}"><h3>{e(k["h3"])}{tag}</h3><p class="req">{e(k["req"])}</p><p>{e(k["p"])}</p><div class="go">{links}</div></div>')
    return f"""<section class="sec alt" id="download" aria-labelledby="download-h">
<div class="wrap">
<div class="head"><h2 id="download-h">{e(d["h2"])}</h2><p>{e(d["p"])}</p></div>
<div class="dl">{"".join(cards)}</div>
</div>
</section>"""


def faq(c):
    f = c["faq"]
    items = "".join(f"<details><summary>{e(q)}</summary><p>{a}</p></details>" for q, a in f["items"])
    cr = c["credits"]
    return f"""<section class="sec" id="faq" aria-labelledby="faq-h">
<div class="wrap grid2">
<div><div class="head"><h2 id="faq-h">{e(f["h2"])}</h2></div><div class="faq">{items}</div></div>
<div><div class="head"><h2>{e(cr["h2"])}</h2></div><div class="credits">{"".join(f"<p>{x}</p>" for x in cr["paras"])}</div></div>
</div>
</section>"""


def footer(c):
    f = c["footer"]
    def li(t, u):
        return f'<li><a href="{u}">{e(t)}</a></li>'
    cols = "".join(
        f'<div><h2>{e(h)}</h2><ul>{"".join(li(t, u) for t, u in items)}</ul></div>'
        for h, items in f["cols"])
    return f"""<footer class="foot">
<div class="wrap">
<div><p style="margin:0;color:var(--bone)">© Hongxu Dong · AGPL-3.0-only</p><p class="fine">{e(f["about"])}</p><p class="fine">{f["fine"]}</p></div>
{cols}
</div>
</footer>"""


def i18n_json(c):
    d = c["dial"]
    hints = {}
    for p in pages():
        hints[p["lang"]] = {"href": p["path"], "text": p["ui"]["hint_self"], "lang": lang_attr(p)}
    data = {
        "lang": c["lang"], "locale": c["locale"],
        "terms": d["terms"], "termNames": d.get("termNames", d["terms"]), "gua": d["gua"], "core": d["core"],
        "phases": d["phases"], "caption": d["caption"], "peek": d["peek"], "when": d["when"], "tz": d.get("tz"),
        "expandAll": c["ui"]["expandAll"], "collapseAll": c["ui"]["collapseAll"],
        "dl": c["ui"]["dl"], "mobile": c["ui"]["mobile"], "hints": hints,
    }
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def render(c):
    return "\n".join([
        head(c), "<body>", topbar(c), '<main id="content">', hero(c), plugin(c), tour(c), features(c),
        points("depth", c["depth"]), points("study", c["study"], "grid3", alt=True), ai(c),
        points("trust", c["trust"], "grid3"), download(c), faq(c), "</main>", footer(c),
        f'<script type="application/json" id="i18n">{i18n_json(c)}</script>',
        f'<script src="/assets/site.js?v={ASSET_V}" defer></script>',
        "</body>", "</html>", ""])


def outputs():
    files = {}
    for c in pages():
        rel = c["path"].strip("/")
        files[os.path.join(rel, "index.html") if rel else "index.html"] = render(c)
    urls = [p["path"] for p in pages()] + ["/privacy", "/terms", "/support"]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for u in urls:
        sm.append(f"<url><loc>{SITE}{u}</loc>")
        if u.endswith("/"):
            for p in pages():
                sm.append(f'<xhtml:link rel="alternate" hreflang="{lang_attr(p)}" href="{SITE}{p["path"]}"/>')
            sm.append(f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}/"/>')
        sm.append("</url>")
    sm.append("</urlset>\n")
    files["sitemap.xml"] = "\n".join(sm)
    for page in LEGAL:
        text = open(os.path.join(ROOT, page), encoding="utf-8").read()
        a, b = text.index(BAR_START), text.index(BAR_END) + len(BAR_END)
        files[page] = text[:a] + legal_bar(page) + text[b:]
    return files


def main():
    check = "--check" in sys.argv
    bad = []
    for rel, text in outputs().items():
        path = os.path.join(ROOT, rel)
        if check:
            cur = open(path, encoding="utf-8").read() if os.path.exists(path) else None
            if cur != text:
                bad.append(rel)
            continue
        os.makedirs(os.path.dirname(path) or ROOT, exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        print("wrote", rel)
    if check and bad:
        print("out of date:", ", ".join(bad))
        sys.exit(1)


if __name__ == "__main__":
    main()
