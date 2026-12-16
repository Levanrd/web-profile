"""Components for the public portfolio. Content and routes are shared with build_site."""
import json
from html import escape

from catalog import PROJECTS, ROOT, PAGES, ORIGIN, category, picture, schema, slug, url

ARROW = '<svg class="arrow" aria-hidden="true" viewBox="0 0 24 24"><path d="M5 19 19 5M5 5h14v14"/></svg>'
DOWN = '<svg class="arrow" aria-hidden="true" viewBox="0 0 24 24"><path d="M12 2v19m-8-8 8 8 8-8"/></svg>'
LAYERS = [
    ('Interface', 'Frontend', 'I build responsive interfaces and reusable components for web applications, business sites and ecommerce stores.', 'Vue.js, Nuxt.js, React.js, TypeScript, Shopify Liquid', 'Tech Care'),
    ('Logic', 'Backend & APIs', 'I connect interfaces to business rules, authentication and external services through server-side applications and APIs.', 'Laravel, PHP, Node.js, Express.js, REST APIs', 'Aquila'),
    ('Data', 'Databases', 'I design databases, write and optimize queries, and manage migrations for production applications.', 'MySQL, PostgreSQL, MongoDB, Supabase', 'Budget Planner'),
]
FEATURED = [PROJECTS[i] for i in (0, 1, 5, 3)]


def header(page):
    nav = ''.join(f'<a href="{url(p)}" {"aria-current=\"page\"" if p == page else ""}>{p.title()}</a>'
                  for p in ['projects', 'resume'])
    return f'''<a class="skip" href="#main">Skip to content</a>
    <header class="wrap mast">
      <a class="brand" href="/" aria-label="Lester Ivan Dalaguit home">L</a>
      <nav aria-label="Primary">{nav}<a href="#contact">Contact {ARROW}</a></nav>
      <button class="theme" aria-label="Switch to dark theme" aria-pressed="false"><span></span></button>
    </header>'''


def footer():
    return f'''<footer id="contact" class="wrap" tabindex="-1">
      <p class="kicker">Contact</p>
      <a class="contact-title" href="mailto:lesterivan.dalaguit@gmail.com">Let’s talk{ARROW}</a>
      <div class="email"><a href="mailto:lesterivan.dalaguit@gmail.com">lesterivan.dalaguit@gmail.com</a>
      <button data-copy aria-label="Copy email address" title="Copy email address"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="8" y="8" width="13" height="13" rx="2"/><path d="M14 5V3H3v11h2"/></svg></button><span role="status"></span></div>
      <div class="end"><span>© 2026 Lester Ivan Dalaguit</span>
      <a href="https://github.com/Levanrd" target="_blank" rel="noopener noreferrer">GitHub {ARROW}</a>
      <a href="/resume/">Resume</a><a href="#top">Back to top <span class="up">{DOWN}</span></a></div>
    </footer>'''


FLIP = '''<span class="id-action">Flip badge <svg aria-hidden="true" viewBox="0 0 24 24">
  <path d="M3 10a9 9 0 0 1 15.7-4L21 9M21 3v6h-6M21 14a9 9 0 0 1-15.7 4L3 15M3 21v-6h6"/>
</svg></span>'''

HERO = f'''<section class="badge-hero" aria-label="Introduction">
  <div class="wrap badge-layout">
    <div class="greeting">
      <p class="kicker">Software Developer</p>
      <h1>Hi, I’m Lester.<br><span>I build software.</span></h1>
      <p>Full-stack web applications and ecommerce<br> from Davao City, Philippines.</p>
      <div class="intro-links"><a href="/projects/" class="primary">View projects {ARROW}</a>
        <a href="/resume/">Resume {ARROW}</a></div>
    </div>
    <div class="rig">
      <svg class="cord" aria-hidden="true" viewBox="0 0 1000 50" preserveAspectRatio="none">
        <path d="M0 0 C180 0 355 49 500 49 S851 0 1000 14" vector-effect="non-scaling-stroke"/>
      </svg>
      <div class="pendulum">
        <span class="tether" aria-hidden="true"></span>
        <button class="badge" aria-describedby="gesture" disabled>
          <span class="id-rotor">
            <span class="id-face id-front">
              <span class="id-top">Developer ID <span>001</span></span>
              <span class="portrait">
                <img src="/assets/badge/avatar.webp" width="800" height="800" fetchpriority="high" alt="Lester in a brown L cap and lavender hoodie">
                <img class="eyelids" src="/assets/badge/blink.webp" width="800" height="800" alt="">
              </span>
              <strong>Lester Ivan Dalaguit</strong>
              <span class="id-role">Full-Stack Developer</span>
              {FLIP}
            </span>
            <span class="id-face id-back" aria-hidden="true">
              <span class="id-top">Developer ID <span>001</span></span>
              <strong>Lester Ivan Dalaguit</strong>
              <span class="id-role">Full-Stack Developer</span>
              <span class="id-bio">Davao City, Philippines<br>6+ years of experience<br>Laravel · Vue.js · Nuxt.js · Shopify</span>
              <img src="/assets/badge/github.svg" width="148" height="148" alt="Scan to open Lester’s GitHub profile at github.com/Levanrd">
              <span class="id-email">lesterivan.dalaguit@gmail.com</span>
              {FLIP}
            </span>
          </span>
        </button>
        <svg class="clasp" viewBox="0 0 48 55" aria-hidden="true">
          <defs>
            <linearGradient id="chrome" x1="0" x2="1" y1=".1" y2=".25">
              <stop stop-color="#554944"/><stop offset=".14" stop-color="white"/>
              <stop offset=".34" stop-color="#645852"/><stop offset=".6" stop-color="#fffaf0"/>
              <stop offset=".85" stop-color="#57514f"/><stop offset="1" stop-color="#fff"/>
            </linearGradient>
            <path id="shackle" d="M12 49Q9 48 9 43V25a15 15 0 1 1 30 0v18q0 5-3 6"/>
          </defs>
          <use href="#shackle" stroke="#433d3a" stroke-width="7"/>
          <use href="#shackle" stroke="url(#chrome)" stroke-width="5"/>
          <rect x="20" y="1" width="8" height="18" rx="4" fill="url(#chrome)" stroke="#675e58" stroke-width="1"/>
        </svg>
      </div>
      <p id="gesture">Drag to swing · Tap to flip</p>
    </div>
    <a href="#work" class="work-jump">{DOWN} Selected work</a>
  </div>
</section>'''

