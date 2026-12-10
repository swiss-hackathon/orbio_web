#!/usr/bin/env python3
"""Builds the ORBIO multi-page static site into ./out"""
import os, re, shutil, pathlib, functools
ROOT = pathlib.Path(__file__).parent
OUT = pathlib.Path(os.environ.get("OUT_DIR") or ROOT / "out")  # OUT_DIR lets tests build elsewhere
# Set BASE_PATH=/orbio_web when the site is served from a sub-folder (GitHub Pages project site).
BASE = os.environ.get("BASE_PATH", "").rstrip("/")

@functools.lru_cache(maxsize=None)
def image_size(name):
    """Pixel size of an AVIF in images/, read from its 'ispe' box; None if unknown."""
    data = (ROOT / "images" / name).read_bytes() if (ROOT / "images" / name).is_file() else b""
    i = data.find(b"ispe")
    return (int.from_bytes(data[i + 8:i + 12], "big"), int.from_bytes(data[i + 12:i + 16], "big")) if i > 0 else None

def add_image_sizes(html):
    """Writes width/height onto every local <img> so the layout does not jump while images load."""
    def sized(m):
        size = image_size(m[2])
        return f'<img width="{size[0]}" height="{size[1]}" {m[1]}' if size else m[0]
    return re.sub(r'<img (?![^>]*\bwidth=)([^>]*?src="/images/([\w-]+\.avif)")', sized, html)

NAV = [("/platform", "Platform"), ("/science", "Science"), ("/solutions", "Solutions"),
       ("/investors", "Investors"), ("/about", "About"), ("/news", "News")]

LOGO = '''<svg viewBox="0 0 200 200" width="38" height="38" aria-hidden="true"><g transform="rotate(-22 100 100)"><path d="M8 100 A92 30 0 0 1 192 100" fill="none" stroke="#FF6B3D" stroke-width="5" opacity="0.45"/></g><circle cx="100" cy="100" r="50" fill="#05070D" stroke="#E9EDF5" stroke-width="5"/><g fill="none" stroke="#E9EDF5" stroke-width="3.5"><circle cx="134" cy="100" r="9"/><circle cx="110.5" cy="132.3" r="9"/><circle cx="72.5" cy="120" r="9"/><circle cx="72.5" cy="80" r="9"/><circle cx="110.5" cy="67.7" r="9"/></g><circle cx="100" cy="100" r="15" fill="#4A74FF"/><g transform="rotate(-22 100 100)"><path d="M192 100 A92 30 0 0 1 8 100" fill="none" stroke="#FF6B3D" stroke-width="5"/><circle cx="192" cy="100" r="10" fill="#FF6B3D"/></g></svg>'''

def ph(t):  # visible placeholder the founder must replace
    return f'<span class="ph">[{t}]</span>'

def header(cur):
    links = "".join(f'<a href="{h}"{" aria-current=page" if h==cur else ""}>{t}</a>' for h, t in NAV)
    mlinks = "".join(f'<a href="{h}">{t}</a>' for h, t in NAV + [("/careers","Careers"),("/contact","Contact")])
    cta_cur = ' aria-current=page' if cur == "/contact" else ""
    return f'''<header class="hdr"><div class="wrap">
<a class="brand" href="/" aria-label="ORBIO home">{LOGO}<span translate="no">ORBIO</span></a>
<nav class="nav" aria-label="Main">{links}<a class="cta" href="/contact"{cta_cur}>Contact</a></nav>
<details class="menu"><summary>MENU</summary><div class="drop">{mlinks}</div></details>
</div></header>'''

FOOTER = f'''<footer class="ftr"><div class="wrap cols">
<div class="stack-s"><a class="brand" href="/">{LOGO}<span translate="no">ORBIO</span></a><p class="muted" style="font-size:14px;max-width:260px">Organoid Response Benchmark Intelligence for Orbit. Zurich, Switzerland.</p></div>
<div><h4>PRODUCT</h4><ul><li><a href="/platform">Platform</a></li><li><a href="/solutions">Solutions</a></li><li><a href="/science">Science</a></li></ul></div>
<div><h4>COMPANY</h4><ul><li><a href="/about">About &amp; team</a></li><li><a href="/careers">Careers</a></li><li><a href="/news">News &amp; press</a></li></ul></div>
<div><h4>INVESTORS</h4><ul><li><a href="/investors">Investor overview</a></li><li><a href="mailto:investors@spaceorbio.com">investors@spaceorbio.com</a></li></ul></div>
<div><h4>CONTACT</h4><ul><li><a href="/contact">Contact us</a></li><li><a href="mailto:contact@spaceorbio.com">contact@spaceorbio.com</a></li></ul></div>
</div><div class="wrap base"><span>© 2026 ORBIO · Company in formation</span><span class="mono">IMAGES ARE ILLUSTRATIONS, NOT MICROSCOPY DATA</span><span><a href="/privacy">Privacy</a> · <a href="/legal">Legal notice</a></span></div></footer>'''

