#!/usr/bin/env python3
"""Build 8westit.com's generated pages and local demonstration data.

Writes home, /start-here/, the business and family plan pages, pricing, 8 West IT 365, the app pages,
Plenipo and the retired /central/ notice; fills the generated sf: regions of the hand-written pages; and
writes the shared frame partials the blog tool copies. --check verifies everything is current."""
from pathlib import Path
from html import escape
import argparse, hashlib, json, re
from collections import namedtuple

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'tools/automation'
BASE='https://8westit.com'
PRODUCT='/8-west-it-365/'
BRAND='assets/automation/8westit-horizontal-f22937cb.webp'
FALLBACK='assets/brand/corporate/8westit-horizontal-transparent-20260909.png'
WAVE='assets/westy/2026/westy-wave-36ed85f0.webp'
APPROVE='assets/westy/2026/westy-approve-79b2e78d.webp'
LOGOS={
 'devices':'milepost-horizontal-55d7fef2.webp','support':'safeharbor-horizontal-8ecf2249.webp',
 'billing':'coastmark-horizontal-198faeaf.webp','knowledge':'logbook-horizontal-0c912322.webp',
 'identity':'8westid-tile-0699f3a2.webp','servers':'controlpanel-horizontal-a800e107.webp'}
APP_SLUGS={'devices':'milepost','support':'safeharbor','billing':'coastmark',
 'knowledge':'logbook','identity':'8-west-id','servers':'control-panel'}
APP_ASSETS={
 '8-west-id':'8-west-id-8e3a56ad.png','milepost':'milepost-7c6e6f81.png',
 'coastmark':'coastmark-d04daf5f.png','safeharbor':'safeharbor-f61e01db.png',
 'logbook':'logbook-2a39a471.png','cloudline':'cloudline-50ccb3fe.png',
 'control-panel':'control-panel-8b10b9e0.png'}
APP_ASSET_SIZES={'8-west-id':(512,512),'milepost':(1802,487),
 'coastmark':(1816,638),'safeharbor':(1851,513),'logbook':(1806,518),
 'cloudline':(1784,532),'control-panel':(1810,506)}
# Self-hosted Inter (content-hashed, served immutable) and the shared frame head that ends every
# page's <head>, so /site.css is always the last stylesheet.
FONT='assets/fonts/inter-latin-wght-normal-3100e775.woff2'
FRAME_HEAD='<link rel="preload" href="/'+FONT+'" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/site.css">'
# Hand-written pages whose <!-- sf:region --> markers the generator fills, with their FRAME route.
FRAME_PAGES={'services.html':'/services.html','service-area.html':'/service-area.html','privacy.html':'/privacy.html',
 '404.html':'/404.html','signin.html':'/signin.html','trail/index.html':'/trail/'}
BLOG_PAGES=['blog/index.html','blog/posts/*/index.html']
GENERATED_BYTES={}
# The one header and footer of every page but the retired Central notice. site_header() and
# site_footer() read these; no page patches their output afterwards.
SKIP='<a class="skip-link" href="#main">Skip to content</a>'
PORTAL='https://safeharbor.8westit.com/portal/'
ID_SIGNIN='https://id.8westit.com/'
FOUNDING='https://id.8westit.com/signup.php?plan=founding'
TRAIL_GAME='https://8wt.8westit.com/?utm_id=8w365-ft-2026-09&amp;utm_source=8westit&amp;utm_medium=website&amp;utm_campaign=founding_trail_sep_2026&amp;utm_source_platform=8westit&amp;utm_content=trail_mobile_nav'
WALKTHROUGH='<span class="sf-cta-pre">Book a </span><span class="sf-cta-main">walkthrough</span>'
def parts(items):
    """Items joined by " · " that wrap cleanly (site.css .sf-parts): no item breaks inside, and the
    separator travels with the item after it and is clipped when that item starts a line."""
    return ('<span class="sf-parts"><span>'+items[0]+'</span>'
      +''.join(f' <span><span class="sf-sep">· </span>{item}</span>' for item in items[1:])+'</span>')
IDLINE_PARTS=['Veteran-owned','Based in San Diego / East County','Serving North America']
IDLINE='<div class="sf-idline">'+parts(IDLINE_PARTS)+'</div>'
# The MSP product serves MSPs worldwide, so its pages drop "Serving North America".
IDLINE_MSP='<div class="sf-idline">'+parts(IDLINE_PARTS[:2])+'</div>'
# Approved short terms (audit 4.5), shown beside every pick group and Start button.
TERMS_LINE='<div class="sf-terms-line">7 days free. Payment method required. First bill on day&nbsp;8 unless canceled.</div>'
SIGNIN_LINKS=[(PORTAL,'Customer sign in'),(ID_SIGNIN,'MSP sign in')]
# One row per route: the header's link set, its CTA (label and href, drawn as an outline when the page's first
# screen has its own gold action, so one gold action leads each screen), and whether the footer carries
# site-footer (analytics source "footer", only where it did before the redesign).
Frame=namedtuple('Frame','links cta href outline analytics_footer')
FRAME={
 '/':Frame('customer','Free Trial','#packages',True,False),
 '/start-here/':Frame('customer','Free Trial','#packages',True,False),
 '/business-signup/':Frame('customer','Free Trial','#start',True,False),
 '/family-signup/':Frame('customer','Free Trial','#plans',True,False),
 '/pricing.html':Frame('pricing','Free Trial','#customer-plans',True,True),
 '/services.html':Frame('customer','Free Trial','/start-here/',True,True),
 '/service-area.html':Frame('customer','Free Trial','/start-here/',True,True),
 '/privacy.html':Frame('customer','Free Trial','/start-here/',True,True),
 '/404.html':Frame('customer','Free Trial','/start-here/',True,True),
 'blog':Frame('customer','Free Trial','/start-here/',True,True),
 '/plenipo/':Frame('customer','Free Trial','/start-here/',True,False),
 # 365 keeps the gold walkthrough on desktop (SPEC 1.6, owner question Q3); its phone row shows "See plans".
 PRODUCT:Frame('msp',WALKTHROUGH,'#contact',False,False),
 'app':Frame('msp',WALKTHROUGH,PRODUCT+'#contact',True,False),
 '/trail/':Frame('msp','Get started',FOUNDING,True,True),
 '/signin.html':Frame('msp','Get started',FOUNDING,False,True)}

