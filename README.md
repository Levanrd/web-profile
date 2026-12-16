# Lester Ivan Dalaguit · Full-stack portfolio

The three public pages are static HTML. Vercel can serve the repository root directly with the existing redirects in `vercel.json`. Use the Other preset without a build command. No runtime package manager, CDN, API key or GPU is required.

## Preview

Run this from the project root and visit http://127.0.0.1:4367/.

```powershell
python -m http.server 4367 --bind 127.0.0.1
```

## Content and rendering

- `content/portfolio.json` contains all projects, sample sites, original image paths, descriptions, stacks and outbound links. Preserve ordering within a gallery.
- `content/resume.html` supplies the career history, skills, education, certification and contacts. The renderer applies the active portfolio domain. The original download remains in `pdf/LesterIvanDalaguit(Resume).pdf`. The public download is `pdf/Lester-Ivan-Dalaguit.pdf`.
- `scripts/catalog.py` holds URLs, metadata, grouping, thumbnails and structured data. `scripts/portfolio.py` renders the shared layout, featured work and public pages. Run `scripts/build_site.py` after changes and include the generated HTML in deployment.
- `css/portfolio.css` contains responsive layouts, light and dark palettes, view transitions and print styles. `js/portfolio.js` handles motion, project navigation, galleries and inquiries.
- `assets/badge/` contains the two WebP expressions and the GitHub profile QR code (`github.svg` for https://github.com/Levanrd). The homepage loads `css/badge.css` and `js/badge.js` for its hanging ID. GSAP 3.15.1 is served from `js/vendor/` with its upstream notice. Inter and IBM Plex Mono are self-hosted with licenses under `assets/fonts/`.
- `mockups/`, `css/site.css`, `js/site.js` and old screenshots in `output/` are historical design previews. The public build leaves them unchanged.

## Rebuild and check

Use Python 3.12 or newer. Pass `--previews` to the build when adding projects or changing their cover images. Install Playwright and Sharp in a separate tools folder to avoid shipping development dependencies.

```powershell
python -m pip install -r requirements.txt
python scripts/build_site.py
$tools = Join-Path $env:TEMP "portfolio-tools"
npm.cmd install --prefix $tools playwright@1.60.0 sharp
$env:NODE_PATH = Join-Path $tools "node_modules"
& "$tools\node_modules\.bin\playwright.cmd" install chromium
# Keep the local server running in another terminal.
node scripts/export_assets.cjs
python scripts/verify_site.py
node scripts/check_portfolio.cjs
```

The export refreshes the résumé, 1200 × 630 social images and lightweight gallery strips. The browser suite checks all 80 screenshots, inquiry drafts, navigation, filters, themes, print and download, then captures desktop, tablet and phone layouts. Set `PORTFOLIO_QA` to change the output folder and `PORTFOLIO_URL` to use a different local server, including the trailing slash.

## Publication notes

Canonical URLs, sitemap and robots use https://levanrd.vercel.app/. Recheck DNS before switching to a custom domain. If the origin changes, update `ORIGIN` in the catalog and verifier, refresh `llms.txt`, rebuild and re-export. Preserve project anchors and the redirects from `/building/` and `/templates/`. Verify the HTTP 404 status on the host.

The source repository URLs for Inventory Management System, MegaMart and Y2DN returned 404 during public checks. Recheck their availability before changing their access labels in `actions()`. The template inquiry opens a WhatsApp draft for the visitor to review and send.
