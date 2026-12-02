"""Add responsive WebP sources, dimensions and lazy loading to photos. Safe to run repeatedly."""
import re, glob, os, subprocess
DIM = {}
for f in glob.glob('assets/images/*.jpg'):
    w, h = subprocess.check_output(['identify', '-format', '%w %h', f]).decode().split()
    DIM[os.path.basename(f)[:-4]] = (int(w), int(h))
def variants(name):
    return sorted(int(os.path.basename(p)[len(name) + 1:-5]) for p in glob.glob('assets/images/w/' + name + '-*.webp'))
def fix(html, path):
    def img(m):
        tag = m.group(0)
        mm = re.search(r'src="((?:\.\./)?assets/images/)([a-z0-9-]+)\.jpg"', tag)
        if not mm or 'srcset=' in tag:
            return tag
        base, name = mm.group(1), mm.group(2)
        before = html[max(0, m.start() - 160):m.start()]
        hero = 'hv-img' in before or 'page-hero-media' in before
        if 'gcell' in before:
            sizes = '(max-width:820px) 50vw, 33vw'
        elif 'hcard' in before:
            sizes = '(max-width:700px) 84vw, 480px'
        elif hero and 'hv-img' in before:
            sizes = '(max-width:900px) 100vw, 50vw'
        elif hero:
            sizes = '100vw'
        else:
            sizes = '(max-width:700px) 100vw, 50vw'
        vs = variants(name)
        srcset = ', '.join(f'{base}w/{name}-{v}.webp {v}w' for v in vs)
        w, h = DIM[name]
        extra = f' srcset="{srcset}" sizes="{sizes}" width="{w}" height="{h}" decoding="async"'
        extra += ' fetchpriority="high"' if hero else ('' if 'loading=' in tag else ' loading="lazy"')
        if 'gcell' in before:
            extra += f' data-full="{base}w/{name}-{vs[-1]}.webp"'
        return tag[:-1] + extra + '>'
    return re.sub(r'<img\b[^>]*>', img, html)
for f in ['index.html'] + sorted(glob.glob('pages/*.html')):
    s = open(f).read()
    s = fix(s, f)
    s = s.replace('<html lang="en">', '<html lang="en-GB">')
    # the prototype copy must not compete with the real site in search results
    if 'name="robots"' not in s:
        s = s.replace('<meta name="viewport"', '<meta name="robots" content="noindex, nofollow">\n<meta name="viewport"', 1)
    s = re.sub(r'<span class="hn">(\d+)</span>(?! )', r'<span class="hn" aria-hidden="true">\1</span> ', s)
    s = s.replace('(mccollam-logo-grey-blue-with-sections-and-grid.jpg" alt="McCollam Marine")>', r'\1>')
    s = re.sub(r'(mccollam-logo-grey-blue-with-sections-and-grid\.jpg" alt="McCollam Marine")>', r'\1 width="600" height="114" decoding="async">', s)
    open(f, 'w').write(s)
print('optimised')