def esc(value):return escape(str(value),quote=True)
def js(value):return json.dumps(value,ensure_ascii=False).replace('<',r'\u003c')
def url(path):
    content=GENERATED_BYTES[path] if path in GENERATED_BYTES else (ROOT/path).read_bytes()
    # Git checkouts may use CRLF on Windows; versions describe text content.
    if Path(path).suffix in ('.js','.css'):content=content.replace(b'\r\n',b'\n')
    digest=hashlib.sha256(content).hexdigest()[:8]
    return '/'+path+'?v='+digest
def arrow():return '<svg class="au-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M4 12h15m-6-6 6 6-6 6"/></svg>'
def mark(attrs=''):return f'<picture><source srcset="/{BRAND}" type="image/webp"><img src="/{FALLBACK}" alt="8 West IT, LLC" width="1726" height="594"{attrs}></picture>'
def image(path,alt='',cls='',width=1254,height=1254,eager=False):return f'<img class="{cls}" src="/{path}" alt="{esc(alt)}" width="{width}" height="{height}" loading="{"eager" if eager else "lazy"}" decoding="async">'
def link(label,href,style='au-button',attrs=''):return f'<a class="{style}" href="{href}" {attrs}>{label}{arrow()}</a>'
# Every exact-string edit states how many matches it expects, so a search string
# that drifts out of step with its source stops the build instead of silently
# changing nothing.
def patch(source, old, new, n=1):
    found = source.count(old)
    if found != n: raise SystemExit(f'patch: expected {n} match(es) of {old[:70]!r}, found {found}')
    return source.replace(old, new)
def rsub(pattern, repl, source, n, flags=0):
    result, found = re.subn(pattern, repl, source, flags=flags)
    if found != n: raise SystemExit(f'rsub: expected {n} match(es) of {pattern[:70]!r}, found {found}')
    return result
def splice(text, region, content, name=''):
    start, end = f'<!-- sf:{region} -->', f'<!-- /sf:{region} -->'
    if text.count(start) != 1 or text.count(end) != 1 or text.index(start) > text.index(end):
        raise SystemExit(f'splice: {name or "page"} needs exactly one {start}...{end} region')
    before, rest = text.split(start)
    return before + start + content + end + rest.split(end)[1]
def check_font():
    font = ROOT/FONT
    if not font.is_file(): raise SystemExit(f'font: {FONT} is missing')
    digest = hashlib.sha256(font.read_bytes()).hexdigest()[:8]
    if not font.name.endswith(f'-{digest}.woff2'): raise SystemExit(f'font: {FONT} must carry its sha256[:8] ({digest}) in its name')
    if '/'+FONT not in (ROOT/'site.css').read_text(encoding='utf-8'): raise SystemExit(f'font: site.css does not load /{FONT}')
def finalize(name, html):
    if '@@' in html: raise SystemExit(f'{name}: unresolved token {(re.search(r"@@[A-Z0-9_]*@@", html) or re.search("@@.{0,20}", html))[0]}')
    # The site-frame partials are fragments for the blog tool, not pages.
    if name.startswith('tools/site-frame/'): return html
    if html.count('</head>') != 1: raise SystemExit(f'{name}: expected one </head>')
    # The retired Central notice keeps its bare head.
    if name == 'central/index.html': return html
    # Hand-written pages get the frame head from their sf:head region instead.
    if name not in FRAME_PAGES: html = patch(html, '</head>', FRAME_HEAD+'</head>')
    head = html.split('</head>')[0]
    if head.count(FRAME_HEAD) != 1: raise SystemExit(f'{name}: expected the frame head once')
    styles = re.findall(r'<link\b[^>]*\brel=["\']?stylesheet\b[^>]*>|<style\b', head)
    if not styles or styles[-1] != '<link rel="stylesheet" href="/site.css">':
        raise SystemExit(f'{name}: /site.css must be the last stylesheet before </head>')
    if html.count('class="site-header sf-header"') != 1: raise SystemExit(f'{name}: expected the shared header once')
    if html.count('<footer class="sf-footer') != 1: raise SystemExit(f'{name}: expected the shared footer once')
    # ...and no leftover old header or footer beside it (e.g. outside the sf: markers of a hand-written page).
    if html.count('data-header') != 1 or html.count('<footer') != 1: raise SystemExit(f'{name}: a second header or footer is on the page')
    footer = html.split('<footer class="sf-footer')[1].split('</footer>')[0]
    for label in ('Customer sign in', 'MSP sign in'):
        if f'>{label}</a>' not in footer: raise SystemExit(f'{name}: the footer has lost "{label}"')
    return html
def central_template(name, road=''):
    values={'ARROW':arrow(), 'DARK':url('assets/brand/central/central-on-dark.png'),
      'LIGHT':url('assets/brand/central/central-on-light.png'), 'SQUARE':url('assets/brand/central/central-logo-square-20260923.png'),
      'ICON':url('assets/brand/central/apple-touch-icon.png'), 'ROAD':'/'+road,
      'BITDEFENDER':url('assets/brand/central/bitdefender-transparent-20260924.png'),
      'AUTOCSS':url('automation.css'), 'CENTRALCSS':url('central.css'), 'SCRIPT':url('script.js')}
    source=(SOURCE/name).read_text(encoding='utf-8')
    for key,value in values.items(): source=source.replace('@@'+key+'@@',value)
    return source
def nav_links(route,link_set):
    if link_set=='customer':return [('/pricing.html#customer-plans','Plans &amp; pricing'),('/services.html','Services'),('/blog/','Blog'),(PRODUCT,'For MSPs'),*SIGNIN_LINKS]
    if link_set=='pricing':return [('#customer-plans','Customer plans'),('#msp-plans','MSP plans'),(PRODUCT,'For MSPs'),*SIGNIN_LINKS]
    pricing='#pricing' if route==PRODUCT else PRODUCT+'#pricing'
    game=[(TRAIL_GAME,'Play the Trail<span class="sf-sr"> (opens in a new tab)</span>')] if route=='/trail/' else []
    return [(PRODUCT+'#westy','See it work'),(PRODUCT+'#apps','The suite'),(pricing,'Pricing'),*game,(ID_SIGNIN,'MSP sign in')]
def nav_item(route,href,label):
    if href==route:return f'<span aria-current="page">{label}</span>'
    # On 365 the row's "See plans" is this link at 1100px and below, so only one shows at any width.
    dup=' class="sf-dup"' if route==PRODUCT and href=='#pricing' else ''
    new_tab=' target="_blank" rel="noopener noreferrer"' if href==TRAIL_GAME else ''
    return f'<a{dup} href="{href}"{new_tab}>{label}</a>'
