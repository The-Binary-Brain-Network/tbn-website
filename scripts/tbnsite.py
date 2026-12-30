"""
Shared page shell: head links, header, footer and page().

Generated pages (home, guides, pricing, download, legal, landing) go through
page(). Hand-written pages keep their own middle, and scripts/apply_shell.py
puts this same header, footer and stylesheet round them. One stylesheet:
assets/site.css, the Binary Brain skin from TBBN Brand Book 2.0.
"""
import json, html, hashlib, os

SITE = 'https://tbn.tbbn.in'
GTM = 'GTM-TFBHC2VR'
PHONE_DISPLAY = '+91 8369446985'
PHONE_TEL = '+918369446985'
WA = '918369446985'
EMAIL = 'tech@tbbn.in'

DL = {
    'folio_win':   'https://github.com/The-Binary-Brain-Network/folio-releases/releases/latest/download/Folio-Setup.exe',
    'folio_linux': 'https://github.com/The-Binary-Brain-Network/folio-releases/releases/latest/download/Folio-Linux.AppImage',
    'pass_win':    'https://github.com/The-Binary-Brain-Network/pass-releases/releases/latest/download/Pass-Setup.exe',
    'pass_deb':    'https://github.com/The-Binary-Brain-Network/pass-releases/releases/latest/download/Pass-amd64.deb',
    'pass_appimg': 'https://github.com/The-Binary-Brain-Network/pass-releases/releases/latest/download/Pass-x86_64.AppImage',
    'pass_apk':    'https://github.com/The-Binary-Brain-Network/pass-releases/releases/latest/download/Pass.apk',
    'slate_win':   'https://github.com/The-Binary-Brain-Network/slate-releases/releases/latest/download/Slate-Setup.exe',
    'slate_deb':   'https://github.com/The-Binary-Brain-Network/slate-releases/releases/latest/download/Slate-Linux.deb',
    'slate_appimg':'https://github.com/The-Binary-Brain-Network/slate-releases/releases/latest/download/Slate-Linux.AppImage',
    'slate_apk':   'https://github.com/The-Binary-Brain-Network/slate-releases/releases/latest/download/slate.apk',
}

STORE = {
    'pass_ms':  'https://apps.microsoft.com/detail/9PFW7Z1NQVXX',
    'pass_gp':  'https://play.google.com/store/apps/details?id=in.tbbn.pass',
    'folio_ms': 'https://apps.microsoft.com/detail/9PKSZ0CXLFZG',
    'folio_gp': 'https://play.google.com/store/apps/details?id=in.tbbn.folio',
    'slate_ms': 'https://apps.microsoft.com/detail/9P1BJT3089XC',
    'slate_gp': 'https://play.google.com/store/apps/details?id=in.tbbn.slate',
}

def store_badges(product):
    """Official store badges, only for apps that are public in that store."""
    name = product.capitalize()
    out = ''
    if product + '_ms' in STORE:
        out += ('<a href="%s" target="_blank" rel="noopener"><img class="store-badges__ms" src="/assets/badges/microsoft-store.svg" '
                'width="161" height="44" alt="Download %s from the Microsoft Store"></a>' % (STORE[product + '_ms'], name))
    if product + '_gp' in STORE:
        out += ('<a href="%s" target="_blank" rel="noopener"><img class="store-badges__gp" src="/assets/badges/google-play.png" '
                'width="170" height="66" alt="Get %s on Google Play"></a>' % (STORE[product + '_gp'], name))
    return '<div class="store-badges">%s</div>' % out if out else ''

STORE_LEGAL = '<p class="store-legal">Google Play and the Google Play logo are trademarks of Google LLC. Microsoft and Microsoft Store are trademarks of the Microsoft group of companies.</p>'