def page(slug, title, desc, body, cur=None):
    full = f"{title} · ORBIO" if slug != "index" else "ORBIO — Organoid Response Benchmark Intelligence for Orbit"
    url = "https://spaceorbio.com" + ("" if slug == "index" else "/" + slug)
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="dark">
<title>{full}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{full}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#05070D">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://cdnjs.cloudflare.com" crossorigin>
<link rel="preconnect" href="https://unpkg.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Michroma&amp;family=Space+Grotesk:wght@400;500;600&amp;family=JetBrains+Mono:wght@400;500&amp;display=swap">
<link rel="stylesheet" href="/assets/site.css">
<script>try{{if(sessionStorage.getItem('orbio-t'))document.documentElement.classList.add('is-entering')}}catch(e){{}}setTimeout(function(){{document.documentElement.classList.remove('is-entering')}},2600)</script>
</head>
<body class="{'home' if slug == 'index' else 'sub'}">
<a class="skip" href="#main">Skip to content</a>
<div class="progress" aria-hidden="true"></div>
{header(cur)}
<main id="main" tabindex="-1">
{body}
</main>
{FOOTER}
<div class="gblur" aria-hidden="true"></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js"></script>
<script src="https://unpkg.com/lenis@1.1.13/dist/lenis.min.js"></script>
<script src="/assets/motion.js"></script>
</body>
</html>
'''
    html = add_image_sizes(html)
    if BASE:
        html = html.replace('href="/', f'href="{BASE}/').replace('src="/', f'src="{BASE}/')
    (OUT / f"{slug}.html").write_text(html, encoding="utf-8")

def phero(eyebrow, h1, lead, img=None, btns=""):
    bg = f'<img class="bg" src="/images/{img}" alt="" fetchpriority="high">' if img else ""
    return f'''<section class="phero">{bg}<div class="wrap stack"><span class="eyebrow">{eyebrow}</span><h1>{h1}</h1><p class="lead">{lead}</p>{btns}</div></section>'''

def cta(h, p, label="Contact us", href="/contact"):
    return f'''<section style="border-top:1px solid var(--line);position:relative"><img src="/images/orbio-07.avif" alt="" loading="lazy" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"><div style="position:absolute;inset:0;background:rgba(5,7,13,.8)"></div>
<div class="wrap sec stack" style="position:relative;align-items:center;text-align:center"><h2 style="max-width:820px">{h}</h2><p class="lead">{p}</p><a class="btn coral" href="{href}">{label}</a></div></section>'''

REFS = [
 ("lancaster", "Lancaster MA, Knoblich JA. Organogenesis in a dish: modeling development and disease using organoid technologies. <i>Science</i> 345, 1247125 (2014).", "10.1126/science.1247125"),
 ("prasad", "Prasad B, Grimm D, Strauch SM, et al. Influence of microgravity on apoptosis in cells, tissues, and other systems in vivo and in vitro. <i>Int J Mol Sci</i> 21(24), 9373 (2020).", "10.3390/ijms21249373"),
 ("marotta", "Marotta D, Ijaz L, Barbar L, … Fossati V. Effects of microgravity on human iPSC-derived neural organoids on the International Space Station. <i>Stem Cells Transl Med</i> 13(12), 1186–1197 (2024).", "10.1093/stcltm/szae070"),
 ("twins", "Garrett-Bakelman FE, Darshi M, Green SJ, et al. The NASA Twins Study: a multidimensional analysis of a year-long human spaceflight. <i>Science</i> 364, eaau8650 (2019).", "10.1126/science.aau8650"),
 ("soma", "Overbey EG, Kim J, Tierney BT, et al. The Space Omics and Medical Atlas (SOMA) and international astronaut biobank. <i>Nature</i> 632, 1145–1154 (2024).", "10.1038/s41586-024-07639-y"),
 ("osdr", "Gebre SG, … Costes SV. NASA Open Science Data Repository: open science for life in space. <i>Nucleic Acids Res</i> 53(D1), D1697–D1710 (2025).", "10.1093/nar/gkae1116"),
]
REFN = {k: i + 1 for i, (k, _, _) in enumerate(REFS)}
def cite(*keys):
    return "".join(f'<sup><a href="/science#ref-{k}">[{REFN[k]}]</a></sup>' for k in keys)

def build():
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    shutil.copytree(ROOT / "images", OUT / "images")
    shutil.copy(ROOT / "favicon.svg", OUT / "favicon.svg")
    (OUT / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://spaceorbio.com/sitemap.xml\n")
    slugs = ["", "platform", "science", "solutions", "investors", "about", "careers", "news", "contact", "privacy", "legal"]
    sm = "".join(f"<url><loc>https://spaceorbio.com/{s}</loc></url>" for s in slugs)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')

    JOURNEY = [
        ("01", "Human cells", "orbio-07.avif", "Start from human biology", "Patient-derived and stem-cell lines are the starting material.", "CELL", "1 g", "GROUND LAB", "—"),
        ("02", "Organoids", "orbio-06.avif", "Grow tissue in 3D", f"Organoids keep tissue architecture that flat cultures lose{cite('lancaster')}.", "TISSUE", "1 g", "GROUND LAB", "—"),
        ("03", "Orbit", "orbio-05.avif", "Send it to orbit", f"Microgravity has been reported to change cell death in many systems{cite('prasad')}.", "ORBIT", "µg", "SPACEFLIGHT", "—"),
        ("04", "Bulk RNA-seq", "orbio-01.avif", "Read the transcriptome", f"Bulk RNA-seq is the data spaceflight studies already return{cite('osdr')}.", "GENOME", "µg", "RETURNED", "TRANSCRIPTOME"),
        ("05", "Prediction", "orbio-03.avif", "Benchmark the response", "ORBIO scores each tissue’s cell-death response, before the next sample flies.", "CREW", "µg → 1 g", "IN SILICO", "CELL-DEATH SCORE"),
    ]
    j_imgs = "".join(f'<img class="j-img" src="/images/{im}" alt="" loading="lazy">' for _, _, im, *_ in JOURNEY)
    j_idx = "".join(f'<li>{n} · {lab}</li>' for n, lab, *_ in JOURNEY)
    j_steps = "".join(f'<div class="j-step" data-scale="{sc}" data-g="{g}" data-env="{env}" data-data="{dat}"><span class="num">{n} / 05</span><h3>{h}</h3><p>{p}</p></div>' for n, lab, im, h, p, sc, g, env, dat in JOURNEY)
    j_list = "".join(f'<article><span class="num">{n} · {lab.upper()}</span><img src="/images/{im}" alt="" loading="lazy"><h3>{h}</h3><p class="muted">{p}</p></article>' for n, lab, im, h, p, *_ in JOURNEY)
    reel_main = "".join(f'<img src="/images/{f}" alt=""{" fetchpriority=high" if i == 0 else " loading=lazy"}>' for i, f in enumerate(["orbio-05.avif", "orbio-06.avif", "orbio-01.avif", "orbio-03.avif", "orbio-07.avif", "orbio-02.avif"]))
    reel_thumb = "".join(f'<img src="/images/{f}" alt="" loading="lazy">' for f in ["orbio-06.avif", "orbio-01.avif", "orbio-04.avif"])
    STEPS = [
        ("01", "Ingest", "Bulk RNA-seq in", "Counts or FASTQ from flight, ground-control or simulated-microgravity samples. No spatial assay needed.", "orbio-07.avif", "left"),
        ("02", "Harmonise", "Align to reference data", f"QC, normalisation and batch handling against public spaceflight data such as NASA OSDR{cite('osdr')}.", "orbio-02.avif", "right"),
        ("03", "Model", "Run the virtual organoid", "The twin estimates how the tissue’s cell-death programmes shift under each condition.", "orbio-06.avif", "left"),
        ("04", "Benchmark", "Get one comparable score", "A cell-death score with confidence and the pathways behind it, comparable across missions.", "orbio-03.avif", "right"),
    ]
    tl_steps = "".join(f'<div class="tl-step"><div class="media-w" data-dir="{"right" if d == "left" else "left"}"><img src="/images/{im}" alt="" loading="lazy"></div><div class="tx" data-dir="{d}"><span class="num">{n} · {k.upper()}</span><h3>{h}</h3><p>{p}</p></div></div>' for n, k, h, p, im, d in STEPS)
    WHO = [
        ("Payload developers", "Qualify an organoid assay before it is integrated into flight hardware.", "orbio-05.avif"),
        ("Space agencies", "Put cell-death responses from different missions, durations and tissues on one scale.", "orbio-04.avif"),
        ("Biopharma", "Use spaceflight stress as a model of tissue vulnerability, and choose which experiments to fly.", "orbio-01.avif"),
        ("Academic labs", "Re-analyse your own or public bulk RNA-seq with a consistent cell-death read-out.", "orbio-03.avif"),
    ]
    sl_imgs = "".join(f'<img src="/images/{im}" alt="" loading="lazy">' for _, _, im in WHO)
    sl_items = "".join(f'<div class="sl-item"><span class="n">0{i+1}</span><div><h3>{h}</h3><p>{p}</p></div></div>' for i, (h, p, _) in enumerate(WHO))
    home = f'''