def capabilities():
    skills = ''
    for i, (layer, title, detail, tech, project) in enumerate(LAYERS):
        name = layer.lower()
        skills += f'''<details id="{name}" name="layers" {'open' if not i else ''}>
        <summary><small>0{i+1}</small>{layer}<span></span></summary>
        <div><h3>{title}</h3><p>{detail}</p><p class="tools">{tech}</p>
        <a class="under" href="/projects/#{slug(project)}">View {escape(project)} {ARROW}</a></div></details>'''
    return skills


def actions(rec):
    links = ''.join(f'<a href="{escape(a["href"])}" target="_blank" rel="noopener noreferrer">{escape(a["label"])} {ARROW}</a>' for a in rec['links'])
    if rec['name'] in ('Inventory Management System', 'MegaMart', 'Y2DN'):
        links = links.replace('View Repo ', 'Repo (access limited) ')
    if rec.get('is_sample'):
        links += f'<button data-buy-template="{escape(rec["name"])}">Buy Template {ARROW}</button>'
    return links


def archive(records):
    rows = []
    for i, rec in enumerate(records):
        name = escape(rec['name'])
        ident = slug(rec['name'])
        kind = 'Active build' if i < 2 else 'Website sample' if rec.get('is_sample') else category(rec)
        rows.append(f'''<article id="{ident}" data-category="{category(rec)}" class="project">
          <h3><button class="row" aria-expanded="true" aria-controls="more-{ident}">
            <small>{i+1:02}</small><span>{name}</span><i aria-hidden="true"></i>
          </button></h3>
          <div class="project-info" id="more-{ident}">
            <p class="kind">{kind}</p><p>{escape(rec['description'])}</p>
            {f'<p class="tools">{escape(rec["tech"])}</p>' if rec['tech'] else ''}
            <button class="mobile-preview" data-gallery="{ident}" aria-label="Enlarge {name}">{picture(rec, i == 0 and len(records) > 5)}</button>
            <div class="actions"><button data-gallery="{ident}">Gallery ({len(rec['images'])}) {ARROW}</button>{actions(rec)}</div>
          </div></article>''')
    return f'''<div class="index">
        <div class="rows">{''.join(rows)}</div>
        <div class="showcase">
          <button class="stage" data-gallery="aquila" aria-label="Open Aquila gallery">{picture(records[0], len(records) > 5)}<span>{ARROW}</span></button>
          <div class="caption"><span>Aquila</span><span>01 / {len(records):02}</span></div>
        </div></div>'''