WA_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2 22l5.25-1.38a9.9 9.9 0 0 0 4.79 1.22h.01c5.46 0 9.91-4.45 9.91-9.91S17.5 2 12.04 2Z"/></svg>'
WIN_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5.5 10 4v7H3zM11 3.8 21 2.5V11H11zM3 12h7v7L3 17.5zM11 12h10v8.5L11 19z"/></svg>'
DL_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12m0 0-4-4m4 4 4-4M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/></svg>'

CONSENT = ('<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}'
           '(function(){var c=null;try{c=localStorage.getItem("tbn-consent")}catch(e){}'
           'var g=c==="granted"?"granted":"denied";gtag("consent","default",{ad_storage:g,ad_user_data:g,'
           'ad_personalization:g,analytics_storage:g,functionality_storage:"granted",security_storage:"granted",'
           'wait_for_update:500});gtag("set","ads_data_redaction",true);gtag("set","url_passthrough",true);})();</script>')
GTM_HEAD = ("<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});"
            "var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;"
            "j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})"
            "(window,document,'script','dataLayer','%s');</script>" % GTM)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def asset(path):
    """Asset address with a short content hash, so browsers fetch a changed file at once."""
    with open(os.path.join(ROOT, path.lstrip('/')), 'rb') as f:
        return path + '?v=' + hashlib.md5(f.read().replace(b'\r\n', b'\n')).hexdigest()[:8]

FONTS = 'https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Poppins:wght@400;500&family=Space+Grotesk:wght@500;700&display=swap'
HEAD_LINKS = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="%s" rel="stylesheet">
<link rel="stylesheet" href="%s">""" % (FONTS, asset('/assets/site.css'))

PRODUCTS = ('folio', 'pass', 'slate')
LANDING_PRODUCT = {'/restaurant-billing-software-free-download/': 'pass', '/hotel-billing-software-free-download/': 'folio',
                   '/hotel-management-software-free-download/': 'slate'}

def product_of(path):
    """The one product a page is about, or '' for pages that hold all three."""
    first = path.strip('/').split('/')[0]
    return first if first in PRODUCTS else LANDING_PRODUCT.get(path, '')

NAV = [('/folio/', 'Folio', '/folio-icon.svg'), ('/pass/', 'Pass', '/pass-icon.svg'), ('/slate/', 'Slate', '/slate-icon.svg'),
       ('/pricing/', 'Pricing', ''), ('/blog/', 'Guides', ''), ('/news/', 'News', ''), ('/download/', 'Download', '')]

def header_html(path, wa):
    links = ''
    for url, name, icon in NAV:
        here = ' aria-current="page"' if path.startswith(url) else ''
        img = '<img src="%s" alt="" width="20" height="20">' % icon if icon else ''
        links += '<li><a href="%s"%s>%s%s</a></li>' % (url, here, img, name)
    return """<a class="skip" href="#main">Skip to content</a>
<header class="nav"><div class="container nav__inner">
  <a href="/" class="nav__brand" aria-label="Binary Brain, home"><img src="/assets/brand/bbn-lockup-color.svg" alt="Binary Brain" width="160" height="38"></a>
  <nav aria-label="Main"><ul class="nav__links">%s</ul></nav>
  <div class="nav__right"><a href="tel:%s" class="nav__phone">%s</a><a href="%s" target="_blank" rel="noopener" class="nav__cta">%sWhatsApp us</a></div>