<section class="hx">
<div class="hx-card">
<div class="reel" data-reel="5">{reel_main}</div>
<button class="reel-toggle" type="button" aria-pressed="false" aria-label="Pause background slideshow" hidden><span class="i-pause" aria-hidden="true">❚❚</span><span class="i-play" aria-hidden="true">▶</span></button>
<h1 class="hx-title" aria-label="ORBIO" translate="no">ORBIO</h1>
<ul class="hx-feats"><li>Bulk RNA-seq native</li><li>Virtual organoid twin</li><li>Cell-death benchmark</li><li>Pre-flight scenarios</li><li>Built in Zurich</li></ul>
<div class="hx-copy">
<p>Know how human tissue responds to spaceflight, <span>before it leaves the ground. A virtual organoid that predicts cell death from bulk RNA-seq.</span></p>
<div class="btns"><a class="btn coral" href="/contact">Request early access</a><a class="btn ghost" href="/platform">See the platform</a></div>
<span class="mono muted">© 2026 ORBIO · ZURICH</span>
</div>
<div class="hx-thumb"><div class="reel" data-reel="3.5">{reel_thumb}</div><span class="lab">ORB/TWIN-01</span></div>
</div>
</section>

<section class="fill-sec" aria-label="Designed on Earth, benchmarked for orbit"><div class="fill-sticky"><p class="fill-text">Designed on Earth. Benchmarked for orbit.</p></div></section>

<section class="wrap sec stack" style="gap:48px">
<div class="stack center"><span class="eyebrow">The problem</span><h2 style="max-width:900px">Biology in orbit is <em>rare, expensive</em> and hard to repeat.</h2></div>
<div class="grid">
<div class="card"><span class="num">_01</span><h3>Few flight slots</h3><p>Each experiment competes for limited crew time, upmass and on-orbit hardware. A failed assay can mean waiting for the next mission.</p></div>
<div class="card"><span class="num">_02</span><h3>Tissue responds</h3><p>Microgravity has been reported to change apoptosis across many cell and tissue types{cite("prasad")}, and organoids flown on the ISS behave differently from ground controls{cite("marotta")}.</p></div>
<div class="card"><span class="num">_03</span><h3>Data is underused</h3><p>Public spaceflight omics now exist at scale{cite("osdr","soma")}, but turning them into a go/no-go decision for a payload is still manual.</p></div>
</div></section>

<section class="journey" aria-label="From cell to orbit">
<div class="j-stage" aria-hidden="true">{j_imgs}<div class="j-dim"></div>
<div class="j-ui">
<div class="j-idx-w"><span class="j-fill"></span><ol class="j-idx">{j_idx}</ol></div>
<div class="j-copy">{j_steps}</div>
<div class="j-hud"><div><b>PROGRESS</b><span class="j-pct">000</span></div><div><b>SCALE</b><span data-hud="scale">CELL</span></div><div><b>GRAVITY</b><span data-hud="g">1 g</span></div><div><b>ENVIRONMENT</b><span data-hud="env">GROUND LAB</span></div><div><b>DATA</b><span data-hud="data">—</span></div></div>
</div></div>
<div class="j-list"><div class="wrap" style="padding-top:56px"><span class="kicker">From cell to orbit</span></div>{j_list}</div>
</section>

