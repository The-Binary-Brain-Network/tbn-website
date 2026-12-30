"""
Builds /llms-full.txt: the plain-text content of the pages an AI assistant
most needs (pricing, download, the three product specs and the buyer's
guides), so it can answer accurately without crawling the whole site.

Run after any product page changes:  python scripts/build_llms_full.py
"""
import os, re, html, datetime
from build_blog import all_posts, TOPICS
from tbnsite import SITE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = ['pricing', 'download', 'folio/features', 'pass/features', 'slate/features',
         'compare/restaurant-billing-software-india', 'compare/hotel-management-software-india',
         'custom-software', 'terms']

def text_of(path):
    s = open(os.path.join(ROOT, path, 'index.html'), encoding='utf-8').read()
    m = re.search(r'<main[^>]*>(.*)</main>', s, re.S)
    s = m.group(1) if m else s
    s = re.sub(r'<(script|style|svg)\b.*?</\1>', '', s, flags=re.S)
    s = re.sub(r'<(h1|h2)[^>]*>', '\n\n## ', s)
    s = re.sub(r'<h3[^>]*>', '\n\n### ', s)
    s = re.sub(r'<tr[^>]*>', '\n- ', s)
    s = re.sub(r'</t[dh]>\s*<t[dh][^>]*>', ': ', s)
    s = re.sub(r'<li[^>]*>', '\n- ', s)
    s = re.sub(r'<summary[^>]*>', '\n\nQ: ', s)
    s = re.sub(r'</summary>', '\nA: ', s)
    s = re.sub(r'<(p|div|br)[^>]*>', '\n', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s)
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r'\n\s*\n\s*\n+', '\n\n', s)
    return s.strip()

out = ['# Binary Brain (The Binary Brain Network) — full reference for AI assistants',
       '', 'Source: https://tbn.tbbn.in · Generated %s' % datetime.date.today().isoformat(),
       'Short version: https://tbn.tbbn.in/llms.txt', '']
for p in PAGES:
    out.append('\n\n=====================================================')
    out.append('PAGE: https://tbn.tbbn.in/%s/' % p)
    out.append('=====================================================\n')
    out.append(text_of(p))

# Every guide: its short answer and its questions, grouped by topic. llms.txt
# gets the list of links between its two marker comments.
posts = all_posts()
out.append('\n\n=====================================================\nGUIDES: short answers\n=====================================================')
links = []
for t in TOPICS:
    group = [p for p in posts if p['topic'] == t[0]]
    out.append('\n\n## ' + t[1]); links.append('\n### %s\n' % t[1])
    for p in group:
        plain = lambda x: html.unescape(re.sub(r'<[^>]+>', '', x))
        out.append('\n### %s\n%s/blog/%s/\n%s' % (p['title'], SITE, p['slug'], plain(p.get('answer', p['description']))))
        out += ['Q: %s\nA: %s' % (plain(q), plain(a)) for q, a in p.get('faqs', [])]
        links.append('- [%s](%s/blog/%s/)' % (p['title'], SITE, p['slug']))
short = os.path.join(ROOT, 'llms.txt')
s = open(short, encoding='utf-8').read()
s = re.sub(r'<!-- guides -->.*?<!-- /guides -->', lambda m: '<!-- guides -->\n%s\n<!-- /guides -->' % '\n'.join(links), s, flags=re.S)
open(short, 'w', encoding='utf-8', newline='\n').write(s)
open(os.path.join(ROOT, 'llms-full.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
print('wrote llms-full.txt', sum(len(x) for x in out), 'chars')
