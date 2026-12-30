"""Rebuilds the whole site in the right order, then checks it. Stops at the first failure.

Run:  python scripts/build_all.py
"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
for step in ('build_pages', 'build_landing', 'build_blog', 'build_news', 'build_home', 'apply_shell', 'build_sitemap', 'build_llms_full', 'check_site'):
    print('==', step, flush=True)
    r = subprocess.run([sys.executable, os.path.join(HERE, step + '.py')], cwd=os.path.dirname(HERE), env=env)
    if r.returncode: sys.exit('%s failed' % step)