<section class="wrap sec stack" style="gap:64px">
<div class="stack center"><span class="kicker">How it works</span><h2>From returned data to a <em class="b">flight decision</em>.</h2><p class="lead">Four steps turn a bulk RNA-seq dataset into a benchmark a mission team can act on.</p></div>
<div class="tl"><span class="tl-line"></span><span class="tl-fill"></span><span class="tl-dot"></span>{tl_steps}</div>
<div class="center stack"><a class="btn ghost" href="/platform">Explore the platform</a></div>
</section>

<section class="band"><div class="wrap sec stack" style="gap:24px">
<div class="stack-s"><span class="eyebrow">Who it’s for</span><h2>Built for the teams who <em>fly biology</em>.</h2></div>
<div class="sl"><div class="sl-media">{sl_imgs}</div><div class="sl-list">{sl_items}</div></div>
</div></section>

<section class="wrap sec">
<div class="aud">
<a class="gcard" href="/solutions"><img src="/images/orbio-06.avif" alt="" loading="lazy"><span class="kicker">For clients</span><h3>Start a pilot benchmark</h3><p>One dataset, one report, a review call with our team.</p><span class="mono">SOLUTIONS →</span></a>
<a class="gcard coral" href="/investors"><img src="/images/orbio-04.avif" alt="" loading="lazy"><span class="eyebrow">For investors</span><h3>Back the space-biology data layer</h3><p>Our thesis, company snapshot and milestones.</p><span class="mono">INVESTORS →</span></a>
</div></section>

<section class="wrap sec-tight stack" style="gap:28px">
<span class="kicker">Where we are</span>
<div class="grid-tight">
<div class="stat"><span class="mono" style="font-size:26px">{ph("N")}</span><span class="muted">Tissue types modelled</span></div>
<div class="stat"><span class="mono" style="font-size:26px">{ph("N")}</span><span class="muted">Spaceflight datasets analysed</span></div>
<div class="stat"><span class="mono" style="font-size:26px" data-count="5">5</span><span class="muted">Team members</span></div>
<div class="stat"><span class="mono" style="font-size:26px;color:var(--coral)">Pre-seed</span><span class="muted">Company in formation, Zurich</span></div>
</div></section>
{cta("Flying organoids? <em>Benchmark them first.</em>", "We’re talking with early partners across space agencies, payload developers and biopharma. Tell us about your mission.", "Talk to us")}
'''
    page("index", "Home", "ORBIO is a virtual organoid model that predicts cell-death response from bulk RNA-seq, so mission teams can benchmark biology before a sample flies.", home, "/")

    plat = phero("Platform", "From returned transcriptomes to a flight decision.",
        "ORBIO turns bulk RNA-seq from organoids and tissues into a benchmarked prediction of regulated cell death, for each tissue and each spaceflight condition.", "orbio-06.avif",
        '<div class="btns"><a class="btn" href="/contact">Book a demo</a><a class="btn ghost" href="/solutions">Use cases</a></div>')
    plat += f'''
<section class="wrap sec stack" style="gap:40px">
<div class="stack-s"><span class="kicker">How it works</span><h2>Four steps, one score.</h2></div>
<div class="grid-tight">
<div class="stack-s"><span class="num">01 · INGEST</span><h3>Bulk RNA-seq in</h3><p class="muted">Counts or FASTQ from your flight, ground-control or simulated-microgravity samples. No spatial assay needed.</p></div>
<div class="stack-s"><span class="num">02 · ALIGN</span><h3>Harmonise</h3><p class="muted">QC, normalisation and batch handling against reference spaceflight data such as NASA OSDR{cite("osdr")}.</p></div>
<div class="stack-s"><span class="num">03 · MODEL</span><h3>Virtual organoid</h3><p class="muted">The twin estimates how the tissue’s cell-death programmes shift under the condition. {ph("Model details — e.g. architecture, training data")}</p></div>
<div class="stack-s"><span class="num">04 · REPORT</span><h3>Benchmark</h3><p class="muted">A comparable cell-death score with confidence, the pathways that drive it, and how it compares to reference missions.</p></div>
</div></section>

<section class="band"><div class="wrap sec row">
<div><img class="cover" loading="lazy" src="/images/orbio-01.avif" alt="Illustration: a glowing organoid encircled by coral and cobalt nucleic-acid helices"></div>
<div class="stack"><span class="kicker">Multiomics roadmap</span><h2>The transcriptome first. Every layer next.</h2><p class="lead">We start where spaceflight data already is: bulk RNA-seq. Other omics layers follow as partners and public atlases make them available{cite("soma")}.</p>
<div class="chips"><span class="chip on">TRANSCRIPTOME · LIVE</span><span class="chip">PROTEOME · {ph("ROADMAP")}</span><span class="chip">METABOLOME · {ph("ROADMAP")}</span><span class="chip">EPIGENOME · {ph("ROADMAP")}</span></div></div>
</div></section>

<section class="wrap sec stack" style="gap:32px">
<div class="stack-s"><span class="kicker">What you get</span><h2>Built to be used by mission teams.</h2></div>
<div class="grid">
<div class="card"><span class="tag">Output</span><h3>Cell-death benchmark</h3><p>One score per tissue × condition, with uncertainty, so experiments can be compared across missions and ground controls.</p></div>
<div class="card"><span class="tag">Output</span><h3>Driver pathways</h3><p>The gene programmes behind each prediction, so biologists can check the biology, not only the number.</p></div>
<div class="card"><span class="tag">Output</span><h3>Pre-flight scenarios</h3><p>Compare candidate tissues, durations and conditions before committing flight hardware.</p></div>
<div class="card"><span class="tag c">Trust</span><h3>Your data stays yours</h3><p>Partner data is processed for your project only and never used to train shared models without written consent. {ph("Hosting region / security details")}</p></div>
</div></section>

