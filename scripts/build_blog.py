"""
Builds blog posts from content/blog/*.html, plus /blog/index.html and
/blog/feed.xml.

Each content file starts with a JSON block inside an HTML comment:

  <!--meta
  {"title": "...", "h1": "...", "description": "...", "category": "Restaurants",
   "product": "pass", "date": "2026-10-19", "read": 9, "lede": "...",
   "answer": "...", "faqs": [["Q", "A"], ...], "related": ["slug", ...]}
  -->
  <h2>...</h2> ...body HTML...

Run:  python scripts/build_blog.py
"""
import os, re, sys, json, glob, datetime, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tbnsite import page, store_badges, faq_html, faq_ld, wa_link, DL_ICON, WA_ICON, SITE, esc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'content', 'blog')

# Hand-built posts that predate the generator. Listed so the index, feed
# and related-post links include them.
LEGACY = [
    dict(slug='gst-for-restaurants-india-explained', title='GST for Restaurants in India, Explained', category='Restaurants',
         description='Composite vs regular scheme, when 5% applies and when 18% does, and what a GST-compliant restaurant bill must show.', date='2026-06-20', read=8, product='pass'),
    dict(slug='restaurant-billing-software-cost-india', title='What Restaurant Billing Software Really Costs in India', category='Restaurants',
         description='Licence vs subscription, the add-ons that inflate the headline price, and a five-year way to compare quotes.', date='2026-06-24', read=8, product='pass'),
    dict(slug='hotel-room-service-billing-setup-guide', title='Room-Service Billing for Small Hotels: A Practical Setup Guide', category='Hotels',
         description='Why most hotel PMS have no room-service module, and the five components of a setup that works.', date='2026-06-28', read=7, product='folio'),
]

# Each post shares the picture of the product it is about.
OG_BY_PRODUCT = {'folio': '/og-folio.png', 'pass': '/og-pass.png', 'slate': '/og-slate.png'}

# Guides are grouped by subject on /blog/ and the home page. Each post belongs to one.
TOPICS = [
    ('front-desk', 'Front desk and guests', 'Check-in, guest records, bookings and the daily close.'),
    ('hotel-money', 'Hotel rates, GST and accounts', 'What to charge, what tax to add and how to read the numbers.'),
    ('hotel-food', 'Hotel food and housekeeping', 'Room service, breakfast, linen and clean rooms.'),
    ('counter', 'Restaurant billing and cash', 'Fast bills, UPI, printers and a drawer that matches.'),
    ('kitchen', 'Kitchen, menu and food cost', 'Kitchen tickets, recipes, pricing and waste.'),
    ('restaurant-money', 'Restaurant GST, licences and staff', 'Starting up, staying legal and paying people.'),
    ('hotel-software', 'Choosing hotel software', 'Prices, comparisons and what to ask before you buy.'),
    ('restaurant-software', 'Choosing restaurant software', 'Prices, comparisons and set-up guides.'),
]
TOPIC_OF = {}
for _t, _slugs in {
    'front-desk': 'c-form-form-iii-foreign-guests-hotels-guide hotel-guest-id-proof-collection-storage night-audit-explained-small-hotels group-bookings-master-folio hourly-hotel-stays-pricing-billing',
    'hotel-money': 'gst-on-hotel-rooms-2026 hotel-room-rates-extra-person-child-charges hotel-corporate-credit-bills-dues-ageing gstr-1-tally-export-hotels',
    'hotel-food': 'hotel-room-service-billing-setup-guide hotel-without-kitchen-partner-restaurant-food room-service-billing-without-pms-module hotel-housekeeping-room-status-workflow',
    'counter': 'day-close-cash-reconciliation-guide fast-restaurant-billing-item-codes-keyboard upi-qr-auto-confirmation-restaurants customer-credit-khata-restaurants restaurant-own-delivery-riders-cash-on-delivery thermal-printer-troubleshooting-restaurants 58mm-vs-80mm-thermal-printer',
    'kitchen': 'recipe-costing-food-cost-percentage kot-kitchen-station-routing-guide kitchen-display-system-vs-printed-kot restaurant-complimentary-nc-kot-discount-control',
    'restaurant-money': 'gst-for-restaurants-india-explained composition-scheme-bill-of-supply-restaurants multi-outlet-restaurant-gstin-bill-series restaurant-staff-attendance-payroll',
    'hotel-software': 'best-hotel-management-software-small-hotels-india per-room-vs-flat-hotel-software-pricing do-small-hotels-need-channel-manager ezee-hotelogix-alternatives-small-hotels guest-house-software-essentials hotel-software-data-backup-guide',
    'restaurant-software': 'best-restaurant-billing-software-india-2026 restaurant-billing-software-cost-india petpooja-alternatives-small-restaurants android-restaurant-billing-app-phone-bluetooth-printer cafe-pos-setup-checklist offline-vs-cloud-pos-restaurants-india restaurant-pos-ubuntu-linux custom-vs-off-the-shelf-hospitality-software offline-first-software-indian-hospitality',
}.items():
    for _s in _slugs.split(): TOPIC_OF[_s] = _t
