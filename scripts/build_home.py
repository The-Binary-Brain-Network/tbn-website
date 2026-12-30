"""
Builds the home page (/index.html).
Run:  python scripts/build_home.py   (after build_blog.py, which supplies the guide list)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tbnsite import (page, ROOT, SITE, STORE, STORE_LEGAL, store_badges, wa_link, faq_html, faq_ld, esc,
                     PHONE_TEL, EMAIL, WA_ICON, DL_ICON)
from build_pages import FACTS, UPDATED
from build_blog import all_posts, TOPICS

PICK = [
    ('folio', 'Your hotel already has software?', 'Puts every food order on the right room\'s bill.', 'folio-room-tab', 'Folio showing a room\'s food orders and balance'),
    ('pass', 'You run a restaurant?', 'Bills your tables, takeaway and delivery, with or without internet.', 'pass-quick-bill', 'Pass showing a restaurant bill being made'),
    ('slate', 'Your hotel needs software?', 'Runs bookings, rooms, bills and guest records.', 'slate-room-board', 'Slate showing the hotel room board'),
]
ROWS = [
    ('folio', 'Every food order on the right room\'s bill',
     'Most hotel software handles the room and forgets the food. Folio keeps a tab for each room, prints the kitchen ticket and makes one GST bill at checkout. It works beside the software you already use.',
     ['Orders from your own kitchen or partner restaurants', 'Unpaid bills listed by age, so none is forgotten', 'A daily report the owner can read in a minute'],
     'folio-invoices', 'Folio invoices with a printed GST bill'),
    ('pass', 'Restaurant billing that keeps working',
     'Pass covers the counter, the kitchen and the back office in one app. Bill from a computer, or run the whole restaurant from one Android phone with a Bluetooth printer.',
     ['Kitchen tickets by station, on paper or on a screen', 'Stock and recipe costs that update as you sell', 'Several outlets from one computer, each with its own GSTIN'],
     'pass-profit', 'Pass profit report with sales, food cost and expenses'),
    ('slate', 'Your front desk, on your phone too',
     'Slate runs the whole hotel from the front-desk computer. Phones and tablets join over your own Wi-Fi, so housekeeping and the owner see the same rooms as the desk.',
     ['Bookings, room board, guest folios and GST invoices', 'Guest ID register and C-Form for foreign guests', 'One price for the property, whatever the number of rooms'],
     'slate-bookings', 'Slate booking calendar by room and date'),
]
FAQS = [
    ('What does Binary Brain make?', 'Three apps for hotels and restaurants in India. Folio handles food orders and bills for hotels that already have hotel software. Pass is restaurant billing and management. Slate is complete hotel management software. We also build custom software.'),
    ('How much do Folio, Pass and Slate cost?', 'Folio is ₹6,500 per property per year. Pass is ₹7,500 per billing computer per year. Slate is ₹1,800 per property per month plus GST, or ₹500 per property per month plus GST for guest IDs only. Each is free to try for 15 days without a card.'),
    ('Do they work without internet?', 'Yes. Billing, printing, reports and backups run on your own computer, phone or tablet. You need internet to start the trial, activate a licence, receive updates, and use online features such as WhatsApp sharing.'),
    ('Where can I download the apps?', 'All three are on the Microsoft Store for Windows and on Google Play for Android. Windows installers and Linux versions are on our <a href="/download/">download page</a>.'),
    ('Do I need Folio or Slate for my hotel?', 'Choose Folio if your hotel already has software for rooms and bookings and only food orders are on paper. Choose Slate if you have no hotel software, or want to replace it. You do not need both.'),
    ('Who owns my data?', 'You do. Records stay on your own device, and every app can export them, so you can leave at any time with your data.'),
    ('Do you help with installation?', 'Yes. Installation and staff training are included when you buy. Call or WhatsApp +91 8369446985 any day between 10 am and 7 pm.'),
]

def shot(name, alt, sizes):
    return ('<img src="/assets/screens/%s-800.webp" srcset="/assets/screens/%s-800.webp 800w, /assets/screens/%s.webp 1600w" sizes="%s" '
            'width="1600" height="900" alt="%s" loading="lazy">' % (name, name, name, sizes, alt))

def price(k):
    return '₹%s %s' % (FACTS[k]['price'], FACTS[k]['unit'])

def schema(posts):
    org = {'@context': 'https://schema.org', '@type': 'Organization', '@id': SITE + '/#organization', 'name': 'Binary Brain',
           'legalName': 'The Big Brand Network', 'alternateName': ['The Binary Brain Network', 'TBN', 'BBN'], 'url': SITE + '/',
           'logo': {'@type': 'ImageObject', 'url': SITE + '/assets/brand/bbn-logo.png', 'width': 1200, 'height': 330},
           'image': SITE + '/og-tbn.png', 'slogan': 'Software that keeps work moving.',
           'description': 'Binary Brain makes software for hotels and restaurants in India: Folio for hotel food billing, Pass for restaurant billing and management, and Slate for hotel management. A company by The Big Brand Network.',
           'foundingDate': '2025',
           'parentOrganization': {'@type': 'Organization', 'name': 'The Big Brand Network', 'url': 'https://tbbn.in/'},
           'sameAs': ['https://github.com/The-Binary-Brain-Network'],
           'address': {'@type': 'PostalAddress', 'addressLocality': 'Mumbai', 'addressRegion': 'Maharashtra', 'addressCountry': 'IN'},
           'areaServed': {'@type': 'Country', 'name': 'India'},
           'knowsAbout': ['Restaurant billing', 'Hotel management', 'GST for hotels and restaurants', 'Kitchen order tickets', 'C-Form and Form III',
                          'Food cost and menu pricing', 'Night audit', 'Point of sale software'],
           'contactPoint': [{'@type': 'ContactPoint', 'telephone': '+91-8369446985', 'contactType': t, 'email': EMAIL, 'areaServed': 'IN',
                             'availableLanguage': ['en', 'hi'],
                             'hoursAvailable': {'@type': 'OpeningHoursSpecification', 'opens': '10:00', 'closes': '19:00',
                                                'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']}}
                            for t in ('sales', 'technical support')]}
    site = {'@context': 'https://schema.org', '@type': 'WebSite', '@id': SITE + '/#website', 'name': 'Binary Brain', 'alternateName': 'The Binary Brain Network',
            'url': SITE + '/', 'inLanguage': 'en-IN', 'publisher': {'@id': SITE + '/#organization'}, 'dateModified': UPDATED}
    apps = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Software by Binary Brain', 'itemListElement': [
        {'@type': 'ListItem', 'position': n, 'item': {
            '@type': 'SoftwareApplication', '@id': SITE + '/%s/#software' % k, 'name': FACTS[k]['name'], 'url': SITE + '/%s/' % k,
            'applicationCategory': 'BusinessApplication', 'operatingSystem': 'Windows 10, Windows 11, Linux, Android',
            'softwareVersion': FACTS[k]['version'], 'description': r[2], 'installUrl': [STORE[k + '_ms'], STORE[k + '_gp']],
            'offers': {'@type': 'Offer', 'price': FACTS[k]['price'].replace(',', ''), 'priceCurrency': 'INR',
                       'description': price(k), 'url': SITE + '/pricing/'}, 'publisher': {'@id': SITE + '/#organization'}}}
        for n, (k, r) in enumerate(((r[0], r) for r in ROWS), 1)]}
    return [org, site, apps, faq_ld(FAQS)]

def main():
    posts = all_posts()
    pick = ''.join('''<a class="pick" href="/%s/"><span class="pick__q">%s</span><span class="pick__name"><img src="/%s-icon.svg" alt="" width="44" height="44">%s</span>
      <p>%s</p><span class="pick__go">See %s</span><span class="pick__shot">%s</span></a>''' % (
        k, q, k, FACTS[k]['name'], line, FACTS[k]['name'], shot(img, alt, '(max-width:900px) 130vw, 560px').replace(' loading="lazy"', '')) for k, q, line, img, alt in PICK)
    stores = ''.join('<div class="stores__item"><div class="stores__name"><img src="/%s-icon.svg" alt="" width="32" height="32" loading="lazy">%s</div><p>%s</p>%s</div>' % (
        k, FACTS[k]['name'], {'folio': 'Hotel food billing', 'pass': 'Restaurant billing', 'slate': 'Hotel management'}[k], store_badges(k)) for k in ('folio', 'pass', 'slate'))
    rows = ''.join('''<div class="product-row"><div class="product-row__text"><h3>%s</h3><p>%s</p><ul class="checklist">%s</ul>
      <p class="price">%s</p><div class="hero__actions"><a class="btn btn--primary" href="/%s/">See %s</a><a class="btn btn--ghost" href="/download/#%s">Free for 15 days</a></div></div>
      <figure class="shot">%s</figure></div>''' % (
        h, d, ''.join('<li>%s</li>' % b for b in bl), price(k), k, FACTS[k]['name'], k, shot(img, alt, '(max-width:900px) 92vw, 640px')) for k, h, d, bl, img, alt in ROWS)
    topics = ''
    for key, name, _ in TOPICS[:6]:
        mine = [p for p in posts if p['topic'] == key][:4]
        topics += '<div><h3>%s</h3><ul>%s</ul></div>' % (name, ''.join('<li><a href="/blog/%s/">%s</a></li>' % (p['slug'], esc(p.get('short', p['title']))) for p in mine))
    body = '''<section class="home-hero"><div class="container">
  <div class="home-hero__top">
    <h1>Software that keeps work moving.</h1>
    <div><p class="hero__desc">Three apps for hotels and restaurants in India. Each one does one job, in the words your staff already use.</p>
      <div class="hero__actions"><a class="btn btn--primary" href="/download/">{dl} Try one free for 15 days</a><a class="btn btn--ghost" href="/pricing/">See prices</a></div></div>
  </div>
  <div class="picker">{pick}</div>
</div></section>

<section class="section"><div class="container">
  <div class="section-head"><h2 class="section-title">Get the app for Windows or Android</h2>
  <p class="section-sub">All three are on the Microsoft Store and Google Play. Linux versions and Windows installers are on the <a href="/download/">download page</a>.</p></div>
  <div class="stores">{stores}</div>
  {legal}
</div></section>

<section class="section" id="products"><div class="container">
  <div class="section-head"><h2 class="section-title">What each app does</h2></div>
  {rows}
</div></section>

<section class="section section--paper"><div class="container">
  <div class="section-head"><h2 class="section-title">Which one do you need?</h2></div>
  <div class="table-wrap"><table>
    <thead><tr><th>Your business</th><th>Choose</th><th>Why</th><th>Price</th></tr></thead>
    <tbody>
    <tr><td>Hotel that already has hotel software</td><td><a href="/folio/">Folio</a></td><td>Adds food orders and room bills without changing your present system</td><td>{pf}</td></tr>
    <tr><td>Hotel, lodge or guest house without software</td><td><a href="/slate/">Slate</a></td><td>Bookings, rooms, bills, guest IDs and housekeeping together</td><td>{ps}</td></tr>
    <tr><td>Restaurant, café, bar, bakery or takeaway</td><td><a href="/pass/">Pass</a></td><td>Billing, kitchen tickets, stock, staff and reports</td><td>{pp}</td></tr>
    <tr><td>Hotel that only needs a guest ID register</td><td><a href="/slate/#pricing">Slate Guest ID</a></td><td>Guest ID records and C-Form, nothing else</td><td>₹500 per property per month, plus GST</td></tr>
    <tr><td>Something none of these cover</td><td><a href="/custom-software/">Custom software</a></td><td>Written plan, fixed price, and the source code is yours</td><td>Quoted after we understand the job</td></tr>
    </tbody></table></div>
</div></section>

<section class="section"><div class="container">
  <div class="section-head"><h2 class="section-title">Built for one job. Priced in plain sight. Supported after launch.</h2></div>
  <div class="trust-grid">
    <div class="trust-item"><div class="trust-item__val">Works offline</div><div class="trust-item__label">Bills and prints when the internet is down. Records stay on your own device.</div></div>
    <div class="trust-item"><div class="trust-item__val">One clear price</div><div class="trust-item__label">Published on this site. No charge per room, per user or per phone.</div></div>
    <div class="trust-item"><div class="trust-item__val">Training included</div><div class="trust-item__label">We install it with you and train your staff before you depend on it.</div></div>
    <div class="trust-item"><div class="trust-item__val">A person answers</div><div class="trust-item__label">Phone and WhatsApp every day, 10 am to 7 pm.</div></div>
  </div>
</div></section>

<section class="section" id="guides"><div class="container">
  <div class="section-head"><h2 class="section-title">Learn the business side of hotels and restaurants</h2>
  <p class="section-sub">{n} free guides on GST, licences, pricing, food cost, front desk and staff. Written for owners and managers in India.</p></div>
  <div class="topic-grid">{topics}</div>
  <div class="features-link"><a href="/blog/">See all {n} guides</a></div>
</div></section>

<section class="section"><div class="container container--narrow">
  <div class="section-head"><h2 class="section-title">Questions owners ask us</h2></div>
  {faq}
</div></section>'''.format(dl=DL_ICON, pick=pick, stores=stores, legal=STORE_LEGAL, rows=rows, pf=price('folio'), pp=price('pass'), ps=price('slate'),
                              topics=topics, n=len(posts), faq=faq_html(FAQS))
    out = page(path='/', title='Hotel & Restaurant Software for India: Folio, Pass & Slate | Binary Brain',
               description='Billing and management software for hotels and restaurants in India. Folio for hotel food, Pass for restaurants, Slate for hotels. Works offline, from ₹6,500 a year. Free for 15 days.',
               body=body, crumbs=[('The Binary Brain Network', '/')], schema=schema(posts))
    open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8', newline='\n').write(out)
    print('home page built, %d guides' % len(posts))

if __name__ == '__main__':
    main()