def content(page):
    if page == 'home':
        return f'''{HERO}
        <section class="wrap work" id="work"><div class="section-title">
          <h2>Selected work<span class="stop"></span></h2><a class="under" href="/projects/">All {len(PROJECTS)} projects {ARROW}</a>
        </div>{archive(FEATURED)}</section>
        <section class="wrap about" id="about">
          <div><p class="kicker">Capabilities</p><h2>From interface<br>to infrastructure<span class="stop"></span></h2>
          <p>I’m Lester, a full-stack web developer with 6+ years of experience building production applications, ecommerce stores and custom client systems.</p>
          <p>I work across the stack, from the first interface to deployment and ongoing maintenance.</p>
          <a class="under" href="/resume/">See my experience {ARROW}</a></div>
          <div class="skills">{capabilities()}</div>
        </section>'''
    if page == 'projects':
        filters = ''.join(f'<button aria-pressed="{str(c=="All").lower()}" data-filter="{c}">{c}</button>'
                          for c in ['All', 'Applications', 'Ecommerce', 'Websites'])
        return f'''<section class="wrap projects"><div class="section-title"><h1>Projects<span class="stop"></span></h1>
        <p>Applications, ecommerce storefronts<br>and website samples.</p></div>
        <div class="filters" role="group" aria-label="Filter projects">{filters}<span role="status">{len(PROJECTS)} projects</span></div>
        {archive(PROJECTS)}</section>'''
    if page == 'resume':
        resume = (ROOT / 'content/resume.html').read_text(encoding='utf-8')
        resume = resume.replace('<div class="resume-header">', '<div class="resume-header"><img class="headshot" src="/assets/badge/avatar.webp" alt="" width="128" height="128">')
        resume = resume.replace('LESTER IVAN DALAGUIT', 'Lester Ivan <span>Dalaguit</span>')
        resume = resume.replace('www.levanrd.com', ORIGIN.removeprefix('https://'))
        return f'''<div class="wrap resume"><div class="toolbar"><p class="kicker">Resume</p>
        <a class="primary" href="/pdf/Lester-Ivan-Dalaguit.pdf" download>Download PDF {DOWN}</a>
        <button data-print>Print resume</button></div>{resume}</div>'''
    return f'''<section class="wrap missing"><h1>404<span class="stop"></span></h1><p>This page couldn’t be found.</p><a href="/" class="primary">Back home {ARROW}</a></section>'''


def dialogs(page):
    records = PROJECTS if page == 'projects' else FEATURED
    data = json.dumps({slug(r['name']): r for r in records}, ensure_ascii=False).replace('</', '<\\/')
    return f'''<dialog id="gallery" aria-labelledby="project-title">
      <div class="bar"><h2 id="project-title">Gallery</h2>
      <a class="original" target="_blank" rel="noopener">Full size {ARROW}</a>
      <button class="close" aria-label="Close gallery" autofocus>×</button></div>
      <div class="viewer"><img alt=""><p role="alert" hidden>Image unavailable. Try the full size link.</p></div>
      <div class="bar transport"><button class="prev" aria-label="Previous image">{DOWN}</button>
      <div class="strip" role="group" aria-label="Choose screenshot"></div>
      <div role="status"></div><button class="next" aria-label="Next image">{DOWN}</button></div>
    </dialog>
    <dialog id="inquiry" aria-labelledby="inquiry-title"><div class="bar"><h2 id="inquiry-title">Buy template</h2>
      <button class="close" aria-label="Close inquiry">×</button></div><label>Message<textarea rows="4"></textarea></label>
      <a class="primary" target="_blank" rel="noopener" href="https://wa.me/639660476105">Continue on WhatsApp {ARROW}</a>
      <p>Review and send your message in WhatsApp.</p></dialog>
    <script type="application/json" id="gallery-data">{data}</script>'''


def render(page):
    title, description = map(escape, PAGES[page])
    canonical = ORIGIN + url(page)
    seo = f'''<link rel="canonical" href="{canonical}">
      <meta name="robots" content="index, follow, max-image-preview:large">
      <script type="application/ld+json">{schema(page)}</script>''' if page != '404' else '<meta name="robots" content="noindex, follow">'
    return f'''<!doctype html>
<html lang="en-PH" data-theme="light" id="top">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <meta name="author" content="Lester Ivan Dalaguit">
  <meta name="theme-color" content="#faf6f2">
  <meta name="google-site-verification" content="4prKnC-ECcFobzcrpTCeJCrwnuhcJkuzk7jpvF0ofrM">
  {seo}
  <link rel="me" href="https://github.com/Levanrd">
  <link rel="icon" href="/assets/brand/ld.svg" type="image/svg+xml">
  <link rel="preload" href="/assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/inter-display.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/plex.woff2" as="font" type="font/woff2" crossorigin>
  <meta property="og:type" content="website">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:site_name" content="Lester Ivan Dalaguit">
  <meta property="og:locale" content="en_PH">
  <meta property="og:image" content="{ORIGIN}/assets/og/{page}.png">
  <meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{title}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{description}">
  <meta name="twitter:image" content="{ORIGIN}/assets/og/{page}.png">
  <script>try{{const t=localStorage.getItem("portfolio-theme");if(["light","dark"].includes(t))document.documentElement.dataset.theme=t}}catch{{}}</script>
  <link rel="stylesheet" href="/css/portfolio.css">
  <script defer src="/js/vendor/gsap.min.js"></script>
  {'<link rel="stylesheet" href="/css/badge.css"><script defer src="/js/badge.js"></script>' if page == 'home' else ''}
  <script defer src="/js/portfolio.js"></script>
</head>
<body data-page="{page}">
  {header(page)}
  <main id="main" tabindex="-1">{content(page)}</main>
  {footer()}
  {dialogs(page) if page in ('home','projects') else ''}
</body></html>'''
