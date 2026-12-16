"""Shared metadata, portfolio content, responsive previews and structured data."""
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import unquote
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / 'content/portfolio.json').read_text(encoding='utf-8'))
PROJECTS = DATA['projects'] + [dict(record, is_sample=True) for record in DATA['templates']]
ORIGIN = 'https://levanrd.vercel.app'
UPDATED = '2026-12-17'
PAGES = {
    'home': ('Lester Ivan Dalaguit | Full-Stack Web Developer in Davao', 'Full-stack web developer in Davao, Philippines. Explore web applications, Shopify ecommerce projects, website templates, and the resume of Lester Ivan Dalaguit.'),
    'projects': ('Web Development Projects & Website Samples | Lester Ivan Dalaguit', 'Browse 17 full-stack applications, ecommerce storefronts, and website samples by Lester Ivan Dalaguit, including Nuxt, Laravel, Shopify, and business websites.'),
    'resume': ('Full-Stack Web Developer Resume | Lester Ivan Dalaguit', 'Read the experience, skills, education, and certification of Lester Ivan Dalaguit, a full-stack developer specializing in Laravel, Vue, WordPress, and Shopify.'),
    '404': ('Page Not Found | Lester Ivan Dalaguit', 'This page could not be found. Return to Lester Ivan Dalaguit’s portfolio or explore web development projects.'),
}


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(line.rstrip() for line in text.splitlines()) + '\n', encoding='utf-8')

def slug(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')

def url(page):
    return '/' if page == 'home' else '/404.html' if page == '404' else f'/{page}/'

def preview_image(record):
    preferred = {'Budget Planner': 'dashboard.png', 'Inventory Management System': 'dashboard.png'}
    return next((img for img in record['images'] if img['src'].endswith(preferred.get(record['name'], '__none__'))), record['images'][0])

def asset(record):
    return f'/assets/previews/{slug(record["name"])}.webp'

def picture(record, eager=False, cls='project-image'):
    img = preview_image(record)
    loading = 'eager' if eager else 'lazy'
    with Image.open(ROOT / asset(record).lstrip('/')) as preview:
        width, height = preview.size
    small = asset(record).replace('.webp', '-600.webp')
    sizes = '(max-width: 767px) calc(100vw - 40px), 1280px' if cls == 'hero-preview' else '(max-width: 767px) calc(100vw - 40px), (max-width: 1050px) 50vw, 800px'
    srcset = f'srcset="{small} 600w, {asset(record)} {width}w" sizes="{sizes}"' if width > 600 else ''
    return f'<img class="{cls}" src="{asset(record)}" {srcset} alt="{escape(img["alt"])}" width="{width}" height="{height}" loading="{loading}" decoding="async" {"fetchpriority=\"high\"" if eager else ""}>'

def category(record):
    if record.get('is_sample'): return 'Websites'
    if record['name'] in ['4Winners Merch', 'Woz Ecommerce Platform', 'MegaMart']: return 'Ecommerce'
    if record['name'] == 'Y2DN': return 'Websites'
    return 'Applications'

def schema(page):
    person = {'@type': 'Person', '@id': ORIGIN + '/#person', 'name': 'Lester Ivan Dalaguit', 'url': ORIGIN + '/', 'jobTitle': 'Full-Stack Web Developer', 'sameAs': ['https://github.com/Levanrd'], 'address': {'@type': 'PostalAddress', 'addressLocality': 'Davao City', 'addressCountry': 'PH'}, 'knowsAbout': ['Next.js', 'React.js', 'Vue.js', 'Nuxt', 'Laravel', 'Node.js', 'Shopify', 'WordPress', 'TypeScript', 'Supabase', 'Docker', 'Vercel', 'Render', 'Codex', 'Postman', 'Search Engine Optimization']}
    website = {'@type': 'WebSite', '@id': ORIGIN + '/#website', 'url': ORIGIN + '/', 'name': 'Lester Ivan Dalaguit', 'publisher': {'@id': ORIGIN + '/#person'}}
    profile = {'@type': 'ProfilePage' if page in ['home', 'resume'] else 'CollectionPage', '@id': ORIGIN + url(page) + '#page', 'url': ORIGIN + url(page), 'name': PAGES[page][0], 'description': PAGES[page][1], 'isPartOf': {'@id': ORIGIN + '/#website'}, 'inLanguage': 'en-PH', 'dateModified': UPDATED, 'mainEntity': {'@id': ORIGIN + '/#person'}}
    graph = [person, website, profile]
    if page == 'projects':
        records = PROJECTS
        items = [{'@type': 'ListItem', 'position': i + 1, 'item': {'@type': 'CreativeWork', 'name': rec['name'], 'description': rec['description'], 'url': ORIGIN + url(page) + '#' + slug(rec['name']), 'image': ORIGIN + asset(rec), 'creator': {'@id': ORIGIN + '/#person'}}} for i, rec in enumerate(records)]
        list_id = ORIGIN + url(page) + '#list'
        profile['mainEntity'] = {'@id': list_id}
        graph.append({'@type': 'ItemList', '@id': list_id, 'itemListElement': items})
    if page != 'home':
        graph.append({'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': ORIGIN + '/'}, {'@type': 'ListItem', 'position': 2, 'name': page.title(), 'item': ORIGIN + url(page)}]})
    return json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('</', '<\\/')
