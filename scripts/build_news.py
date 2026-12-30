"""
Builds the weekly tech and security briefing from content/news/*.json, plus
/news/index.html and /news/feed.xml.

One file per edition, named YYYY-MM-DD-short-topic.json:
  {"title", "description", "date", "lede", "answer",
   "stories": [{"topic": one of TOPICS, "title", "what", "view", "do": [..],
                "sources": [["Name", "https://..."], ..]}, ..],
   "comment": {"title", "body": "<p>HTML</p>"}}

"what" holds facts from the sources. "view" is our own opinion and is labelled
so. The build stops if a story has no source, no action or an unknown topic.

Run:  python scripts/build_news.py
"""
import os, re, json, glob, datetime, html as H
from tbnsite import page, SITE, esc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOPICS = ('Cyber security', 'AI', 'Software development', 'Payments', 'Technology policy', 'Devices')
NEED = ('title', 'what', 'view', 'do', 'sources', 'topic')

def plain(s): return H.unescape(re.sub(r'<[^>]+>', '', s))
def slug(s): return re.sub(r'[^a-z0-9]+', '-', plain(s).lower()).strip('-')[:60].strip('-')
def day(d): return datetime.date.fromisoformat(d).strftime('%d %B %Y')
def write(rel, text):
    dest = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w', encoding='utf-8', newline='\n').write(text)

def load():
    out = []
    for path in glob.glob(os.path.join(ROOT, 'content', 'news', '*.json')):
        name = os.path.splitext(os.path.basename(path))[0]
        e = json.load(open(path, encoding='utf-8'))
        def need(ok, why):
            if not ok: raise SystemExit('%s: %s' % (name, why))
        need(name.startswith(e['date'] + '-'), 'file name must start with its date')
        need(len(e['title']) <= 70, 'title is over 70 characters')
        need(80 <= len(e['description']) <= 165, 'description must be 80 to 165 characters')
        need(3 <= len(e['stories']) <= 8, 'an edition has 3 to 8 stories')
        need(e.get('comment', {}).get('body'), 'comment is missing')
        for s in e['stories']:
            need(all(s.get(k) for k in NEED), 'story lacks one of %s: %s' % (NEED, s.get('title')))
            need(s['topic'] in TOPICS, 'unknown topic ' + s['topic'])
            need(all(u.startswith('https://') for _, u in s['sources']), 'source must be https: ' + s['title'])
        need(not re.search('[\U0001F000-\U0001FAFF\u2600-\u27BF]', json.dumps(e, ensure_ascii=False)), 'no emoji')
        e['slug'] = name; e['url'] = '/news/%s/' % name
        text = ' '.join([e['lede'], e['answer'], e['comment']['body']] + [s['what'] + s['view'] + ' '.join(s['do']) for s in e['stories']])
        e['words'] = len(plain(text).split()); e['read'] = max(3, round(e['words'] / 220))
        out.append(e)
    return sorted(out, key=lambda e: e['date'], reverse=True)