<section class="band"><div class="wrap sec-tight stack">
<span class="kicker">Validation</span>
<p class="lead">We report how well ORBIO’s predictions agree with measured cell-death readouts on held-out data. {ph("Benchmark result, e.g. AUROC / correlation on N datasets")}</p>
<p class="note">Until these numbers are published, any performance figure on this site is a target, not a result.</p>
</div></section>
{cta("See ORBIO on your own data.", "Send us a bulk RNA-seq dataset (public or private) and we’ll walk you through a benchmark.", "Book a demo")}
'''
    page("platform", "Platform", "How ORBIO turns bulk RNA-seq into a benchmarked cell-death prediction for organoids and tissues in spaceflight.", plat, "/platform")

    refs_html = "".join(f'<li id="ref-{k}">{t} <a href="https://doi.org/{d}">doi:{d}</a></li>' for k, t, d in REFS)
    sci = phero("Science", "Built for the crew, measured in tissue.",
        "Every astronaut carries the same human biology we can model on the ground. ORBIO reads organoid transcriptomes under spaceflight conditions and benchmarks how close each tissue comes to regulated cell death.", "orbio-03.avif")
    sci += f'''
<section class="wrap sec stack" style="gap:40px">
<div class="stack-s"><span class="kicker">Scientific rationale</span><h2>Why organoids, why cell death, why now.</h2></div>
<div class="grid">
<div class="card"><span class="tag">Organoids</span><h3>Tissue in three dimensions</h3><p>Organoids are stem-cell-derived 3D cultures that reproduce key features of organ architecture and cell composition that flat cultures lose{cite("lancaster")}.</p></div>
<div class="card"><span class="tag c">Cell death</span><h3>A readout that matters</h3><p>Real and simulated microgravity have been reported to alter apoptosis in many in-vitro and in-vivo systems, with direction and size depending on cell type{cite("prasad")}.</p></div>
<div class="card"><span class="tag">Organoids in orbit</span><h3>Flown and measured</h3><p>Human iPSC-derived neural organoids grown on the ISS showed lower proliferation and higher maturation-associated gene expression than ground controls{cite("marotta")}.</p></div>
<div class="card"><span class="tag">Human data</span><h3>Multi-omic spaceflight data exists</h3><p>The NASA Twins Study{cite("twins")} and the SOMA atlas{cite("soma")} profiled astronauts across omics layers, and NASA OSDR makes spaceflight datasets openly available{cite("osdr")}.</p></div>
</div>
<p class="note">ORBIO’s own claim, not yet published: bulk RNA-seq alone carries enough signal to predict a tissue’s cell-death response to spaceflight conditions. Our validation work is designed to test this.</p>
</section>

<section class="band"><div class="wrap sec stack" style="gap:28px">
<span class="kicker">Our research</span><h2>Publications &amp; preprints</h2>
<ul class="list">
<li><span>{ph("Title of first preprint / poster")}</span><span class="mono muted">{ph("VENUE · YEAR")}</span></li>
<li><span>{ph("Conference talk or hackathon entry")}</span><span class="mono muted">{ph("VENUE · YEAR")}</span></li>
</ul>
<p class="muted" style="font-size:15px">Open data and code will be listed here as they are released.</p>
</div></section>

<section class="wrap sec stack" style="gap:24px">
<span class="kicker">References</span>
<ol class="refs">{refs_html}</ol>
<p class="muted" style="font-size:14px">All imagery on this site is illustration, not microscopy data.</p>
</section>
'''
    page("science", "Science", "The scientific basis of ORBIO: organoids, regulated cell death and spaceflight omics, with references.", sci, "/science")

    sol = phero("Solutions", "De-risk every biological payload before it flies.",
        "ORBIO works with the teams who design, fly and interpret biology in space, and with those who use microgravity to learn about disease on Earth.", "orbio-05.avif",
        '<div class="btns"><a class="btn" href="/contact">Start a pilot</a></div>')
    sol += f'''
<section class="wrap sec stack" style="gap:40px">
<div class="stack-s"><span class="kicker">Use cases</span><h2>Who we work with.</h2></div>
<div class="grid">
<div class="card"><span class="tag">Payload developers</span><h3>Qualify the assay</h3><p>Check that your organoid model will produce a measurable, interpretable response before you integrate hardware.</p></div>
<div class="card"><span class="tag">Space agencies</span><h3>Compare missions</h3><p>Put cell-death responses from different flights, durations and tissues on one benchmark scale.</p></div>
<div class="card"><span class="tag">Biopharma</span><h3>Microgravity as a model</h3><p>Use spaceflight-induced stress to study tissue vulnerability and drug response, and pick the right experiments to fly.</p></div>
<div class="card"><span class="tag">Academic labs</span><h3>Get more from returned data</h3><p>Re-analyse your own or public bulk RNA-seq with a consistent cell-death read-out.</p></div>
</div></section>

<section class="band"><div class="wrap sec stack" style="gap:32px">
<div class="stack-s"><span class="kicker">Ways to engage</span><h2>Start small, scale with your mission.</h2></div>
<div class="grid">
<div class="card"><span class="tag c">Pilot</span><h3>Benchmark study</h3><p>One dataset, one report, a review call with our team. A fixed-scope way to test ORBIO. {ph("Price / duration")}</p></div>
<div class="card"><span class="tag c">Mission</span><h3>Pre- &amp; post-flight</h3><p>Scenario modelling before launch, analysis of returned samples after. {ph("Pricing model")}</p></div>
<div class="card"><span class="tag c">Platform</span><h3>Access licence</h3><p>Ongoing access for teams running several experiments a year. {ph("Planned availability")}</p></div>
</div></div></section>

