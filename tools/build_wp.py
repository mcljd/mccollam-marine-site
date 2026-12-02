"""Build wp/*.html: the static pages with links and asset paths rewritten for mccollammarine.com."""
import re, glob, os
BASE = '/wp-content/plugins/mccollam-site/'
SLUG = {'index': '/', 'about': '/about-mccollam-marine/', 'services': '/services/',
        'passenger-boat-coding': '/passenger-boat-coding/', 'boat-surveys': '/boat-surveys/',
        'stability': '/stability-book/', 'fishing-vessels': '/fishing-vessels/', 'boat-design': '/boat-design/',
        'gallery': '/gallery/', 'terms': '/tob/', 'contact': '/contact-us/'}
os.makedirs('wp', exist_ok=True)
def link(m):
    name, frag = m.group(1), m.group(2) or ''
    return 'href="' + SLUG[name] + frag + '"'
for f in ['index.html'] + sorted(glob.glob('pages/*.html')):
    name = os.path.basename(f)[:-5]
    if name == 'contact':
        continue
    h = open(f).read()
    h = re.sub(r'(src|href)="(?:\.\./)?assets/', r'\1="' + BASE + 'assets/', h)
    h = re.sub(r'href="(?:\.\./|pages/)?([a-z-]+)\.html(#[a-z-]+)?"', link, h)
    if name == 'index':
        h = h.replace('href="#contact" class="btn btn-ghost">Enquiry Form', 'href="/contact-us/" class="btn btn-ghost">Enquiry Form')
    left = re.findall(r'(?:href|src)="(?!https?:|/|#|mailto:|tel:)[^"]*"', h)
    assert not left, (f, left[:5])
    h = h.replace('</head>', '<link rel="canonical" href="https://mccollammarine.com' + SLUG[name] + '">\n</head>', 1)
    open('wp/' + name + '.html', 'w').write(h)
print('built', len(os.listdir('wp')), 'pages')
