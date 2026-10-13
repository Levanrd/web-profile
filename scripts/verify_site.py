"""Validate static SEO signals, preserved content, and local asset/link targets."""
import json
from pathlib import Path
from urllib.parse import urlsplit, unquote
from xml.etree import ElementTree
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://www.levanrd.com'
paths = ['index.html', 'projects/index.html', 'resume/index.html']
titles, descriptions, canonicals = set(), set(), set()
for name in paths:
    soup = BeautifulSoup((ROOT / name).read_text(encoding='utf-8'), 'html.parser')
    assert len(soup.select('h1')) == 1, name
    title = soup.title.get_text()
    description = soup.select_one('meta[name=description]')['content']
    canonical = soup.select_one('link[rel=canonical]')['href']
    assert title not in titles and description not in descriptions and canonical not in canonicals
    titles.add(title); descriptions.add(description); canonicals.add(canonical)
    assert canonical.startswith(ORIGIN), name
    assert 'noindex' not in soup.select_one('meta[name=robots]')['content'], name
    assert soup.select_one('meta[name="twitter:card"]')['content'] == 'summary_large_image'
    assert (ROOT / urlsplit(soup.select_one('meta[property="og:image"]')['content']).path.lstrip('/')).is_file()
    structured = json.loads(soup.select_one('script[type="application/ld+json"]').string)
    assert structured['@context'] == 'https://schema.org'
    assert structured['@graph']
    assert soup.html['data-theme'] == 'dark', name
    assert [a.get_text(strip=True) for a in soup.select('.site-header nav a')] == ['Projects', 'Resume'], name
    assert soup.select_one('.site-header .brand')['href'] == '/'
    assert soup.select_one('.site-header .brand img')['src'] == '/assets/brand/lester-emblem.png'
    print(f'{name}: unique metadata, canonical, one H1, valid JSON-LD, social image')

for path in [ROOT / p for p in paths] + [ROOT / '404.html'] + list((ROOT / 'mockups').rglob('*.html')):
    soup = BeautifulSoup(path.read_text(encoding='utf-8'), 'html.parser')
    for element in soup.select('[href], img[src], script[src]'):
        value = element.get('href', element.get('src', ''))
        parsed = urlsplit(value)
        if parsed.scheme or value.startswith('#') or not parsed.path:
            continue
        target = ROOT / unquote(parsed.path.lstrip('/')) if value.startswith('/') else path.parent / unquote(parsed.path)
        assert target.is_file() or (target / 'index.html').is_file(), f'{path}: missing {value}'
    if 'mockups' in path.parts or path.name == '404.html':
        assert 'noindex' in soup.select_one('meta[name=robots]')['content'], path

sitemap = ElementTree.parse(ROOT / 'sitemap.xml')
locations = {loc.text for loc in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
assert locations == canonicals, 'Sitemap must exactly match canonical indexable pages'
projects = BeautifulSoup((ROOT / 'projects/index.html').read_text(encoding='utf-8'), 'html.parser')
assert len(projects.select('.work-card')) == 17
assert len(projects.select('.work-card[data-category="Websites"]')) == 9
assert len(projects.select('[data-buy-template]')) == 8
structured = json.loads(projects.select_one('script[type="application/ld+json"]').string)
assert len(next(item for item in structured['@graph'] if item['@type'] == 'ItemList')['itemListElement']) == 17
for old in ['building', 'templates']:
    redirect = BeautifulSoup((ROOT / old / 'index.html').read_text(encoding='utf-8'), 'html.parser')
    assert redirect.select_one('meta[http-equiv="refresh"]')['content'] == '0;url=/projects/'
    assert 'noindex' in redirect.select_one('meta[name=robots]')['content']
resume = BeautifulSoup((ROOT / 'resume/index.html').read_text(encoding='utf-8'), 'html.parser')
assert len(resume.select('.experience-list .resume-job')) == 5
active = [p for p in (ROOT / 'mockups').glob('*/*/index.html') if p.parent.name in ['home', 'projects', 'resume', '404']]
assert len(active) == 12
for page in ['home', 'projects', 'resume', '404']:
    for theme in ['studio', 'dark', 'light']:
        assert (ROOT / f'output/playwright/mockups/{page}-{theme}.png').is_file()
print('All internal links/assets exist. Sitemap matches three canonical pages. All 17 projects, selected logo, redirects, and 12 current mockups verified.')