<section class="wrap sec stack" style="gap:8px;max-width:900px">
<span class="kicker" style="margin-bottom:12px">FAQ</span>
<details class="faq"><summary>What data do you need?</summary><p>Bulk RNA-seq (counts or raw reads) from flight, ground-control or simulated-microgravity samples, plus basic metadata: tissue, condition, duration, replicates.</p></details>
<details class="faq"><summary>Do you need spatial or single-cell data?</summary><p>No. ORBIO is designed around bulk RNA-seq, the data most missions already return.</p></details>
<details class="faq"><summary>Which tissues are supported?</summary><p>{ph("List supported tissues / organoid types")}. Ask us about others.</p></details>
<details class="faq"><summary>Who owns the results?</summary><p>You own your data and your reports. Details are set in each project agreement.</p></details>
<details class="faq"><summary>Is ORBIO a medical device?</summary><p>No. ORBIO is a research tool and is not intended for diagnosis or treatment of individuals.</p></details>
</section>
{cta("Planning a biological payload?", "Tell us your tissue, timeline and data. We’ll suggest the smallest useful pilot.", "Start a pilot")}
'''
    page("solutions", "Solutions", "ORBIO for payload developers, space agencies, biopharma and academic labs: use cases, engagement models and FAQ.", sol, "/solutions")

    inv = phero("Investors", "The data layer for biology in space.",
        "ORBIO is building the benchmark that tells mission teams how human tissue will respond to spaceflight. We are a pre-seed company in formation in Zurich.", "orbio-04.avif",
        '<div class="btns"><a class="btn coral" href="mailto:investors@spaceorbio.com?subject=ORBIO%20investor%20deck%20request">Request the deck</a><a class="btn ghost" href="/science">Read the science</a></div>')
    inv += f'''
<section class="wrap sec stack" style="gap:40px">
<div class="stack-s"><span class="kicker">Investment thesis</span><h2>Why ORBIO, why now.</h2></div>
<div class="grid-tight">
<div class="stack-s"><span class="num">01 · DATA</span><h3>The data exists</h3><p class="muted">Open spaceflight omics repositories and astronaut atlases have grown fast{cite("osdr","soma")}. Few tools turn them into decisions.</p></div>
<div class="stack-s"><span class="num">02 · ACCESS</span><h3>Orbit is opening up</h3><p class="muted">More commercial flight opportunities mean more biological payloads, each needing pre-flight de-risking. {ph("Market source")}</p></div>
<div class="stack-s"><span class="num">03 · MODEL</span><h3>Organoids as standard</h3><p class="muted">Organoids are becoming the default human tissue model{cite("lancaster")}, and they are already being flown{cite("marotta")}.</p></div>
<div class="stack-s"><span class="num">04 · TEAM</span><h3>Built by biologists</h3><p class="muted">A five-person team combining cell biology, proteomics and computational modelling.</p></div>
</div>
<p class="note">Thesis points 02 and 04 are ORBIO’s own assessment. Add a market report before quoting market size.</p>
</section>

<section class="band"><div class="wrap sec stack" style="gap:28px">
<span class="kicker">Company snapshot</span>
<div class="tw"><table class="t">
<tr><th>STAGE</th><td>Pre-seed · company in formation</td></tr>
<tr><th>HQ</th><td>Zurich, Switzerland</td></tr>
<tr><th>TEAM</th><td>5</td></tr>
<tr><th>PRODUCT</th><td>Virtual organoid model predicting cell-death response from bulk RNA-seq</td></tr>
<tr><th>BUSINESS MODEL</th><td>Pilot studies → mission contracts → platform licences</td></tr>
<tr><th>RAISING</th><td>{ph("Amount, instrument, timing")}</td></tr>
<tr><th>USE OF FUNDS</th><td>{ph("e.g. validation datasets, hires, first pilots")}</td></tr>
<tr><th>TRACTION</th><td>{ph("Pilots, LOIs, grants, programmes")}</td></tr>
</table></div></div></section>

<section class="wrap sec stack" style="gap:28px">
<span class="kicker">Milestones</span>
<ul class="list">
<li><span>Core cell-death model on bulk RNA-seq</span><span class="mono" style="color:var(--cobalt-l)">BUILT</span></li>
<li><span>Brand, domain and public launch</span><span class="mono" style="color:var(--cobalt-l)">2026</span></li>
<li><span>Company registration</span><span class="mono muted">{ph("DATE")}</span></li>
<li><span>Validation on public spaceflight datasets</span><span class="mono muted">{ph("DATE")}</span></li>
<li><span>First paid pilot</span><span class="mono muted">{ph("DATE")}</span></li>
</ul></section>

<section class="band"><div class="wrap sec-tight row" style="gap:32px">
<div class="stack-s"><span class="kicker">Investor relations</span><h3>Data room on request</h3><p class="muted">Deck, technical overview and financial plan are shared under NDA with qualified investors.</p></div>
<div class="btns" style="justify-content:flex-end"><a class="btn coral" href="mailto:investors@spaceorbio.com">investors@spaceorbio.com</a></div>
</div></section>
<section class="wrap sec-tight"><p class="muted" style="font-size:13px">This page is for information only and is not an offer to sell or a solicitation to buy securities. Forward-looking statements reflect current plans and may change.</p></section>
'''
    page("investors", "Investors", "ORBIO investor overview: thesis, company snapshot, milestones and investor contact.", inv, "/investors")

    team = "".join(f'''<div class="card"><div style="aspect-ratio:1;background:var(--void);border:1px solid var(--line);display:flex;align-items:center;justify-content:center" class="mono muted">PHOTO</div><h3>{n}</h3><span class="tag">{r}</span><p>{b}</p></div>''' for n, r, b in [
        ("Atreya", "Founder · " + ph("Title"), "Cell biologist (ETH Zurich PhD), working in proteomics, alternative splicing and computational modelling."),
        (ph("Name"), ph("Role"), ph("One-line background")),
        (ph("Name"), ph("Role"), ph("One-line background")),
        (ph("Name"), ph("Role"), ph("One-line background")),
        (ph("Name"), ph("Role"), ph("One-line background")),
    ])
    about = phero("About", "Human biology, machine foresight.",
        "We are biologists and modellers building the tools that let mission teams know, before launch, how human tissue will respond to space.", "orbio-04.avif")
    about += f'''