TOPIC_NAME = {k: n for k, n, _ in TOPICS}

def slugify(text):
    return re.sub(r'[^a-z0-9]+', '-', re.sub(r'<[^>]+>|&[a-z#0-9]+;', ' ', text).lower()).strip('-')[:60]

def with_toc(body):
    """Give every h2 an id and list them, so readers and search can jump to one answer."""
    heads = []
    def mark(m):
        i = slugify(m.group(1)); heads.append((i, re.sub(r'<[^>]+>', '', m.group(1))))
        return '<h2 id="%s">%s</h2>' % (i, m.group(1))
    body = re.sub(r'<h2>(.*?)</h2>', mark, body, flags=re.S)
    if len(heads) < 4: return body
    return ('<nav class="toc" aria-label="On this page"><div class="toc__title">On this page</div><ol>%s</ol></nav>\n'
            % ''.join('<li><a href="#%s">%s</a></li>' % h for h in heads)) + body

PRODUCT_CTA = {
    'folio': ('Folio', 'Room tabs, kitchen tickets and one GST bill at checkout, beside the hotel software you already use. ₹6,500 a year.'),
    'pass':  ('Pass', 'Billing, kitchen tickets, stock, staff and reports for restaurants. Works without internet. ₹7,500 per billing computer a year.'),
    'slate': ('Slate', 'Bookings, rooms, guest folios, GST invoices and housekeeping. ₹1,800 per property a month plus GST, whatever the number of rooms.'),
}

def load_posts():
    posts = []
    for path in sorted(glob.glob(os.path.join(SRC, '*.html'))):
        raw = open(path, encoding='utf-8').read()
        m = re.match(r'\s*<!--meta\s*(\{.*?\})\s*-->\s*(.*)', raw, re.S)
        if not m:
            raise SystemExit('missing meta block: ' + path)
        meta = json.loads(m.group(1))
        meta['slug'] = os.path.splitext(os.path.basename(path))[0]
        meta['body'] = m.group(2).strip()
        text = meta['body'] + ' ' + meta.get('answer', '') + ' ' + ' '.join(q + ' ' + a for q, a in meta.get('faqs', []))
        words = len(re.sub(r'<[^>]+>', ' ', text).split())
        meta['words'] = words
        meta.setdefault('read', max(4, round(words / 220)))
        posts.append(meta)
    return posts

def human(d):
    return datetime.date.fromisoformat(d).strftime('%d %b %Y')

def cta_block(product):
    if product not in PRODUCT_CTA:
        return ''
    name, desc = PRODUCT_CTA[product]
    return '''<aside class="related-cta">
  <div><div class="related-cta__label"><img src="/%s-icon.svg" alt="" width="28" height="28" loading="lazy">We make this app</div>
  <div class="related-cta__title">%s</div><div class="related-cta__desc">%s</div>%s</div>
  <div class="related-cta__actions"><a href="/download/#%s" class="btn btn--primary">Try it free for 15 days</a><a href="/%s/" class="btn btn--ghost">See %s</a></div>
</aside>''' % (product, name, desc, store_badges(product), product, product, name)