def site_header(route):
    link_set,label,href,outline,_=FRAME[route]
    product=f'<a class="sf-product" href="{PRODUCT}">8 West IT 365</a>' if link_set=='msp' else ''
    style='sf-btn sf-btn--line sf-cta' if outline else 'sf-btn sf-cta'
    # The CTA is doubled so the DOM order matches the visual order: in the menu on desktop, beside the
    # toggle at 1100px and below. 365 alone has a different row CTA from its desktop walkthrough.
    row=f'<a class="{style} sf-cta--row" href="{href}">{label}</a>'
    menu=f'<a class="{style} sf-dup" href="{href}">{label}</a>'
    if route==PRODUCT:
        product='<span class="sf-product" aria-current="page">8 West IT 365</span>'
        row='<a class="sf-btn sf-btn--line sf-cta sf-cta--row" href="#pricing">See plans</a>'
        menu=f'<a class="{style}" href="{href}">{label}</a>'
    links=''.join(nav_item(route,*item) for item in nav_links(route,link_set))
    return f'''<header class="site-header sf-header" data-header><div class="sf-shell sf-bar">
<a class="sf-brand" href="/" aria-label="8 West IT home">{mark()}</a>{product}
{row}
<button class="sf-toggle" type="button" data-nav-toggle aria-controls="primary-nav" aria-expanded="false" aria-label="Open navigation"><span></span><span></span><span></span></button>
<nav class="sf-nav" id="primary-nav" data-nav aria-label="Primary navigation">{links}{menu}</nav>
</div></header>'''
def site_footer(route):
    link_set,*_,analytics_footer=FRAME[route]
    groups=[('Computer care',[('/start-here/','Free Trial'),('/pricing.html','Plans &amp; pricing')]),
      ('For MSPs',[(PRODUCT,'8 West IT 365'),(PRODUCT+'#pricing','MSP plans'),*([(PRODUCT+'#app-directory','Explore apps')] if route=='app' else [])]),
      ('Company',[('/services.html','Services'),('/service-area.html','Service area'),('/blog/','Blog'),('/privacy.html','Privacy'),*([('/plenipo/','Plenipo')] if route in ('/','/plenipo/') else [])]),
      ('Sign in',SIGNIN_LINKS)]
    if link_set=='msp':groups=groups[1:]
    def anchor(href,label):return f'<a href="{href}" aria-current="page">{label}</a>' if href==route else f'<a href="{href}">{label}</a>'
    nav='\n'.join(f'<div><h2 class="sf-foot-h">{title}</h2>{"".join(anchor(*item) for item in links)}</div>' for title,links in groups)
    logo=mark(' loading="lazy" decoding="async"')
    return f'''<footer class="sf-footer{' site-footer' if analytics_footer else ''}"><div class="sf-shell sf-foot">
<div class="sf-foot-id"><a class="sf-brand" href="/" aria-label="8 West IT home">{logo}</a>
{IDLINE_MSP if link_set=='msp' else IDLINE}</div>
<nav class="sf-foot-nav" aria-label="Footer navigation">
{nav}
</nav>
<small class="sf-copy">© <span data-year>2026</span> 8 West IT, LLC</small>
</div></footer>'''
def picks(prefix,layout='rows',light=False):
    """The two plan picks. They lead only to /business-signup/ and /family-signup/ (the link contract);
    the price line describes each link, and the whole tile is clickable."""
    cls='sf-picks'+(' sf-picks--split' if layout=='split' else '')+(' sf-picks--light' if light else '')
    # The price line reads "$29 per paid employee / month · minimum 3 ($87/month)"; the part after the dot is
    # drawn as its own quieter line. On phones the button shows "Choose" and keeps " business" for its name.
    tiles=[('business','Small business','<strong>$29</strong> per paid employee / month','minimum 3 ($87/month)','/business-signup/','business'),
      ('family','Family','<strong>$39</strong> per household / month',parts(['2 supported Windows PCs','$69 for 5']),'/family-signup/','family')]
    return f'<div class="{cls}" role="group" aria-label="Choose a plan">'+''.join(
      f'<div class="sf-pick"><span class="sf-pick__aud">{aud}</span><span class="sf-pick__price" id="{prefix}-{key}-price">{price}<span class="sf-pick__sep"> · </span><span class="sf-pick__note">{note}</span></span>'
      f'<a class="sf-btn sf-pick__go" href="{href}" aria-describedby="{prefix}-{key}-price">Choose<span class="sf-pick__what"> {what}</span></a></div>' for key,aud,price,note,href,what in tiles)+'</div>'
def services_paths():
    """services.html: managed services and the AI computer-care plans side by side, after the hero."""
    return ('<section class="sf-paths sf-on-light section-pad" aria-labelledby="paths-title"><div class="container">'
      '<h2 id="paths-title">Two ways to work with 8 West IT</h2><div class="sf-paths__grid">'
      '<div><h3>Managed IT team (arranged separately)</h3><p>Managed IT, Microsoft 365 administration and security services are arranged separately from Small Business Essentials and FamilyCare.</p>'
      '<a class="button button-secondary" href="#contact">Get in touch</a></div>'
      '<div><h3>AI computer-care plans</h3><p>These plans include AI computer care, not a human helpdesk or Microsoft 365 licenses.</p>'
      f'{picks("svc","rows",light=True)}{TERMS_LINE}</div></div></div></section>')
def next_steps(kind):
    """What happens after Start, in the approved order: account on 8 West ID, then review, then payment."""
    choose='Choose your employee count' if kind=='business' else 'Choose any extra PCs'
    return ('<div class="sf-next"><h3>What happens next</h3><ol role="list">'
      '<li>You continue on 8 West ID (id.8westit.com) and create your account with an email code and a password.</li>'
      f'<li>{choose}, then review your price, billing dates and cancellation steps.</li>'
      '<li>Add a payment method to start your 7 free days. First bill on day 8 unless canceled.</li></ol></div>')
def band():
    return (f'<section class="signup-band"><div class="au-shell"><div><h2>Find your everyday peace of mind.</h2>{TERMS_LINE}</div>'
      f'<div class="au-actions">{link("Choose business","/business-signup/")}{link("Choose family","/family-signup/")}</div></div></section>')
def plenipo_template(name):
    values={'ARROW':arrow(), 'SQUARE':url('assets/brand/plenipo/plenipo-square-on-light.png'),
      'DARK':url('assets/brand/plenipo/plenipo-horizontal-on-dark.png'),
      'AUTOCSS':url('automation.css'), 'PLENIPOCSS':url('plenipo.css'), 'SCRIPT':url('script.js'),
      'HEADER':SKIP+site_header('/plenipo/'),'FOOTER':site_footer('/plenipo/')}
    source=(SOURCE/name).read_text(encoding='utf-8')
    for key,value in values.items():source=source.replace('@@'+key+'@@',value)
    return source
