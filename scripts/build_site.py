"""Build static, crawlable pages and three complete design mockups. Python + Pillow."""
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import unquote
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / 'content/portfolio.json').read_text(encoding='utf-8'))
PROJECTS = DATA['projects'] + [dict(record, is_sample=True) for record in DATA['templates']]
ORIGIN = 'https://www.levanrd.com'
UPDATED = '2026-10-14'
PAGES = {
    'home': ('Lester Ivan Dalaguit | Full-Stack Web Developer in Davao', 'Full-stack web developer in Davao, Philippines. Explore web applications, Shopify ecommerce projects, website templates, and the resume of Lester Ivan Dalaguit.'),
    'projects': ('Web Development Projects & Website Samples | Lester Ivan Dalaguit', 'Browse 17 full-stack applications, ecommerce storefronts, and website samples by Lester Ivan Dalaguit, including Nuxt, Laravel, Shopify, and business websites.'),
    'resume': ('Full-Stack Web Developer Resume | Lester Ivan Dalaguit', 'Read the experience, skills, education, and certification of Lester Ivan Dalaguit, a full-stack developer specializing in Laravel, Vue, WordPress, and Shopify.'),
    '404': ('Page Not Found | Lester Ivan Dalaguit', 'This page could not be found. Return to Lester Ivan Dalaguit’s portfolio or explore web development projects.'),
}
THEMES = {'studio': ('Bold studio', 'Cobalt, oversized type, and a project-led grid.'), 'dark': ('Refined dark', 'Graphite, restrained blue, and a balanced layout.'), 'light': ('Clean light', 'Silver, blue, and an open editorial layout.')}

def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(line.rstrip() for line in text.splitlines()) + '\n', encoding='utf-8')