</div></header>""" % (links, PHONE_TEL, PHONE_DISPLAY, wa, WA_ICON)

FOOTER_COLS = [
    ('Products', [('/folio/', 'Folio, hotel food billing'), ('/pass/', 'Pass, restaurant billing'), ('/slate/', 'Slate, hotel management'),
                  ('/custom-software/', 'Custom software'), ('/pricing/', 'Pricing'), ('/download/', 'Download')]),
    ('Learn', [('/news/', 'Weekly tech and security news'), ('/blog/', 'All guides'), ('/blog/#hotels', 'Running a hotel'), ('/blog/#restaurants', 'Running a restaurant'),
               ('/glossary/', 'Glossary'), ('/tools/', 'Free tools'), ('/compare/', 'Comparisons')]),
    ('Company', [('/about/', 'About'), ('/careers/', 'Careers'), ('/privacy/', 'Privacy'), ('/terms/', 'Terms'),
                 ('https://tbbn.in', 'The Big Brand Network')]),
]

def footer_html():
    cols = ''
    for title, links in FOOTER_COLS:
        cols += '<div><h2>%s</h2><ul>%s</ul></div>' % (title, ''.join('<li><a href="%s"%s>%s</a></li>' % (
            u, ' target="_blank" rel="noopener"' if u.startswith('http') else '', n) for u, n in links))
    cols += ('<div><h2>Get help</h2><ul><li><a href="tel:%s">%s</a></li><li><a href="mailto:%s">%s</a></li>'
             '<li><a href="%s" target="_blank" rel="noopener">WhatsApp</a></li><li>Every day, 10 am to 7 pm</li></ul></div>'
             % (PHONE_TEL, PHONE_DISPLAY, EMAIL, EMAIL, wa_link("Hi, I'd like to know more about your software.")))
    apps = ''.join('<div class="footer__app"><b><img src="/%s-icon.svg" alt="" width="26" height="26" loading="lazy">%s</b>'
                   '<a href="%s" target="_blank" rel="noopener">Microsoft Store<span hidden> %s</span></a><a href="%s" target="_blank" rel="noopener">Google Play<span hidden> %s</span></a></div>'
                   % (k, k.capitalize(), STORE[k + '_ms'], k, STORE[k + '_gp'], k) for k in PRODUCTS)
    return """<footer class="footer"><div class="container">
  <div class="footer__grid"><div class="footer__brand"><img src="/assets/brand/bbn-lockup-white.svg" alt="Binary Brain" width="190" height="45" loading="lazy"><p>Software that keeps work moving, for hotels and restaurants in India.</p></div>%s</div>
  <div class="footer__apps">%s</div>
  <div class="footer__base"><div class="footer__parent"><a href="https://tbbn.in" target="_blank" rel="noopener"><img src="/assets/brand/tbbn-logo-white.svg" alt="The Big Brand Network" width="120" height="50" loading="lazy"></a><span>A company by The Big Brand Network</span></div>
  <span>© 2026 The Big Brand Network. Trade mark No. 5914203. Udyam UDYAM-MH-18-0252031.</span></div>