def app_asset(slug):return '/assets/brand/apps/'+APP_ASSETS[slug]
APP_WEBP={APP_SLUGS[k]:LOGOS[k] for k in LOGOS}
def app_directory(apps):
    cards=''.join(f'<a class="ad-directory-card" href="/{slug}/"><strong>{esc(app["name"])}</strong><span>{esc(app["label"])}</span>{arrow()}</a>' for slug,app in apps.items())
    return f'<section class="ad-directory au-section" id="app-directory"><div class="au-shell"><div class="ad-section-heading"><div><p class="ad-eyebrow">Explore the apps</p><h2>Meet the connected tools.</h2><p>Each page explains what the app does and who can access it today.</p></div></div><div class="ad-directory-grid">{cards}</div></div></section>'
def app_page(slug,app,apps):
    route='/'+slug+'/'
    logo_width,logo_height=APP_ASSET_SIZES[slug]
    title=app['name']+' | '+app['label']+' | 8 West IT'
    description=app['description']
    image_url=BASE+app_asset(slug)
    schema={'@context':'https://schema.org','@type':'WebPage','name':title,'url':BASE+route,
      'description':description,'isPartOf':{'@type':'WebSite','name':'8 West IT','url':BASE+'/'},
      'about':{'@type':'SoftwareApplication','name':app['name'],'url':BASE+route,
        'applicationCategory':'BusinessApplication','description':description}}
    breadcrumb={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[
      {'@type':'ListItem','position':1,'name':'8 West IT','item':BASE+'/'},
      {'@type':'ListItem','position':2,'name':'8 West IT 365','item':BASE+PRODUCT},
      {'@type':'ListItem','position':3,'name':app['name'],'item':BASE+route}]}
    logo_img=f'<img src="{app_asset(slug)}" alt="{esc(app["name"])} logo" width="{logo_width}" height="{logo_height}" fetchpriority="high" decoding="async">'
    logo_html=f'<picture><source srcset="/assets/automation/{APP_WEBP[slug]}" type="image/webp">{logo_img}</picture>' if slug in APP_WEBP else logo_img
    capabilities=''.join(f'<article><span class="ad-card-number">0{i}</span><h3>{esc(heading)}</h3><p>{esc(copy)}</p></article>' for i,(heading,copy) in enumerate(app['capabilities'],1))
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(description)}"><meta name="theme-color" content="#07172b"><link rel="canonical" href="{BASE}{route}">
<link rel="icon" href="/assets/brand/corporate/8westit-square-20260907.png" type="image/png"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:type" content="website"><meta property="og:site_name" content="8 West IT"><meta property="og:url" content="{BASE}{route}"><meta property="og:image" content="{image_url}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{image_url}">
<link rel="stylesheet" href="/styles.css"><link rel="stylesheet" href="{url('automation.css')}"><link rel="stylesheet" href="{url('app-pages.css')}">
<script type="application/ld+json">{js(schema)}</script><script type="application/ld+json">{js(breadcrumb)}</script></head>
<body class="automation-site app-discovery">{SKIP}{site_header('app')}<main id="main" tabindex="-1">
<nav class="au-shell ad-breadcrumb" aria-label="Breadcrumb"><a href="/">8 West IT</a><span aria-hidden="true">/</span><a href="/8-west-it-365/">8 West IT 365</a><span aria-hidden="true">/</span><span aria-current="page">{esc(app['name'])}</span></nav>
<section class="ad-hero"><div class="au-shell ad-hero-layout"><div><p class="ad-eyebrow">8 West IT 365 · {esc(app['label'])}</p><h1>{esc(app['name'])}</h1><p class="ad-tagline">{esc(app['headline'])}</p><p class="ad-lead">{esc(app['summary'])}</p><div class="au-actions"><a class="au-button" href="#capabilities">Explore {esc(app['name'])} {arrow()}</a><a class="au-button au-outline-light" href="/8-west-it-365/#contact">Book a walkthrough {arrow()}</a></div><p class="ad-hero-note">Public product information · App access requires an authorized account</p></div><div class="ad-logo-panel">{logo_html}</div></div></section>
<section class="ad-intro au-section" id="capabilities"><div class="au-shell"><div class="ad-section-heading"><p class="ad-eyebrow">What it does</p><h2>Useful work, with a clear owner.</h2><p>{esc(description)}</p></div><div class="ad-capabilities">{capabilities}</div></div></section>
<section class="ad-status au-section"><div class="au-shell ad-status-layout"><div><p class="ad-eyebrow">Current boundary</p><h2>Where {esc(app['name'])}&nbsp;stands.</h2><p>{esc(app['boundary'])}</p></div><div class="ad-availability"><h3>Access and rollout</h3><p>{esc(app['availability'])}</p><a href="{esc(app['access_url'])}" target="_blank" rel="noopener noreferrer">{esc(app['access_label'])} <span class="ad-external" aria-hidden="true">↗</span><span class="au-sr-only"> (opens in a new tab)</span></a><small>For people who already have access. This link opens the application, not a public signup.</small></div></div></section>
{app_directory(apps)}
<section class="ad-closing"><div class="au-shell"><p class="ad-eyebrow">For MSPs and IT support teams</p><h2>See how the apps fit your work.</h2><p>Talk with 8 West IT about your team, current access, and which workflows are ready for you.</p><a class="au-button" href="/8-west-it-365/#contact">Book a walkthrough {arrow()}</a></div></section>
</main>{site_footer('app')}<script src="{url('script.js')}" defer></script><script src="/analytics.js" defer></script></body></html>\n'''
def faq_schema(faqs):return {'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':f['question'],'acceptedAnswer':{'@type':'Answer','text':f['answer']}} for f in faqs]}
def faqs_html(faqs):return ''.join(f'<details><summary>{esc(f["question"])}<span aria-hidden="true"></span></summary><p>{esc(f["answer"])}</p></details>' for f in faqs)
def software():return {'@context':'https://schema.org','@type':'SoftwareApplication','name':'8 West IT 365','slogan':'Work where life takes you.','applicationCategory':'BusinessApplication','operatingSystem':'Web','url':BASE+PRODUCT,'description':'Connected monitoring, support, billing, knowledge and identity for MSPs, with approval-based automation in a controlled internal pilot.','publisher':{'@type':'Organization','name':'8 West IT, LLC','url':BASE+'/'},'offers':{'@type':'AggregateOffer','priceCurrency':'USD','lowPrice':'39','highPrice':'119','offerCount':'4','unitText':'per technician per month'}}
def shell(body,product,data,extra_head=''):
    title='8 West IT 365 | Connected MSP Tools & Controlled Automation' if product else 'Veteran-Owned IT Support in San Diego | 8 West IT'
    description=('Explore connected MSP tools, Westy AI and approval-based automation. Try interactive examples, understand the internal pilot, and plan your next step.' if product else 'Veteran-owned and based in San Diego / East County. IT support and AI computer care for small businesses and families across the United States, Canada and Mexico.')
    route=PRODUCT if product else '/'
    og='assets/og/8westit-365-worldwide-88e1f5e5.jpg' if product else 'assets/brand/corporate/8westit-square-20260907.png'
    schema=software() if product else {'@context':'https://schema.org','@type':'ProfessionalService','name':'8 West IT, LLC','url':BASE+'/','email':'info@8westit.com','description':description,'address':{'@type':'PostalAddress','addressLocality':'San Diego','addressRegion':'CA','addressCountry':'US'},'areaServed':[{'@type':'AdministrativeArea','name':'San Diego County'},{'@type':'Country','name':'United States'},{'@type':'Country','name':'Canada'},{'@type':'Country','name':'Mexico'}],'serviceType':['Managed IT Support','Microsoft 365 Administration','Network Services','Cybersecurity Basics','Compliance Readiness']}
    manifest='/site-365.webmanifest' if product else '/site.webmanifest?v=20260907-branding'
    icon='/assets/brand/8w365/favicon-32x32.png?v=73d0cb4d' if product else '/assets/brand/corporate/8westit-square-20260907.png'
    # Home needs no third stylesheet (central.css matched nothing there, W-70); never emit href="None".
    extra_css=f'<link rel="stylesheet" href="{url("app-pages.css")}">' if product else ''
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(description)}"><meta name="theme-color" content="#07172b"><meta name="google-site-verification" content="W77Vf4sLzboqGHIn2HCyINqq4IM2fahChsLFxmsAo6I">
<link rel="canonical" href="{BASE}{route}"><link rel="icon" href="{icon}" type="image/png"><link rel="apple-touch-icon" href="{icon}"><link rel="manifest" href="{manifest}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:type" content="website"><meta property="og:site_name" content="{'8 West IT 365' if product else '8 West IT, LLC'}"><meta property="og:url" content="{BASE}{route}"><meta property="og:image" content="{BASE}{url(og)}"><meta property="og:image:width" content="{1200 if product else 1254}"><meta property="og:image:height" content="{630 if product else 1254}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{BASE}{url(og)}">
<link rel="stylesheet" href="/styles.css"><link rel="stylesheet" href="{url('automation.css')}">{extra_css}
<script type="application/ld+json">{js(schema)}</script>{f'<script type="application/ld+json">{js(faq_schema(data["faqs"]))}</script>' if product else ''}
{extra_head}</head><body class="{'product-landing' if product else 'business-home'} westy-site automation-site">{SKIP}{site_header(route)}<main id="main" tabindex="-1">{body}</main>{site_footer(route)}
<script src="{url('script.js')}" defer></script><script src="{url('westy.js')}" defer></script><script src="/analytics.js" defer></script>{f'<script src="{url("automation-data.js")}" defer></script>' if product else ''}<script src="{url('automation.js')}" defer></script></body></html>\n'''
def contact(product=False):
    form=(SOURCE/('walkthrough-form.html' if product else 'consultation-form.html')).read_text(encoding='utf-8')
    return f'''<section class="au-contact au-section" id="contact"><div class="au-shell au-contact-layout"><div><h2>{"Let's walk through<br>your working day." if product else "Let's make IT easier."}</h2><p>{"Tell us a bit about your team. We'll tailor a walkthrough to the way you work." if product else "Tell us what slows your team down. We'll start there."}</p>{image(APPROVE,'Westy ready to help','au-contact-mascot')}</div>{form}</div></section>'''
