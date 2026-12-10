# Deploying

The site is the Vercel project **orbio** in team **Hantsi**. Domains `spaceorbio.com`
and `www.spaceorbio.com` (308 redirect to the apex) are attached to it.

Vercel runs `python3 build.py` in `site/` and serves `site/out/` (see `site/vercel.json`).

## Option A: connect this repo to Vercel (recommended)

1. Push this repo to GitHub.
2. In Vercel: project **orbio** → Settings → Git → connect the repository.
3. Set **Root Directory** to `site`.
4. Every push to `main` then deploys to spaceorbio.com; other branches get preview URLs.

## Option B: Vercel CLI

```bash
cd site
npx vercel            # preview
npx vercel --prod     # production (spaceorbio.com)
```

## GitHub Pages mirror

`.github/workflows/pages.yml` builds the site with `BASE_PATH=/orbio_web` on every push to
`main` and publishes it to <https://swiss-hackathon.github.io/orbio_web/>. Canonical links
still point to spaceorbio.com. In the repo settings, Pages → Source must be
**GitHub Actions**. Delete the workflow if you don't want the mirror.

## DNS

The domain uses Vercel nameservers. Keep the Google Workspace records (MX
`smtp.google.com`, SPF TXT, `google._domainkey` DKIM, `google-site-verification`) when
changing DNS.

## Email addresses the site links to

`contact@`, `investors@`, `press@`, `careers@spaceorbio.com`: each must exist in Google
Workspace (aliases of one mailbox are fine).
