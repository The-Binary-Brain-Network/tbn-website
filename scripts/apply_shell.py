"""
Put the shared header, footer, fonts and stylesheet round the hand-written
pages (product pages, features, segments, glossary, about, careers...).
Safe to run again: it only replaces the shell, never the middle of a page.
Generated pages get the same shell from tbnsite.page().
"""
import glob, io, os, re
from tbnsite import ROOT, HEAD_LINKS, header_html, footer_html, product_of, wa_link

GENERATED = {'index.html', '404.html'}

def shell(path, s):
    s = re.sub(r'\s*<style[^>]*>.*?</style>', '', s, flags=re.S)
    s = re.sub(r'\s*<link[^>]+(?:fonts\.googleapis|fonts\.gstatic|/assets/[a-z]+\.css)[^>]*>', '', s)
    s = s.replace('</head>', '\n' + HEAD_LINKS + '\n</head>', 1)
    s = re.sub(r'<meta name="theme-color"[^>]*>', '<meta name="theme-color" content="#FFFFFF">', s)
    s = re.sub(r'(<meta property="og:site_name" content=")[^"]*', r'\1Binary Brain', s)
    p = product_of(path)
    s = re.sub(r'<body[^>]*>', '<body class="p-%s">' % p if p else '<body>', s, count=1)
    s = re.sub(r'\s*<div class="grid-texture"[^>]*></div>', '', s)
    s = re.sub(r'\s*<a class="skip".*?</a>', '', s)
    wa = re.search(r'<a href="(https://wa\.me/[^"]+)"[^>]*class="nav__cta"', s) or re.search(r'href="(https://wa\.me/[^"]+)"', s)
    head = header_html(path, wa.group(1) if wa else wa_link("Hi, I'd like to know more about your software."))
    s, n = re.subn(r'<header class="nav">.*?</header>', lambda m: head, s, count=1, flags=re.S)
    assert n, path + ': no header'
    s = re.sub(r'(<nav class="breadcrumb"[^>]*>\s*<a href="/">)[^<]*', r'\1Home', s)
    s = re.sub(r'<main[^>]*>', '<main id="main">', s, count=1)
    s = re.sub(r'\s*(?:<!-- PARENT[^>]*-->\s*)?<div class="parent-strip">.*?</a>\s*</div>\s*</div>', '', s, flags=re.S)
    s = re.sub(r'\s*<script src="/assets/tbn\.js[^>]*></script>', '', s)
    s, n = re.subn(r'<footer class="footer">.*?</footer>', lambda m: footer_html(), s, count=1, flags=re.S)
    assert n, path + ': no footer'
    return re.sub(r'\n{3,}', '\n\n', s)

def main():
    done = 0
    for f in glob.glob('**/index.html', root_dir=ROOT, recursive=True):
        f = f.replace('\\', '/')
        full = os.path.join(ROOT, f)
        s = io.open(full, encoding='utf-8').read()
        if f in GENERATED or '<!-- generated -->' in s:
            continue
        io.open(full, 'w', encoding='utf-8', newline='\n').write(shell('/' + f[:-10], s))
        done += 1
    print('shell applied to %d pages' % done)

if __name__ == '__main__':
    main()