def home(data,road):
    services=[('support','Everyday IT support','A calmer working day.','A clear place to ask for help, visibility into your systems, and a team that follows through.','Explore managed IT','/services.html'),('microsoft','Microsoft 365','Keep your people connected.','Email, Teams, SharePoint and OneDrive, configured around the way your people work. Our team reviews access and changes with you.','Explore Microsoft 365 support','/services.html#microsoft-365'),('security','Security & recovery','Prepare for the unexpected.','Practical account and device protection, backup planning, and recovery conversations grounded in your business needs.','Explore security support','/services.html#security')]
    tabs=''.join(f'<button role="tab" type="button" id="fit-{key}" data-fit="{key}" aria-controls="fit-panel-{key}" aria-selected="{str(i==0).lower()}">{name}</button>' for i,(key,name,*_) in enumerate(services))
    panels=''.join(f'<div role="tabpanel" data-fit-panel id="fit-panel-{key}" aria-labelledby="fit-{key}"><h3>{headline}</h3><p>{copy}</p>{link(label,dest,"au-text-link")}</div>' for key,name,headline,copy,label,dest in services)
    # The plan choice, its prices and the terms sit in the first screen; the cards, steps, questions and a
    # closing band follow, then the other audiences (managed services, MSPs, Plenipo) and the contact form.
    return f'''<section class="au-hero au-home-hero"><img class="au-scene" src="/{road}" alt="" width="1915" height="821" fetchpriority="high"><div class="au-shell au-home-hero-layout"><div class="sf-home-copy">{IDLINE}<h1>Life keeps moving.<br>Let’s care for your PCs.</h1><p class="au-lead">Westy is our AI computer-care assistant. It helps you understand PC problems and take steps to keep your computers updated, secure and running. For small businesses and families across the United States, Canada and Mexico.</p>{picks('home','split')}{TERMS_LINE}{link('Compare plans','#packages','au-text-link au-light sf-more')}</div><div class="au-home-art">{image(WAVE,'Westy welcoming your business and family','au-hero-mascot',eager=True)}</div></div></section>
{customer_template('customer-packages.html','home')}{customer_template('customer-steps.html','home')}{customer_template('customer-faq.html','home')}{band()}<section class="au-section" id="services"><div class="au-shell" data-service-fit><p class="signup-eyebrow">Separate managed business services</p><h2>Need a human support team?</h2><p>Managed IT, Microsoft 365 administration and security services are arranged separately from Small Business Essentials and FamilyCare.</p><div class="au-tabs au-fit-tabs" role="tablist" aria-label="Choose a service">{tabs}</div><div class="au-fit-layout au-fit-layout--single"><div>{panels}</div></div><noscript><p>All three service areas are shown above.</p></noscript></div></section>
<section id="platform" class="wy-bridge au-bridge"><div class="au-shell"><div><h2>Run an MSP? Meet 8 West IT 365.</h2><p>Running an MSP? Meet the suite built inside ours.</p><p class="product-name home-365-name au-sr-only" aria-label="8 West IT 365">8 West IT <span>365</span></p></div>{link('Explore 8 West IT 365',PRODUCT,'wy-text-link au-text-link')}<img src="/assets/brand/8w365/8w365-symbol-dark.svg?v=ff837dc0" alt="A coastal woody wagon with a surfboard" width="300" height="103" loading="lazy"></div></section>
{plenipo_template('plenipo-feature.html')}{contact()}'''
def workflow(data):
    tabs=''.join(f'<button type="button" role="tab" id="workflow-tab-{key}" data-workflow-scenario="{key}" aria-selected="{str(i==0).lower()}" aria-controls="workflow-panel">{esc(value["label"])}</button>' for i,(key,value) in enumerate(data['scenarios'].items()))
    first=data['scenarios']['device']['steps'][0]
    evidence=''.join(f'<div><dt>{esc(e["label"])}</dt><dd>{esc(e["value"])}</dd></div>' for e in first['evidence'])
    steps=''.join(f'<li data-workflow-stage class="{"is-current" if i==0 else ""}"><span>{i+1}</span><strong>{label}</strong></li>' for i,label in enumerate(['Detect','Investigate','Review action','Verify','Record outcome']))
    return f'''<section id="westy" class="au-section au-workflow-section"><span id="how" class="au-anchor"></span><div class="au-shell" data-workflow><div class="au-section-intro"><h2>See what happens next.</h2><p>Choose a scenario and walk through the work. Interactive illustrations with sample data, entirely in your browser.</p></div><div class="au-tabs au-scenario-tabs" role="tablist" aria-label="Workflow examples">{tabs}</div><p class="au-scenario-intro" data-workflow-intro>{esc(data['scenarios']['device']['intro'])}</p><ol class="au-progress" aria-label="Example progress">{steps}</ol>
<div class="au-workflow-frame" id="workflow-panel" data-workflow-panel role="tabpanel" aria-labelledby="workflow-tab-device"><aside><h3>Connected tools</h3><a href="#apps">Milepost{arrow()}</a><a href="#apps">Safeharbor{arrow()}</a><a href="#apps">Logbook{arrow()}</a><a href="#apps">Coastmark{arrow()}</a><p>Shared context.<br>Clear ownership.<br>A record of the outcome.</p></aside><div class="au-workflow-body"><div class="au-workflow-meta"><span data-workflow-position>Step 1 of 5 · Detect</span><span data-workflow-status>{esc(first['status'])}</span></div><h3 tabindex="-1" data-workflow-heading data-workflow-title>{esc(first['title'])}</h3><p data-workflow-text>{esc(first['text'])}</p><div class="au-evidence"><div><span>App in this step</span><strong data-workflow-app>{esc(first['app'])}</strong><p>Sample data</p></div><dl data-workflow-evidence>{evidence}</dl></div>
<div data-review-controls hidden><div data-draft-controls hidden><label for="example-draft">Edit the sample reply</label><textarea id="example-draft" data-example-draft rows="3" maxlength="1200"></textarea><small>Stays in this page. Nothing is sent.</small></div><div data-window-controls hidden><label for="example-window">Try an approval or timing condition</label><select id="example-window" data-example-window><option value="allowed">Approved and within the allowed window</option><option value="closed">Outside the allowed restart window</option><option value="revoked">Approval has been withdrawn</option></select></div><div data-billing-controls hidden><label for="example-billing">How is this example work covered?</label><select id="example-billing" data-example-billing><option value="covered">Included service · $0 additional charge</option><option value="additional">Additional work · approval needed</option></select></div><label class="au-check"><input type="checkbox" data-example-approval> I have reviewed this sample next step.</label></div>
<div class="au-actions" data-recovery-controls hidden><button type="button" class="au-button" data-example-recovery="recovered">Show verified sample recovery{arrow()}</button><button type="button" class="au-button au-outline" data-example-recovery="failed">Show failed recovery</button><p class="au-note">The observation period is summarized for this illustration. No real monitoring or repair runs.</p></div>
<div class="au-actions au-demo-actions"><button type="button" class="au-button" data-workflow-next>Continue the example{arrow()}</button><button type="button" class="au-button au-outline" data-workflow-handoff>Show human handoff</button><button type="button" class="au-plain" data-workflow-back hidden>Previous step</button><button type="button" class="au-plain" data-workflow-reset>Restart example</button></div><p class="au-result" data-workflow-result></p><p class="au-sr-only" role="status" aria-live="polite" data-workflow-announcement></p></div></div>
<div class="au-readiness">{''.join(f'<p><strong>{esc(s["label"])}:</strong> {esc(s["text"])}</p>' for s in data['status'])}</div><noscript><p>The first step is shown above. Enable JavaScript to explore scenarios and decisions.</p></noscript></div></section>'''
def suite(data):
    tabs=''.join(f'<button type="button" role="tab" data-suite-tab id="suite-tab-{app["key"]}" aria-controls="suite-panel-{app["key"]}" aria-selected="{str(i==0).lower()}">{esc(app["label"])}</button>' for i,app in enumerate(data['apps']))
    panels=''
    for app in data['apps']:
        logo='assets/automation/'+LOGOS[app['key']]
        panels+=f'''<div class="au-suite-panel" data-suite-panel id="suite-panel-{app['key']}" role="tabpanel" aria-labelledby="suite-tab-{app['key']}"><div><h3>{esc(app['name'])}</h3><p class="au-suite-description">{esc(app['description'])}</p><p>{esc(app['capability'])}</p>{link('Discover '+esc(app['name']),'/' + APP_SLUGS[app['key']] + '/','au-text-link')}<p><a href="{esc(app['url'])}" target="_blank" rel="noopener noreferrer">Open app for authorized accounts (new tab)</a></p></div><div class="au-suite-detail"><div class="au-product-mark">{image(logo,app['name']+' logo','',*APP_ASSET_SIZES[APP_SLUGS[app['key']]])}</div><strong>{esc(app['status'])}</strong><p>{esc(app['note'])}</p></div></div>'''
    return f'<section class="au-section au-suite" id="apps"><div class="au-shell" data-suite><h2>The right tools. One service story.</h2><div class="au-tabs au-suite-tabs" role="tablist" aria-label="Explore the suite">{tabs}</div>{panels}<p class="au-suite-foot">Shared access through 8 West ID. Each app keeps its own permissions and responsibilities.</p></div></section>'