</div></footer>
<script src="%s" defer></script>""" % (cols, apps, asset('/assets/tbn.js'))

def esc(s):
    return html.escape(s, quote=True)

def wa_link(text):
    from urllib.parse import quote
    return 'https://wa.me/%s?text=%s' % (WA, quote(text, safe=''))

def jsonld(obj):
    return '<script type="application/ld+json">\n%s\n</script>' % json.dumps(obj, ensure_ascii=False, indent=1)

def breadcrumb_ld(crumbs):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList',
            'itemListElement': [{'@type': 'ListItem', 'position': n + 1, 'name': name, 'item': SITE + url}
                                for n, (name, url) in enumerate(crumbs)]}

def faq_ld(faqs):
    import re
    strip = lambda s: re.sub(r'<[^>]+>', '', s)
    return {'@context': 'https://schema.org', '@type': 'FAQPage',
            'mainEntity': [{'@type': 'Question', 'name': strip(q),
                            'acceptedAnswer': {'@type': 'Answer', 'text': strip(a)}} for q, a in faqs]}

def faq_html(faqs):
    return '<div class="faq-list">\n' + '\n'.join(
        '<details class="faq-item"><summary>%s</summary><div class="faq-item__body">%s</div></details>' % (q, a)
        for q, a in faqs) + '\n</div>'

# WhatsApp and Facebook only show PNG or JPG share pictures, and want the size stated.
OG_ALT = {
    '/og-tbn.png': 'Binary Brain: hotel and restaurant software for India',
    '/og-folio.png': 'Folio, room-service ordering and billing for hotels',
    '/og-pass.png': 'Pass, restaurant billing and management software for Windows, Linux and Android',
    '/og-slate.png': 'Slate, hotel management software for Windows, Linux and Android',
}
OG_EXTRA = {img: ''.join('\n<meta property="og:image:%s" content="%s">' % kv for kv in (
    ('type', 'image/png'), ('width', '1200'), ('height', '630'), ('alt', alt))) for img, alt in OG_ALT.items()}

# Pages about one product carry that product's icon in the browser tab.
PAGE_ICONS = {'/pass/terms/': '/pass-icon.svg', '/restaurant-billing-software-free-download/': '/pass-icon.svg',
              '/hotel-billing-software-free-download/': '/folio-icon.svg', '/hotel-management-software-free-download/': '/slate-icon.svg'}

def page(*, path, title, description, body, crumbs, schema=(), section_label='',
         og_image='/og-tbn.png', og_type='website', wa_text=None, cta_label='WhatsApp',
         extra_css=(), robots='index, follow, max-snippet:-1, max-image-preview:large',
         nav_links=None, final_cta=True):
    url = SITE + path
    wa = wa_link(wa_text or "Hi, I'd like to know more about your software.")
    product = product_of(path)
    schema_html = '\n'.join(jsonld(s) for s in list(schema) + ([breadcrumb_ld(crumbs)] if len(crumbs) > 1 else []))
    crumb = ''
    if len(crumbs) > 1:
        crumb = '<div class="container"><nav class="breadcrumb" aria-label="Breadcrumb">%s / <span>%s</span></nav></div>\n' % (
            ' / '.join('<a href="%s">%s</a>' % (u, esc(n if n != 'The Binary Brain Network' else 'Home')) for n, u in crumbs[:-1]), esc(crumbs[-1][0]))
    cta = ''
    if final_cta:
        cta = """<section class="cta"><div class="container">
  <h2 class="cta__title">Try it on your own property, free for 15 days.</h2>
  <p class="cta__sub">The trial is the complete software and asks for no card. When you buy, we install it and train your staff.</p>
  <div class="cta__actions">
    <a href="/download/" class="btn btn--primary">%s Download a free trial</a>
    <a href="%s" target="_blank" rel="noopener" class="btn btn--whatsapp">%s Ask on WhatsApp</a>
  </div>
  <div class="cta__contact"><a href="tel:%s">%s</a><a href="mailto:%s">%s</a></div>
</div></section>
""" % (DL_ICON, wa, WA_ICON, PHONE_TEL, PHONE_DISPLAY, EMAIL, EMAIL)
    return """<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="UTF-8">
{consent}
{gtm}
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="en_IN">
<meta property="og:site_name" content="Binary Brain">
<meta property="og:image" content="{site}{og_image}">{og_extra}
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#FFFFFF">
<!-- generated -->
<link rel="icon" type="image/svg+xml" href="{icon}">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="Binary Brain guides" href="/blog/feed.xml">
<link rel="alternate" type="application/rss+xml" title="Binary Brain weekly briefing" href="/news/feed.xml">
{schema}
{links}
</head>
<body{cls}>
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={gtm_id}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
{header}
{crumb}<main id="main">
{body}
</main>
{cta}{footer}
</body>
</html>
""".format(consent=CONSENT, gtm=GTM_HEAD, title=esc(title), desc=esc(description), robots=robots, icon=PAGE_ICONS.get(path, '/favicon.svg'),
           url=url, og_type=og_type, site=SITE, og_image=og_image, og_extra=OG_EXTRA.get(og_image, ''), schema=schema_html,
           links=HEAD_LINKS, cls=' class="p-%s"' % product if product else '', gtm_id=GTM, header=header_html(path, wa),
           crumb=crumb, body=body, cta=cta, footer=footer_html())