def slug(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')

def url(page, theme=None):
    if theme:
        return f'/mockups/{theme}/{page}/'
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

def card(record, index=0, templates=False):
    templates = templates or record.get('is_sample', False)
    ident = slug(record['name'])
    links = ''.join(f'<a class="text-link" href="{escape(a["href"])}" target="_blank" rel="noopener noreferrer">{escape(a["label"])} <span aria-hidden="true">↗</span></a>' for a in record['links'])
    buy = f'<button class="text-link" data-buy-template="{escape(record["name"])}">Buy Template <span aria-hidden="true">↗</span></button>' if templates else ''
    kind = 'Website sample' if templates else 'Active build' if record['name'] in ['Aquila', 'Tech Care'] else category(record)
    return f'''<article class="work-card" id="{ident}" data-category="{category(record)}">
      <button class="image-button" data-preview="{ident}" aria-label="Preview images of {escape(record['name'])}">{picture(record, index < 2)}<span class="image-open" aria-hidden="true">↗</span></button>
      <div class="work-copy"><p class="work-kind">{kind}</p><h2>{escape(record['name'])}</h2><p class="work-description">{escape(record['description'])}</p>
      {f'<p class="work-tech">{escape(record["tech"])}</p>' if record['tech'] and not templates else ''}
      <div class="work-actions">{links}{buy}<button class="text-link" data-preview="{ident}">Preview Images <span aria-hidden="true">→</span></button></div></div></article>'''

def header(page, theme=None):
    nav = ''.join(f'<a href="{url(p, theme)}" {"aria-current=\"page\"" if p == page else ""}>{p.title()}</a>' for p in ['projects', 'resume'])
    return f'''<a class="skip-link" href="#main">Skip to content</a><header class="site-header"><div class="header-inner"><a class="brand" href="{url('home', theme)}" aria-label="Lester home"><img class="brand-logo" src="/assets/brand/lester-emblem.png" width="1024" height="1024" alt="Lester emblem" fetchpriority="high"></a><nav aria-label="Primary navigation">{nav}</nav><button class="theme-toggle" id="theme-toggle" aria-label="Switch to light theme" title="Switch to light theme" aria-pressed="false">◐</button></div></header>'''

def footer(theme=None):
    return f'''<footer class="site-footer"><div class="footer-top"><p>Have something<br>in mind?</p><a class="contact-link" href="mailto:lesterivan.dalaguit@gmail.com">Let’s talk <span aria-hidden="true">↗</span></a></div><div class="footer-bottom"><span>© 2026 Lester Ivan Dalaguit</span><a href="https://github.com/Levanrd" target="_blank" rel="noopener noreferrer">GitHub ↗</a><a href="{url('resume', theme)}">Resume</a><a href="mailto:lesterivan.dalaguit@gmail.com">Email ↗</a></div></footer>'''

def body(page, theme=None):
    if page == 'home':
        rec = DATA['projects'][0]
        return f'''<section class="home-hero" aria-labelledby="home-title"><div class="hero-heading"><p class="eyebrow">Lester Ivan Dalaguit</p><h1 id="home-title">Full-stack<br>developer<span class="headline-stop">.</span></h1><div class="hero-support"><p>Web applications, ecommerce, and practical tools. Built in Davao, Philippines.</p><a class="primary-button" href="{url('projects', theme)}">Explore projects <span aria-hidden="true">↗</span></a></div></div><div class="hero-project"><a class="hero-image" href="{url('projects', theme)}#aquila">{picture(rec, True, 'hero-preview')}</a><div class="hero-caption"><span>Aquila</span><span>Nuxt + Laravel</span><a href="{url('projects', theme)}#aquila">Active build ↗</a></div></div></section>
          <section class="home-work" aria-labelledby="selected-title"><div class="section-heading"><h2 id="selected-title">Built for real work.</h2><p>A selection of applications and storefronts from the portfolio.</p></div><div class="selected-grid">{''.join(card(DATA['projects'][i], i) for i in [1, 5])}</div></section>
          <section class="about-section" aria-labelledby="about-title"><h2 id="about-title">From interface<br>to infrastructure.</h2><div><p>Full-stack web developer with 6+ years of experience building production applications, ecommerce stores, and custom client systems.</p><p>I work across frontend, backend, databases, API integrations, deployment, and ongoing maintenance.</p><a class="text-link" href="{url('resume', theme)}">See my experience ↗</a></div></section>'''
    if page == 'projects':
        cats = ['Applications', 'Ecommerce', 'Websites']
        filters = ''.join(f'<button class="filter-button" data-filter="{c}" aria-pressed="false">{c}</button>' for c in cats)
        intro = 'Production applications, ecommerce storefronts, and website samples. A closer look at what I build.'
        cards = ''.join(card(rec, i) for i, rec in enumerate(PROJECTS))
        return f'''<div class="page-heading"><h1 id="{page}-title">{page.title()}<span class="headline-stop">.</span></h1><p>{intro}</p></div><div class="filter-row" aria-label="Filter {page}"><button class="filter-button" data-filter="All" aria-pressed="true">All {page}</button>{filters}<span class="filter-count" aria-live="polite">{len(PROJECTS)} {page}</span></div><section class="work-grid {page}-grid" aria-labelledby="{page}-title">{cards}</section><p class="filter-empty" hidden>No matching items.</p>'''
    if page == 'resume':
        resume = (ROOT / 'content/resume.html').read_text(encoding='utf-8')
        resume = resume.replace('LESTER IVAN DALAGUIT', 'Lester Ivan<br>Dalaguit<span class="headline-stop">.</span>')
        return f'''<div class="resume-toolbar"><span>Experience & capabilities</span><div><a class="primary-button" href="/pdf/LesterIvanDalaguit(Resume).pdf" download>Download PDF ↗</a><button class="text-link" data-print-resume>Print resume</button></div></div>{resume}'''
    return f'''<section class="not-found"><h1>404<span class="headline-stop">.</span></h1><div><h2>This page took<br>a different route.</h2><p>The page you’re looking for doesn’t exist or has moved.</p><a class="primary-button" href="{url('home', theme)}">Back to home ↗</a><a class="text-link" href="{url('projects', theme)}">Explore projects →</a></div></section>'''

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

def document(page, theme=None):
    title, description = PAGES[page]
    robots = 'noindex, follow' if theme or page == '404' else 'index, follow, max-image-preview:large'
    chosen = theme or 'dark'
    canonical = f'<link rel="canonical" href="{ORIGIN + url(page)}">' if page != '404' else ''
    controls = f'<aside class="mockup-bar" aria-label="Design preview"><a href="/mockups/">← All mockups</a><span>{THEMES[chosen][0]} / {page.title()}</span><a href="{url(page)}">View redesign ↗</a></aside>' if theme else ''
    theme_script = '' if theme else '<script>try{const t=localStorage.getItem("portfolio-theme");if(["dark","light"].includes(t))document.documentElement.dataset.theme=t}catch(e){}</script>'
    return f'''<!doctype html><html lang="en-PH" data-theme="{chosen}"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)}</title><meta name="description" content="{escape(description)}"><meta name="author" content="Lester Ivan Dalaguit"><meta name="robots" content="{robots}"><meta name="theme-color" content="#1749d1"><meta name="google-site-verification" content="4prKnC-ECcFobzcrpTCeJCrwnuhcJkuzk7jpvF0ofrM">{canonical}<link rel="icon" type="image/svg+xml" href="/svg/vue.svg"><link rel="me" href="https://github.com/Levanrd"><link rel="preload" href="/assets/fonts/manrope.ttf" as="font" type="font/ttf" crossorigin><link rel="stylesheet" href="/css/site.css">{theme_script}<meta property="og:type" content="website"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(description)}"><meta property="og:url" content="{ORIGIN + url(page)}"><meta property="og:site_name" content="Lester Ivan Dalaguit"><meta property="og:locale" content="en_PH"><meta property="og:image" content="{ORIGIN}/assets/og/{page}.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{escape(title)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{escape(title)}"><meta name="twitter:description" content="{escape(description)}"><meta name="twitter:image" content="{ORIGIN}/assets/og/{page}.png">{'<script type="application/ld+json">' + schema(page) + '</script>' if page != '404' else ''}<script src="/js/site.js" defer></script></head><body data-page="{page}" {'data-mockup="true"' if theme else ''}>{controls}{header(page, theme)}<main id="main" class="site-main" tabindex="-1">{body(page, theme)}</main>{footer(theme)}
      <dialog class="image-dialog" id="imageModal" aria-labelledby="modalTitle"><div class="dialog-header"><h2 id="modalTitle">Project preview</h2><button class="close-button" data-close-dialog aria-label="Close image preview">×</button></div><div class="dialog-image"><img id="modalImage" alt=""></div><div class="dialog-controls"><div class="preview-nav" aria-label="Image navigation"><button class="preview-chevron" id="modalPrev" type="button" aria-label="Previous image" title="Previous image"><span aria-hidden="true">‹</span></button><button class="preview-chevron" id="modalNext" type="button" aria-label="Next image" title="Next image"><span aria-hidden="true">›</span></button></div><span id="modalStatus" aria-live="polite"></span></div></dialog>
      <dialog class="chat-dialog" id="templateChat" aria-labelledby="templateChatTitle"><div class="dialog-header"><h2 id="templateChatTitle">Buy a website template</h2><button class="close-button" data-close-chat aria-label="Close template chat">×</button></div><p>Selected: <strong id="templateChatSelection">Website template</strong></p><label for="templateChatMessage">Message</label><textarea id="templateChatMessage" rows="4"></textarea><a class="primary-button" id="templateWhatsAppLink" href="https://wa.me/639660476105" target="_blank" rel="noopener noreferrer">Continue on WhatsApp ↗</a><p class="chat-note">WhatsApp opens to send your message. Replies continue in WhatsApp.</p></dialog>
      <script type="application/json" id="gallery-data">{json.dumps({slug(r['name']): r for r in PROJECTS}, ensure_ascii=False).replace('</', '<\\/')}</script></body></html>'''.replace('/assets/fonts/manrope.ttf', '/assets/fonts/manrope.woff2').replace('type="font/ttf"', 'type="font/woff2"').replace('href="/svg/vue.svg"', 'href="/assets/brand/lester-emblem.png"').replace('type="image/svg+xml"', 'type="image/png"').replace('content="#1749d1"', 'content="#14171d"' if chosen == 'dark' else 'content="#f1f3f5"' if chosen == 'light' else 'content="#1749d1"')

def gallery():
    rows = ''
    for page in PAGES:
        panels = ''.join(f'<article><a class="mockup-shot" href="{url(page, t)}"><img src="/output/playwright/mockups/{page}-{t}.png" alt="{page.title()} mockup in the {info[0]} direction" width="1440" height="1000" loading="lazy"></a><div class="mockup-caption"><h3>{info[0]}</h3><a href="{url(page, t)}">Open preview ↗</a><a href="/output/playwright/mockups/{page}-{t}.png" download>PNG ↓</a></div></article>' for t, info in THEMES.items())
        rows += f'<section class="comparison-section" id="{page}"><h2>{page.title()}</h2><div class="comparison-grid">{panels}</div></section>'
    return f'''<!doctype html><html lang="en" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex, follow"><title>12 Redesign Mockups | Lester Ivan Dalaguit</title><link rel="stylesheet" href="/css/site.css"></head><body class="mockup-gallery"><header class="gallery-header"><a class="brand" href="/" aria-label="Lester home"><img class="brand-logo" src="/assets/brand/lester-emblem.png" width="44" height="44" alt="Lester emblem" style="width:44px;height:44px"></a><a href="/">Open Refined dark redesign ↗</a></header><main class="gallery-main"><p class="eyebrow">Design exploration</p><h1>One portfolio.<br>Three directions.</h1><p class="gallery-intro">12 mockups across Home, Projects, Resume, and 404. Projects includes all applications and website samples. Refined dark is the selected redesign, with a light/dark switch.</p><nav class="gallery-nav" aria-label="Mockup pages">{''.join(f'<a href="#{p}">{p.title()}</a>' for p in PAGES)}</nav>{rows}</main></body></html>'''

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
    og = ROOT / 'assets/og'
    og.mkdir(parents=True, exist_ok=True)
    fontpath = str(ROOT / 'assets/fonts/manrope.ttf')
    for page in PAGES:
        img = Image.new('RGB', (1200, 630), '#14171d')
        draw = ImageDraw.Draw(img)
        draw.text((64, 50), 'Lester', font=ImageFont.truetype(fontpath, 30), fill='#f0f3ff')
        label = 'Full-stack\ndeveloper.' if page == 'home' else 'Lester Ivan\nDalaguit.' if page == 'resume' else page.title() + '.'
        draw.multiline_text((60, 174), label, font=ImageFont.truetype(fontpath, 100), spacing=0, fill='#f0f3ff')
        draw.text((64, 528), 'Web applications / Ecommerce / Websites', font=ImageFont.truetype(fontpath, 24), fill='#e4eaff')
        img.save(og / f'{page}.png', optimize=True)

def build():
    assets()
    for page in PAGES:
        path = ROOT / 'index.html' if page == 'home' else ROOT / '404.html' if page == '404' else ROOT / page / 'index.html'
        write(path, document(page))
        for theme in THEMES:
            write(ROOT / 'mockups' / theme / page / 'index.html', document(page, theme))
    write(ROOT / 'mockups/index.html', gallery())
    for old in ['building', 'templates']:
        write(ROOT / old / 'index.html', redirect_document('/projects/'))
        for theme in THEMES:
            write(ROOT / 'mockups' / theme / old / 'index.html', redirect_document(url('projects', theme)))
    write(ROOT / 'sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(f'  <url><loc>{ORIGIN + url(p)}</loc><lastmod>{UPDATED}</lastmod></url>' for p in PAGES if p != '404') + '\n</urlset>')
    write(ROOT / 'robots.txt', 'User-agent: *\nAllow: /\n\nSitemap: ' + ORIGIN + '/sitemap.xml')
    print('Built 3 indexable pages, 17 combined projects, selected logo, legacy redirects, 404, 12 mockups, and sitemap.')

if __name__ == '__main__':
    build()