def calculator():return '''<section class="au-calculator" id="time-estimate"><div class="au-shell" data-calculator><div><h2>What could less admin<br>mean for your team?</h2><p>Explore your own assumptions.</p><div class="au-calculator-inputs"><label>Technicians<input type="number" min="0" max="500" step="1" value="3" inputmode="numeric" aria-describedby="estimate-note"></label><label>Hours per technician<br>each week<input type="number" min="0" max="40" step="0.5" value="4" inputmode="decimal" aria-describedby="estimate-note"></label><label>Share you could<br>streamline (%)<input type="number" min="0" max="100" step="1" value="25" inputmode="numeric" aria-describedby="estimate-note"></label></div><button type="button" class="au-plain" data-calculator-reset>Reset example inputs</button></div><div class="au-calculator-result"><output data-time-result aria-live="polite">3 hours / week</output><p>Illustrative time estimate</p><strong data-time-formula>3 × 4 × 25%</strong><small id="estimate-note">Your inputs, not measured product savings. Results depend on your workflow.</small></div></div></section>'''
def product(data,road,apps):
    trail=(SOURCE/'trail.html').read_text(encoding='utf-8')
    plans=(SOURCE/'plans.html').read_text(encoding='utf-8')
    return f'''<section class="au-hero au-product-hero"><img class="au-scene" src="/{road}" alt="" width="1915" height="821" fetchpriority="high"><div class="au-shell au-product-hero-layout"><div><h1>Run your MSP.<br>Let the busywork&nbsp;go.</h1><p class="au-lead">{esc(data['heroDescription'])}</p><div class="au-actions">{link('See plans and pricing','#pricing')}{link('Book a walkthrough','#contact','au-button au-outline-light')}{link('Try the workflow','#westy','au-text-link au-light')}</div><div class="sf-terms-line">{parts(['Per-technician plans','Unlimited computers','No technician minimum','No setup fee'])}</div><p class="au-hero-note">Westy drafts. You decide.</p></div><div class="au-preview"><div class="au-preview-frame"><strong>Illustrative workflow</strong><p>Sample device investigation</p><ol><li><span>1</span><div><strong>Detect</strong><small>A signal needs attention.</small></div></li><li><span>2</span><div><strong>Investigate</strong><small>Gather relevant context.</small></div></li><li class="au-preview-active"><span>3</span><div><strong>Review next step</strong><small>A decision stays with you.</small></div></li></ol>{link('Explore each step','#westy','au-text-link au-light')}</div>{image(WAVE,'Westy alongside an illustrative workflow','au-preview-mascot',eager=True)}</div></div></section>
{workflow(data)}{suite(data)}{plans}{app_directory(apps)}{calculator()}
<section class="au-proof au-section" id="proof"><div class="au-shell"><div><h2>Built by the MSP that uses it.</h2><p>8 West IT is the managed service provider behind 8 West IT 365. We use the live tools in our own operation.</p><p>Our own managed service business goes first. We verify each customer connection before calling it ready for that workflow.</p><p><strong>Frank Gonzalez</strong> · Founder, 8 West IT</p></div><div><p class="product-name" aria-label="8 West IT 365">8 West IT <span>365</span></p><p class="wy-tagline">Work where life takes you.</p><p>For MSPs and IT support businesses worldwide.</p></div></div></section>
<section class="au-section au-faq" id="answers"><div class="au-shell"><div><h2>Questions before you start?</h2><p>See how the suite fits your team, then choose a plan.</p><div class="au-actions">{link('Book a walkthrough','#contact')}{link('View current pricing','#pricing','au-text-link')}</div></div><div>{faqs_html(data['faqs'])}</div></div></section>{contact(True)}
{trail}'''
HOME_PACKAGES_HEADING='<div class="trial-heading"><p class="signup-eyebrow">One less thing to worry about</p><h2 id="packages-title">Computer care for work.<br>And for the people at home.</h2><p>Westy AI computer care and licensed Windows protection, with a plan that fits your business or household.</p></div>'
def customer_template(name,page='start'):
    """Fill a customer-flow template. page is 'home', 'start' (/start-here/ and the plan pages) or 'pricing'."""
    body=(SOURCE/name).read_text(encoding='utf-8')
    for token,template in [('PACKAGES','customer-packages.html'),('FAQ','customer-faq.html'),('STEPS','customer-steps.html')]:
        body=body.replace('@@'+token+'@@',(SOURCE/template).read_text(encoding='utf-8').strip())
    values={'PICKS_HERO':picks('hero'),'TERMS_LINE':TERMS_LINE,'IDLINE':IDLINE,'BAND':band(),
      'NEXT_BUSINESS':next_steps('business'),'NEXT_FAMILY':next_steps('family'),
      'PACKAGES_ID':'customer-plans' if page=='pricing' else 'packages',
      'PACKAGES_HEADING':HOME_PACKAGES_HEADING if page=='home' else '<h2 class="au-sr-only" id="packages-title">Choose your plan</h2>'}
    for token,value in values.items():body=body.replace('@@'+token+'@@',value)
    # ID-owned Release 2 contract, 2026-10-13. Family/trial publication is held
    # until these exact selections are implemented and verified in ID.
    # Query values select a plan only; ID owns price, dates, payment and access.
    entries={
        'BUSINESS_URL':'https://id.8westit.com/customer-signup.php?offer=small_business_essentials&offer_version=1&seats=3',
        'FAMILY2_URL':'https://id.8westit.com/customer-signup.php?offer=home_family_care_2&offer_version=1&extra_pcs=0',
        'FAMILY5_URL':'https://id.8westit.com/customer-signup.php?offer=home_family_care_5&offer_version=1&extra_pcs=0',
    }
    for token,destination in entries.items():body=body.replace('@@'+token+'@@',esc(destination))
    return body.replace('@@ARROW@@',arrow())