<section class="wrap sec row">
<div class="stack"><span class="kicker">Mission</span><h2>Make every biological experiment in orbit count.</h2></div>
<div class="stack"><p class="lead">Flight opportunities for biology are rare. ORBIO exists so that each one is planned on evidence, and so that the data it returns becomes part of a shared, comparable benchmark.</p><p class="muted">{ph("Founding story: how and why ORBIO started")}</p></div>
</section>
<section class="band"><div class="wrap sec stack" style="gap:32px">
<div class="stack-s"><span class="kicker">Team</span><h2>Five people, one benchmark.</h2></div>
<div class="grid">{team}</div></div></section>
<section class="wrap sec stack" style="gap:32px">
<span class="kicker">What we value</span>
<div class="grid">
<div class="card"><span class="num">01</span><h3>Evidence first</h3><p>We cite what is known and label what is our own claim.</p></div>
<div class="card"><span class="num">02</span><h3>Open where possible</h3><p>Build on public data and give back benchmarks and methods.</p></div>
<div class="card"><span class="num">03</span><h3>Partners' data is theirs</h3><p>Confidential by default, used only for the agreed purpose.</p></div>
</div>
<div class="stack-s" style="margin-top:24px"><span class="kicker">Advisors &amp; supporters</span><p class="muted">{ph("Advisors, programmes, accelerators")}</p></div>
</section>
{cta("Want to build this with us?", "We’re always glad to hear from scientists, engineers and mission specialists.", "See careers", "/careers")}
'''
    page("about", "About &amp; team", "ORBIO’s mission, team and values. A Zurich space-biology startup in formation.", about, "/about")

    car = phero("Careers", "Help us model life beyond Earth.", "ORBIO is a small team in Zurich working where cell biology, machine learning and spaceflight meet.", "orbio-02.avif")
    car += f'''
<section class="wrap sec stack" style="gap:28px">
<span class="kicker">Open roles</span>
<ul class="list">
<li><span><b>{ph("Computational biologist · RNA-seq")}</b><br><span class="muted">Zurich / hybrid · {ph("Full-time")}</span></span><a class="mono" href="mailto:careers@spaceorbio.com?subject=Application">APPLY<span class="vh"> for computational biologist role</span> <span aria-hidden="true">→</span></a></li>
<li><span><b>{ph("ML engineer · biological models")}</b><br><span class="muted">Zurich / remote · {ph("Full-time")}</span></span><a class="mono" href="mailto:careers@spaceorbio.com?subject=Application">APPLY<span class="vh"> for ML engineer role</span> <span aria-hidden="true">→</span></a></li>
<li><span><b>Open application</b><br><span class="muted">Tell us what you’d build</span></span><a class="mono" href="mailto:careers@spaceorbio.com?subject=Open%20application">APPLY<span class="vh"> for open application</span> <span aria-hidden="true">→</span></a></li>
</ul></section>
<section class="band"><div class="wrap sec stack" style="gap:32px">
<span class="kicker">Working at ORBIO</span>
<div class="grid">
<div class="card"><h3>Real science</h3><p>Work on data from real missions and publish what we learn.</p></div>
<div class="card"><h3>Small team, wide scope</h3><p>Everyone shapes the product, the science and the company.</p></div>
<div class="card"><h3>Early equity</h3><p>{ph("Compensation / equity approach")}</p></div>
</div></div></section>
<section class="wrap sec-tight"><p class="muted" style="font-size:14px">Send a CV and a short note to <a href="mailto:careers@spaceorbio.com">careers@spaceorbio.com</a>. We read every application.</p></section>
'''
    page("careers", "Careers", "Open roles at ORBIO, a Zurich space-biology startup.", car, "/careers")

    news = phero("News &amp; press", "Updates from the edge of orbit.", "Company news, research milestones and resources for journalists.")
    news += f'''
