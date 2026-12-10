# ORBIO

**Organoid Response Benchmark Intelligence for Orbit**: brand identity and website for ORBIO, a Zurich space-biology startup (company in formation).

Live site: <https://spaceorbio.com> (Vercel project `orbio`, team Hantsi)
Mirror: <https://swiss-hackathon.github.io/orbio_web/> (GitHub Pages, built by `.github/workflows/pages.yml`)

## Repository layout

```
.github/workflows/     GitHub Pages build and deploy
site/                  The website (what Vercel deploys)
  build.py             Static-site generator: every page's text lives here
  assets/site.css      Styles (brand tokens + Helix-style surfaces)
  assets/motion.js     Motion layer: GSAP + ScrollTrigger + Lenis
  images/              Web images (AVIF, 1200 px wide; hero 1376 px)
  favicon.svg          Logo mark
  vercel.json          Build settings and clean URLs
brand/
  README.md            Logo, colours, type and imagery rules
  canvas/              Brand board (logo system, palette, typography,
                       first landing page, imagery library) as .dc.html
  source-images/       Full-resolution originals of the 7 key visuals
docs/
  deploy.md            How to build, preview and publish
  content-todo.md      Every placeholder still on the site
  references.md        The papers the site cites
```

## Quick start

For editing, run the live preview. It rebuilds on every save and reloads the browser:

```bash
python3 site/dev.py           # opens http://localhost:8000
```

To build once without live reload:

```bash
cd site
python3 build.py              # writes site/out/
python3 -m http.server -d out 8000
# open http://localhost:8000  (pages are /about.html etc. locally;
# Vercel serves them at /about thanks to cleanUrls)
```

Run the tests before pushing (they also run on GitHub before every Pages deploy):

```bash
python3 -m unittest -v        # from the repo root
```

They build the site into a temporary folder and check links, citations, image
sizes, page structure, copy rules, the GitHub Pages prefix and the preview server.

No dependencies beyond Python 3.8+. GSAP, ScrollTrigger and Lenis load from CDNs
(cdnjs, unpkg); fonts from Google Fonts.

## Pages

| Page | Audience | Path |
|---|---|---|
| Home | everyone | `/` |
| Platform | clients | `/platform` |
| Solutions | clients | `/solutions` |
| Science | researchers, public | `/science` |
| Investors | investors | `/investors` |
| About & team | everyone | `/about` |
| Careers | candidates | `/careers` |
| News & press | press | `/news` |
| Contact | everyone | `/contact` |
| Privacy, Legal notice | legal | `/privacy`, `/legal` |

## Editing

All copy is in `site/build.py`. Text in orange brackets on the site comes from
`ph("...")` calls: replace each with real content (full list in
[docs/content-todo.md](docs/content-todo.md)). Scientific claims are cited with
`cite("key")`, which points to the `REFS` list and the Science page.

Images are illustrations generated for ORBIO, not microscopy or flight data;
the site footer says so.