def signup_page(template, route, title, description):
    body=customer_template(template)
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | 8 West IT</title><meta name="description" content="{esc(description)}"><link rel="canonical" href="{BASE}{route}">
<meta property="og:title" content="{esc(title)} | 8 West IT"><meta property="og:description" content="{esc(description)}"><meta property="og:type" content="website"><meta property="og:url" content="{BASE}{route}">
<link rel="icon" href="/assets/brand/corporate/8westit-square-20260907.png"><link rel="stylesheet" href="/styles.css"><link rel="stylesheet" href="{url('automation.css')}"><link rel="stylesheet" href="{url('signup.css')}"></head>
<body class="automation-site signup-page">{SKIP}{site_header(route)}<main id="main" tabindex="-1">{body}</main>{site_footer(route)}
<script src="{url('script.js')}" defer></script><script src="/analytics.js" defer></script></body></html>
'''

def stale_blog():
    chrome=(FRAME_HEAD,site_header('blog'),site_footer('blog'))
    return [p for pattern in BLOG_PAGES for p in sorted(ROOT.glob(pattern)) if not all(part in p.read_text(encoding='utf-8') for part in chrome)]
def build():
    check_font()
    data=json.loads((SOURCE/'content.json').read_text(encoding='utf-8'))
    apps=json.loads((SOURCE/'app-pages.json').read_text(encoding='utf-8'))
    outputs={'automation-data.js':'/* Reviewed public sample content; no live customer data. */\nwindow.EightWestDemoData = '+js({'scenarios':data['scenarios']})+';\n'}
    GENERATED_BYTES['automation-data.js']=outputs['automation-data.js'].encode('utf-8')
    road=next((ROOT/'assets/automation').glob('coastal-road-*.webp')).relative_to(ROOT).as_posix()
    outputs['index.html']=shell(home(data,road),False,data,f'<link rel="stylesheet" href="{url("plenipo.css")}"><link rel="stylesheet" href="{url("signup.css")}">')
    outputs['8-west-it-365/index.html']=shell(product(data,road,apps),True,data)
    # Overwrite the old public page even on deployments seeded from a prior release.
    # Historical Central templates/assets remain internal source history.
    outputs['central/index.html']=(SOURCE/'retired-page.html').read_text(encoding='utf-8')
    outputs['plenipo/index.html']=plenipo_template('plenipo-page.html')
    for slug,app in apps.items():outputs[slug+'/index.html']=app_page(slug,app,apps)
    outputs['start-here/index.html']=signup_page('free-trial.html','/start-here/','Free Trial for Small Businesses & Families','Compare Small Business Essentials and FamilyCare. Seven free days, payment method at signup, first billing on day 8 unless canceled.')
    outputs['business-signup/index.html']=signup_page('business-trial.html','/business-signup/','Small Business Essentials Free Trial','AI computer care and licensed Windows protection. $29 per paid employee per month, minimum 3. Seven free days; payment method required.')
    outputs['family-signup/index.html']=signup_page('family-signup.html','/family-signup/','FamilyCare Free Trial','AI computer care and licensed Windows protection for your family. $39/month for 2 PCs or $69 for 5; extra PCs $15/month. Seven free days; payment method required.')
    pricing=(SOURCE/'pricing-page.html').read_text(encoding='utf-8')
    def refresh_schema(match):
        schema=json.loads(match[1])
        if schema.get('@type')=='SoftwareApplication':schema=software()
        elif schema.get('@type')=='FAQPage':schema=faq_schema(data['faqs'])
        return '<script type="application/ld+json">'+js(schema)+'</script>'
    pricing=rsub(r'<script type="application/ld\+json">(.*?)</script>',refresh_schema,pricing,2,flags=re.S)
    pricing=rsub(r'(<div class="wy-shell wy-faq-shell">\s*<h2>.*?</h2>).*?(</div>\s*</section>)',lambda m:m[1]+faqs_html(data['faqs'])+m[2],pricing,1,flags=re.S)
    pricing=patch(pricing,'@@SITE_HEADER@@',site_header('/pricing.html'))
    pricing=patch(pricing,'@@SITE_FOOTER@@',site_footer('/pricing.html'))
    pricing=patch(pricing,'</head>',f'<link rel="stylesheet" href="{url("automation.css")}"><link rel="stylesheet" href="{url("signup.css")}"></head>')
    pricing=patch(pricing,'<main id="main">','<main id="main" tabindex="-1"><div class="automation-site">'+customer_template('pricing-customer.html','pricing')+'</div>')
    pricing=rsub(r'<title>.*?</title>','<title>Small Business, FamilyCare & MSP Pricing | 8 West IT</title>',pricing,1)
    pricing=rsub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*',r'\g<1>Compare Small Business Essentials from $87/month, FamilyCare from $39/month, and separate MSP plans. Customer plans include seven free days with a payment method at signup.',pricing,2)
    pricing=rsub(r'(<meta property="og:title" content=")[^"]*',r'\g<1>Small Business, FamilyCare & MSP Pricing | 8 West IT',pricing,1)
    outputs['pricing.html']=pricing
    # Hand-written pages stay hand-written; only their sf: regions are generated.
    for name,route in FRAME_PAGES.items():
        page=splice((ROOT/name).read_text(encoding='utf-8'),'head',FRAME_HEAD,name)
        page=splice(page,'header',site_header(route),name)
        if name=='services.html':page=splice(page,'paths',services_paths(),name)
        outputs[name]=splice(page,'footer',site_footer(route),name)
    # The blog tool reads these partials (tools/ never ships).
    outputs['tools/site-frame/head.html']=FRAME_HEAD+'\n'
    outputs['tools/site-frame/header.html']=site_header('blog')+'\n'
    outputs['tools/site-frame/footer.html']=site_footer('blog')+'\n'
    for name,html in outputs.items():
        if name.endswith('.html'):outputs[name]=finalize(name,html)
    return outputs
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    outputs=build()
    changed=[p for p,s in outputs.items() if not (ROOT/p).exists() or (ROOT/p).read_text(encoding='utf-8')!=s]
    if args.check:
        if changed:raise SystemExit('Generated automation files are stale: '+', '.join(changed))
        stale=stale_blog()
        if stale:raise SystemExit('blog chrome is stale: run the blog tool ('+', '.join(p.relative_to(ROOT).as_posix() for p in stale)+')')
        print('Automation pages and demo data are current.');return
    for name,source in outputs.items():
        (ROOT/name).parent.mkdir(parents=True,exist_ok=True)
        (ROOT/name).write_text(source,encoding='utf-8',newline='\n')
    print(f'Built {sum(n.endswith(".html") for n in outputs)} pages and partials, and the local demo data.')
    if stale_blog():print('blog chrome is stale: run the blog tool')
if __name__=='__main__':main()