<section class="wrap sec stack" style="gap:28px">
<span class="kicker">Latest</span>
<ul class="list">
<li><span><span class="mono muted">OCT 2026</span><br><b>spaceorbio.com is live</b><br><span class="muted">ORBIO launches its brand and website.</span></span></li>
<li><span><span class="mono muted">{ph("DATE")}</span><br><b>{ph("Headline")}</b><br><span class="muted">{ph("One-line summary")}</span></span></li>
</ul></section>
<section class="band"><div class="wrap sec row" style="gap:40px">
<div class="stack"><span class="kicker">Press kit</span><h2>Brand assets</h2><p class="lead">Use our logo on Void (#05070D) or Lunar (#E9EDF5). Don’t recolour, stretch or add effects.</p>
<div class="btns"><a class="btn ghost" href="/favicon.svg" download>Download logo (SVG)</a></div>
<p class="muted" style="font-size:15px">Press enquiries: <a href="mailto:press@spaceorbio.com">press@spaceorbio.com</a></p></div>
<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:12px">
<div style="background:#05070D;border:1px solid var(--line);padding:16px;aspect-ratio:1;display:flex;align-items:flex-end" class="mono">VOID<br>#05070D</div>
<div style="background:#E9EDF5;color:#05070D;padding:16px;aspect-ratio:1;display:flex;align-items:flex-end" class="mono">LUNAR<br>#E9EDF5</div>
<div style="background:#4A74FF;color:#05070D;padding:16px;aspect-ratio:1;display:flex;align-items:flex-end" class="mono">COBALT<br>#4A74FF</div>
<div style="background:#FF6B3D;color:#05070D;padding:16px;aspect-ratio:1;display:flex;align-items:flex-end" class="mono">CORAL<br>#FF6B3D</div>
</div></div></section>
<section class="wrap sec-tight"><p class="muted" style="font-size:15px">Boilerplate: <i>ORBIO (Organoid Response Benchmark Intelligence for Orbit) is a Zurich-based startup in formation building a virtual organoid model that predicts cell-death response to spaceflight from bulk RNA-seq data.</i></p></section>
'''
    page("news", "News &amp; press", "ORBIO news, press kit and brand assets.", news, "/news")

    con = phero("Contact", "Tell us about your mission.", "Pick the inbox that fits. We usually reply within two working days.")
    con += f'''
<section class="wrap sec stack" style="gap:28px">
<div class="grid">
<div class="card"><span class="tag">Partnerships &amp; pilots</span><h3>Clients</h3><p>Payload developers, agencies, pharma and labs.</p><a class="btn" href="mailto:contact@spaceorbio.com?subject=Pilot%20enquiry">contact@spaceorbio.com</a></div>
<div class="card"><span class="tag c">Investors</span><h3>Investor relations</h3><p>Deck and data room on request.</p><a class="btn coral" href="mailto:investors@spaceorbio.com">investors@spaceorbio.com</a></div>
<div class="card"><span class="tag">Press</span><h3>Media</h3><p>Interviews, images and background.</p><a class="btn ghost" href="mailto:press@spaceorbio.com">press@spaceorbio.com</a></div>
<div class="card"><span class="tag">Join us</span><h3>Careers</h3><p>Roles and open applications.</p><a class="btn ghost" href="mailto:careers@spaceorbio.com">careers@spaceorbio.com</a></div>
</div>
<div class="band" style="padding:28px;border:1px solid var(--line)"><div class="stack-s"><span class="kicker">Location</span><p>Zurich, Switzerland · {ph("Postal address once registered")}</p></div></div>
<p class="muted" style="font-size:14px">When you email us, we process your message as described in our <a href="/privacy">privacy policy</a>.</p>
</section>
'''
    page("contact", "Contact", "Contact ORBIO: partnerships, investors, press and careers.", con, "/contact")

    priv = f'''<section class="wrap sec prose">
<span class="eyebrow">Legal</span><h1 style="font-size:clamp(34px,4vw,52px);margin:14px 0 8px">Privacy policy</h1><p class="muted">Last updated: 31 October 2026</p>
<p class="note" style="margin-top:24px">Template. Review with a Swiss lawyer before relying on it, and update once the company is registered.</p>
<h2>1. Who is responsible</h2><p>ORBIO (company in formation), Zurich, Switzerland. {ph("Legal entity name and postal address")}. Contact: <a href="mailto:contact@spaceorbio.com">contact@spaceorbio.com</a>.</p>
<h2>2. What we collect</h2><ul><li><b>Server logs.</b> Our host (Vercel Inc., USA) processes technical data such as IP address, browser type and time of request to deliver and secure the site.</li><li><b>Email.</b> If you email us, we process your name, address and message to reply. Our email is provided by Google Workspace.</li><li><b>Fonts and scripts.</b> Fonts are loaded from Google Fonts and animation libraries from cdnjs and unpkg, which receive your IP address when the page loads.</li></ul><p>We do not use advertising cookies or tracking analytics. {ph("Update if you add analytics")}</p>
<h2>3. Why and on what basis</h2><p>To operate the website, answer enquiries and prepare business relationships. Where the EU GDPR applies, the bases are our legitimate interest (Art. 6(1)(f)) and steps before a contract (Art. 6(1)(b)). In Switzerland, processing follows the Federal Act on Data Protection (FADP).</p>
<h2>4. Transfers abroad</h2><p>Vercel and Google may process data in the USA and other countries. We rely on their standard contractual clauses and, where applicable, the Swiss–US and EU–US Data Privacy Frameworks.</p>
<h2>5. How long we keep data</h2><p>Server logs as set by our host; emails for as long as needed for the enquiry and any legal retention period.</p>
<h2>6. Your rights</h2><p>You can request access, correction, deletion, restriction or a copy of your data, and object to processing, by writing to the contact above. You may also complain to the Swiss Federal Data Protection and Information Commissioner (FDPIC) or your local EU authority.</p>
<h2>7. Changes</h2><p>We may update this policy. The current version is always on this page.</p>
</section>'''
    page("privacy", "Privacy policy", "How ORBIO handles personal data on spaceorbio.com.", priv)

    legal = f'''<section class="wrap sec prose">
<span class="eyebrow">Legal</span><h1 style="font-size:clamp(34px,4vw,52px);margin:14px 0 8px">Legal notice</h1>
<p class="note" style="margin-top:24px">Template. Complete once the company is registered.</p>
<h2>Operator</h2><p>ORBIO · company in formation<br>{ph("Registered name, legal form")}<br>{ph("Street, postcode")} Zurich, Switzerland<br>Email: <a href="mailto:contact@spaceorbio.com">contact@spaceorbio.com</a><br>Commercial register: {ph("CHE-xxx.xxx.xxx once registered")}<br>Represented by: {ph("Authorised person(s)")}</p>
<h2>Disclaimer</h2><p>Content on this site is provided for general information. We take care to keep it accurate but give no warranty for its completeness or timeliness. ORBIO is a research tool and does not provide medical advice.</p>
<h2>Images</h2><p>All images on this site are digital illustrations, not microscopy or flight data.</p>
<h2>Links</h2><p>We are not responsible for the content of external websites we link to.</p>
<h2>Copyright</h2><p>Text, logo and images © 2026 ORBIO unless stated otherwise. Cited publications belong to their authors and publishers.</p>
</section>'''
    page("legal", "Legal notice", "Legal notice and disclaimer for spaceorbio.com.", legal)

    nf = '''<section class="wrap sec stack" style="align-items:flex-start;min-height:50vh"><span class="eyebrow">404 · Lost in orbit</span><h1>This page drifted off course.</h1><p class="lead">The page you’re looking for doesn’t exist or has moved.</p><a class="btn" href="/">Back to home</a></section>'''
    page("404", "Page not found", "Page not found.", nf)

if __name__ == "__main__":
    build()
    print("built", sorted(p.name for p in OUT.iterdir()))
