"""Build static public pages. The historical mockups are kept as snapshots."""
import json
import sys

from PIL import Image
from urllib.parse import unquote
from catalog import DATA, ROOT, PAGES, UPDATED, ORIGIN, slug, preview_image, url, write
from portfolio import render


def redirect_document(target):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Projects | Lester Ivan Dalaguit</title><meta name="robots" content="noindex, follow"><link rel="canonical" href="{ORIGIN}/projects/"><meta http-equiv="refresh" content="0;url={target}"><script>location.replace({json.dumps(target)} + location.hash);</script></head><body><p>This page has moved to <a href="{target}">Projects</a>.</p></body></html>'''

def assets():
    dest = ROOT / 'assets/previews'
    dest.mkdir(parents=True, exist_ok=True)
    for rec in DATA['projects'] + DATA['templates']:
        src = ROOT / unquote(preview_image(rec)['src'])
        with Image.open(src) as img:
            img = img.convert('RGB')
            img.thumbnail((1200, 1600), Image.Resampling.LANCZOS)
            img.save(dest / f'{slug(rec["name"])}.webp', 'WEBP', quality=86, method=6)
            if img.width > 600:
                img.resize((600, round(img.height * 600 / img.width)), Image.Resampling.LANCZOS).save(dest / f'{slug(rec["name"])}-600.webp', 'WEBP', quality=84, method=6)

def build():
    if '--previews' in sys.argv:
        assets()
    for page in PAGES:
        path = ROOT / 'index.html' if page == 'home' else ROOT / '404.html' if page == '404' else ROOT / page / 'index.html'
        write(path, render(page))
    for old in ['building', 'templates']:
        write(ROOT / old / 'index.html', redirect_document('/projects/'))
    write(ROOT / 'sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(f'  <url><loc>{ORIGIN + url(p)}</loc><lastmod>{UPDATED}</lastmod></url>' for p in PAGES if p != '404') + '\n</urlset>')
    write(ROOT / 'robots.txt', 'User-agent: *\nAllow: /\n\nSitemap: ' + ORIGIN + '/sitemap.xml')
    print('Built 3 indexable pages, 17 combined projects, selected logo, legacy redirects, 404 and sitemap.')

if __name__ == '__main__':
    build()
