# Lester Ivan Dalaguit portfolio

Static portfolio with **Refined dark** as the default and a persistent **light/dark** switch. The selected circular L logo links to the landing page. Primary navigation contains **Projects** and **Resume** only. All nine applications and client projects plus eight website samples are showcased together in Projects.

## Preview

```powershell
python -m http.server 4173 --bind 127.0.0.1
```

Open `http://127.0.0.1:4173/` for the site or `http://127.0.0.1:4173/mockups/` for the 12 current mockups across Home, Projects, Resume, and 404. Each mockup has a responsive working page and a PNG download. `output/playwright/mockups/` contains the first-viewport images, full-page images, and four mobile images of the selected dark design. Original Building and Templates PNGs remain as historical design artifacts; their former working previews redirect to Projects.

## Edit and rebuild

Canonical content lives in `content/portfolio.json` and `content/resume.html`. Styles live in `css/site.css`; interactions live in `js/site.js`. Generated HTML remains committed and works without a build step at deployment. The rebuild scripts require Python 3.12 or newer.

```powershell
python -m pip install -r requirements.txt
python scripts/build_site.py
python scripts/verify_site.py
```

Rebuild after changing content, metadata, or page markup. Style and interaction changes are used immediately. If layouts change, refresh the PNG deliverables with `scripts/capture_mockups.cjs`. Pass an installed Playwright package directory as the first argument if it is not available in Node's module resolution. Chromium must already be installed and the local server must be running.

The existing original project screenshots and resume PDF are retained. All project gallery images remain accessible in the preview dialog, including the website samples and their customization inquiry actions. Responsive WebP previews are smaller derivatives for page loading. The standalone emblem is saved as `assets/brand/lester-emblem.png`; CSS displays it in white for dark mode and blue for light mode. The original wordmark is retained as `assets/brand/lester-logo.png`. The emblem was generated with built-in ImageGen; its prompt is saved in `assets/brand/emblem-prompt.json`. Manrope is self-hosted as WOFF2 with its SIL Open Font License at `assets/fonts/OFL.txt`; the TTF is used to build social images. Initial hero references and logo concepts remain in `output/imagegen/` and `output/logos/`. Current mockups use actual portfolio screenshots.

## SEO and deployment

The three indexable pages are `/`, `/projects/`, and `/resume/`. Each is complete static HTML with a unique title, description, canonical URL, JSON-LD, one H1, social image, and crawlable navigation. Projects' structured ItemList contains all 17 entries. The sitemap and robots file consistently reference `https://www.levanrd.com`. Incoming hash links still work, including `/#building` and `/#templates`, which now lead to Projects. Page anchors such as `/projects/#aquila` and `/projects/#jerezee-construction` remain usable.

Mockups and the 404 page use `noindex, follow`; mockups are excluded from the sitemap. Do not add a robots disallow for mockups if you want crawlers to see the noindex directive. The existing Google verification token and verification file are preserved. `llms.txt` is retained as informational content; it does not substitute for SEO.

Deploy this root directory through the existing host. `.htaccess` configures Apache 301 redirects from Building and Templates to Projects, along with the 404 handler, asset caching, and text compression when the relevant modules are available. `vercel.json` configures permanent redirects on Vercel. Static fallback pages at `/building/` and `/templates/` use canonical references, noindex, and client redirects for the local preview or hosts without redirect support; they retain incoming project fragments when JavaScript is enabled. On another host, configure HTTP permanent redirects for these old routes. Ensure unknown paths return an HTTP **404** with `404.html` as the body rather than a 200 response. The preview HTTP server displays its standard error response for unknown paths; `/404.html` previews the designed page.

No public deployment or Search Console submission is performed by this local redesign. After deployment, verify production response codes and canonical URLs, then submit `https://www.levanrd.com/sitemap.xml` in Search Console. Redirect any older domain to the canonical domain in the hosting provider’s domain settings.

Google references: [JavaScript SEO and crawlable page URLs](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics), [canonical signals](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls), and [sitemap construction](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap).