def build_edition(e, others):
    toc = ''.join('<li><a href="#%s">%s</a></li>' % (slug(s['title']), s['title']) for s in e['stories'])
    stories = ''.join('''<section class="news-item">
<div class="news-item__topic">{topic}</div>
<h2 id="{id}">{title}</h2>
{what}
<div class="news-view"><h3>Our view</h3>{view}</div>
<h3>What to do</h3>
<ul>{do}</ul>
<p class="news-item__src">Sources: {src}</p>
</section>
'''.format(topic=esc(s['topic']), id=slug(s['title']), title=s['title'], what=s['what'], view=s['view'],
           do=''.join('<li>%s</li>' % x for x in s['do']),
           src=', '.join('<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(u), esc(n)) for n, u in s['sources'])) for s in e['stories'])
    more = ''.join('<a class="related-item" href="%s"><div class="related-item__cat">%s</div><div class="related-item__title">%s</div></a>'
                   % (o['url'], day(o['date']), esc(o['title'])) for o in others[:3])
    body = '''<article>
  <header class="article-head"><div class="container container--narrow">
    <div class="article-meta"><a href="/news/">Weekly briefing</a><span>{date}</span><span>{read} min read</span></div>
    <h1 class="article-title">{title}</h1>
    <p class="article-lede">{lede}</p>
  </div></header>
  <div class="article-body"><div class="container container--narrow">
    <div class="answer"><div class="answer__label">This week in short</div><p>{answer}</p></div>
    <nav class="toc" aria-label="In this edition"><div class="toc__title">In this edition</div><ol>{toc}<li><a href="#our-comment">{ctitle}</a></li></ol></nav>
{stories}<section class="news-item"><div class="news-item__topic">Our comment</div>
<h2 id="our-comment">{ctitle}</h2>
{cbody}</section>
    <div class="author-box"><strong>Written by Binary Brain</strong>, Mumbai. The facts come from the linked sources, as they stood on {date}. "Our view" and "Our comment" are our own opinion. We make Folio, Pass and Slate for hotels and restaurants. Found a mistake? Write to <a href="mailto:tech@tbbn.in">tech@tbbn.in</a> and we will correct it.</div>
  </div></div>
</article>{more}'''.format(date=day(e['date']), read=e['read'], title=esc(e['title']), lede=e['lede'], answer=e['answer'], toc=toc,
        stories=stories, ctitle=e['comment']['title'], cbody=e['comment']['body'],
        more='\n<section class="related-posts"><div class="container container--narrow"><div class="related-posts__head">Earlier editions</div><div class="related-list">%s</div></div></section>' % more if more else '')
    ld = {'@context': 'https://schema.org', '@type': 'NewsArticle', 'headline': e['title'][:110], 'description': e['description'],
          'datePublished': e['date'], 'dateModified': e.get('modified', e['date']), 'inLanguage': 'en-IN', 'wordCount': e['words'],
          'articleSection': sorted({s['topic'] for s in e['stories']}), 'image': SITE + '/og-tbn.png', 'mainEntityOfPage': SITE + e['url'],
          'author': {'@type': 'Organization', '@id': SITE + '/#organization', 'name': 'Binary Brain', 'url': SITE + '/about/'},
          'publisher': {'@id': SITE + '/#organization'},
          'citation': sorted({u for s in e['stories'] for _, u in s['sources']}),
          'speakable': {'@type': 'SpeakableSpecification', 'cssSelector': ['.article-title', '.answer']}}
    write('news/%s/index.html' % e['slug'], page(path=e['url'], title=e['title'] + ' | Binary Brain', description=e['description'], body=body,
          crumbs=[('The Binary Brain Network', '/'), ('News', '/news/'), (day(e['date']), e['url'])], schema=[ld], og_type='article',
          wa_text='Hi, I read your weekly briefing and I have a question.'))

def build_index(eds):
    cards = ''.join('<a class="post-card" href="%s"><h2 class="post-card__title">%s</h2><p class="post-card__desc">%s</p><div class="post-card__meta">%s, %d min read</div></a>'
                    % (e['url'], esc(e['title']), esc(e['description']), day(e['date']), e['read']) for e in eds)
    body = '''<section class="hero" style="padding-bottom:40px"><div class="container">
  <h1 class="hero__title">Tech and security news, for people who run a business</h1>
  <p class="hero__lede">A weekly briefing on AI, cyber threats, payments and software. Each story says what happened, what we think of it, and what to do about it. Every story links to its sources.</p>
</div></section>
<div class="container" style="padding-bottom:64px"><div class="post-grid">%s</div></div>''' % cards
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', '@id': SITE + '/news/', 'url': SITE + '/news/', 'name': 'Binary Brain weekly briefing',
          'inLanguage': 'en-IN', 'publisher': {'@id': SITE + '/#organization'}, 'dateModified': eds[0]['date'],
          'mainEntity': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': SITE + e['url'], 'name': e['title']} for i, e in enumerate(eds)]}}
    write('news/index.html', page(path='/news/', title='Weekly Tech, AI & Cyber Security News for Business | Binary Brain',
          description='A weekly briefing on AI, cyber threats, payments and software for hotel, restaurant and small business owners in India, with our view and what to do.',
          body=body, crumbs=[('The Binary Brain Network', '/'), ('News', '/news/')], schema=[ld]))
    items = ''.join('  <item><title>%s</title><link>%s</link><guid isPermaLink="true">%s</guid><pubDate>%s</pubDate><description>%s</description></item>\n' % (
        H.escape(e['title']), SITE + e['url'], SITE + e['url'],
        datetime.datetime.fromisoformat(e['date'] + 'T09:00:00+05:30').strftime('%a, %d %b %Y %H:%M:%S +0530'), H.escape(e['description'])) for e in eds)
    write('news/feed.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n<channel>\n  <title>Binary Brain weekly briefing</title>\n  <link>%s/news/</link>\n  <atom:link href="%s/news/feed.xml" rel="self" type="application/rss+xml"/>\n  <description>Weekly tech, AI, payments and cyber security news for business owners in India.</description>\n  <language>en-in</language>\n%s</channel>\n</rss>\n' % (SITE, SITE, items))

if __name__ == '__main__':
    eds = load()
    if not eds: raise SystemExit('no editions in content/news')
    for i, e in enumerate(eds): build_edition(e, eds[:i] + eds[i + 1:])
    build_index(eds)
    print('built %d news editions; newest %s, %d words' % (len(eds), eds[0]['slug'], eds[0]['words']))