def sources_html(p):
    """Official pages a guide relies on, so a reader can check them."""
    if not p.get('sources'): return ''
    return '\n<h2 id="sources">Sources</h2>\n<ul class="sources">%s</ul>' % ''.join(
        '<li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (u, esc(n)) for n, u in p['sources'])

def build_post(p, by_slug):
    # Hand-picked guides first, then the next ones in the same topic, going
    # round in a circle so that every guide gets links from others.
    rel = [by_slug[s] for s in p.get('related', []) if s in by_slug][:4]
    same = [q for q in by_slug.values() if q['topic'] == p['topic']]
    at = same.index(by_slug[p['slug']])
    rel += [q for q in same[at + 1:] + same[:at] if q not in rel][:6 - len(rel)]
    rel_html = ''.join('<a class="related-item" href="/blog/%s/"><div class="related-item__cat">%s</div><div class="related-item__title">%s</div></a>'
                       % (r['slug'], esc(TOPIC_NAME[r['topic']]), esc(r['title'])) for r in rel)
    faqs = [tuple(x) for x in p.get('faqs', [])]
    url = '/blog/%s/' % p['slug']
    body = '''<article>
  <header class="article-head"><div class="container container--narrow">
    <div class="article-meta"><a href="/blog/#{topic}">{cat}</a><span>Updated {upd}</span><span>{read} min read</span></div>
    <h1 class="article-title">{h1}</h1>
    <p class="article-lede">{lede}</p>
  </div></header>
  <div class="article-body"><div class="container container--narrow">
    <div class="answer"><div class="answer__label">Short answer</div><p>{answer}</p></div>
{body}
{cta}
    {faq}
    <div class="author-box"><strong>Written by Binary Brain</strong>, Mumbai. We make Folio, Pass and Slate for hotels and restaurants, so we say so when our own apps come up. Last checked {upd}. This is general information; for your own tax or licence case, ask your CA or the authority.</div>
  </div></div>
</article>
<section class="related-posts"><div class="container container--narrow">
  <div class="related-posts__head">Keep reading</div>
  <div class="related-list">{rel}</div>
</div></section>'''.format(topic=p['topic'], cat=esc(TOPIC_NAME[p['topic']]), read=p['read'],
        h1=p.get('h1', esc(p['title'])), lede=p['lede'], answer=p['answer'], body=with_toc(p['body']) + sources_html(p),
        cta=cta_block(p.get('product', 'all')),
        faq=('<div class="post-faq"><h2>Common questions</h2>%s</div>' % faq_html(faqs)) if faqs else '',
        upd=datetime.date.fromisoformat(p.get('modified', p['date'])).strftime('%d %B %Y'), rel=rel_html)
    article_ld = {
        '@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': p['title'][:110],
        'description': p['description'], 'datePublished': p['date'], 'dateModified': p.get('modified', p['date']),
        'inLanguage': 'en-IN', 'wordCount': p['words'], 'articleSection': p['category'],
        'keywords': ', '.join(p.get('keywords', [])),
        'author': {'@type': 'Organization', '@id': SITE + '/#organization', 'name': 'Binary Brain', 'url': SITE + '/about/'},
        'publisher': {'@id': SITE + '/#organization'},
        'mainEntityOfPage': SITE + url, 'image': SITE + p.get('image', OG_BY_PRODUCT.get(p.get('product'), '/og-tbn.png')),
        'isPartOf': {'@type': 'Blog', '@id': SITE + '/blog/#blog'}, 'about': TOPIC_NAME[p['topic']],
        **({'citation': [u for _, u in p['sources']]} if p.get('sources') else {}),
        'speakable': {'@type': 'SpeakableSpecification', 'cssSelector': ['.article-title', '.answer']},
    }
    schema = [article_ld] + ([faq_ld(faqs)] if faqs else [])
    wa = {'folio': "Hi, I read your article and I'd like to know more about Folio.",
          'pass': "Hi, I read your article and I'd like to know more about Pass.",
          'slate': "Hi, I read your article and I'd like to know more about Slate.",
          'custom': "Hi, I read your article and I'd like to discuss a custom software project."}.get(p.get('product'), "Hi, I read your article on tbn.tbbn.in.")
    out = page(path=url, title=p['title'] + ' | Binary Brain', description=p['description'], body=body,
               crumbs=[('The Binary Brain Network', '/'), ('Guides', '/blog/'), (p.get('crumb', p['title']), url)],
               schema=schema, section_label='Blog', og_type='article', og_image=p.get('image', OG_BY_PRODUCT.get(p.get('product'), '/og-tbn.png')),
               wa_text=wa)
    out = out.replace('<meta property="og:type" content="article">',
                      '<meta property="og:type" content="article">\n<meta property="article:published_time" content="%s">\n<meta property="article:section" content="%s">' % (p['date'], esc(p['category'])))
    dest = os.path.join(ROOT, 'blog', p['slug'], 'index.html')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w', encoding='utf-8', newline='\n').write(out)

def build_index(allposts):
    sections, jump = '', ''
    for side, label in (('hotels', 'Running a hotel'), ('restaurants', 'Running a restaurant')):
        keys = [t for t in TOPICS if (t[0] in ('front-desk', 'hotel-money', 'hotel-food', 'hotel-software')) == (side == 'hotels')]
        sections += '<div id="%s"></div>' % side
        for key, name, intro in keys:
            mine = [p for p in allposts if p['topic'] == key]
            jump += '<a class="btn btn--ghost" href="#%s">%s</a>' % (key, name)
            sections += '<section class="topic" id="%s"><h2>%s</h2><p>%s</p><div class="post-grid">%s</div></section>' % (key, name, intro, ''.join(
                '<a class="post-card" href="/blog/%s/"><h3 class="post-card__title">%s</h3><p class="post-card__desc">%s</p><div class="post-card__meta">%s min read</div></a>'
                % (p['slug'], esc(p['title']), esc(p['description']), p['read']) for p in mine))
    n = len(allposts)
    body = '''<section class="hero" style="padding-bottom:40px"><div class="container">
  <h1 class="hero__title">Guides for running a hotel or restaurant in India</h1>
  <p class="hero__lede">%d free guides on GST, licences, pricing, food cost, front desk, kitchen and staff. Each one starts with the short answer.</p>
  <div class="blog-search"><label class="calc-input__field-label" for="q">Find a guide</label><input id="q" type="search" placeholder="Try GST, C-Form or food cost" autocomplete="off"></div>
  <p class="updated" id="q-count" aria-live="polite"></p>
  <div class="blog-filters">%s</div>
</div></section>
<div class="container">%s</div>
<script>
(function(){var q=document.getElementById('q'),c=[].slice.call(document.querySelectorAll('.post-card')),t=[].slice.call(document.querySelectorAll('.topic')),n=document.getElementById('q-count');
q.addEventListener('input',function(){var w=q.value.toLowerCase().split(/\\s+/).filter(Boolean),k=0;
c.forEach(function(e){var s=e.textContent.toLowerCase(),ok=w.every(function(x){return s.indexOf(x)>-1});e.hidden=!ok;if(ok)k++});
t.forEach(function(s){s.hidden=!s.querySelector('.post-card:not([hidden])')});
n.textContent=w.length?(k?k+(k===1?' guide':' guides'):'No guide matches. Try a shorter word, or ask us on WhatsApp.'):'';});})();
</script>''' % (n, jump, sections)
    schema = [{'@context': 'https://schema.org', '@type': 'Blog', '@id': SITE + '/blog/#blog', 'url': SITE + '/blog/',
               'name': 'Binary Brain guides', 'inLanguage': 'en-IN', 'publisher': {'@id': SITE + '/#organization'},
               'about': [t[1] for t in TOPICS],
               'blogPost': [{'@type': 'BlogPosting', 'headline': p['title'], 'url': SITE + '/blog/%s/' % p['slug'],
                             'datePublished': p['date']} for p in allposts]}]
    out = page(path='/blog/', title='Hotel & Restaurant Guides for India: GST, Licences, Costs | Binary Brain',
               description='%d free guides for hotel and restaurant owners in India: GST, licences, room rates, food cost, C-Form, night audit, billing, staff and software prices.' % n,
               body=body, crumbs=[('The Binary Brain Network', '/'), ('Guides', '/blog/')], schema=schema)
    open(os.path.join(ROOT, 'blog', 'index.html'), 'w', encoding='utf-8', newline='\n').write(out)

def build_feed(allposts):
    items = ''.join('''  <item>
    <title>{t}</title>
    <link>{u}</link>
    <guid isPermaLink="true">{u}</guid>
    <pubDate>{d}</pubDate>
    <category>{c}</category>
    <description>{desc}</description>
  </item>
'''.format(t=H.escape(p['title']), u=SITE + '/blog/%s/' % p['slug'],
           d=datetime.datetime.fromisoformat(p['date'] + 'T09:00:00+05:30').strftime('%a, %d %b %Y %H:%M:%S +0530'),
           c=H.escape(p['category']), desc=H.escape(p['description'])) for p in allposts)
    feed = '''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>Binary Brain guides</title>
  <link>{s}/blog/</link>
  <atom:link href="{s}/blog/feed.xml" rel="self" type="application/rss+xml"/>
  <description>Guides for Indian hotels and restaurants: GST, billing, kitchen operations, compliance and software costs.</description>
  <language>en-in</language>
{items}</channel>
</rss>
'''.format(s=SITE, items=items)
    open(os.path.join(ROOT, 'blog', 'feed.xml'), 'w', encoding='utf-8', newline='\n').write(feed)

def all_posts(posts=None):
    allposts = sorted((posts or load_posts()) + LEGACY, key=lambda p: (p['date'], p.get('order', 0)), reverse=True)
    for p in allposts:
        p['topic'] = p.get('topic') or TOPIC_OF[p['slug']]
    return allposts

if __name__ == '__main__':
    posts = load_posts()
    allposts = all_posts(posts)
    by_slug = {p['slug']: p for p in allposts}
    for p in posts:
        build_post(p, by_slug)
    build_index(allposts)
    build_feed(allposts)
    short = [(p['slug'], p['words']) for p in posts if p['words'] < 1100]
    print('built %d posts (%d total in index). Under 1,100 words: %s' % (len(posts), len(allposts), short or 'none'))
