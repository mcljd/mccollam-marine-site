"""Build wp/*.html: the static pages with links and asset paths rewritten for mccollammarine.com."""
import re, glob, os
BASE = '/wp-content/plugins/mccollam-site/'
SLUG = {'index': '/', 'about': '/about-mccollam-marine/', 'services': '/services/',
        'passenger-boat-coding': '/passenger-boat-coding/', 'boat-surveys': '/boat-surveys/',
        'stability': '/stability-book/', 'fishing-vessels': '/fishing-vessels/', 'boat-design': '/boat-design/',
        'gallery': '/gallery/', 'terms': '/tob/', 'contact': '/contact-us/'}
TITLE = {'index': 'McCollam Marine | Naval Architects & Marine Surveyors Northern Ireland',
         'about': 'About Us | McCollam Marine – Naval Architects & Marine Surveyors',
         'services': 'Marine Services | McCollam Marine – Naval Architects & Surveyors NI',
         'passenger-boat-coding': 'Passenger Boat Coding | McCollam Marine – MCA Authorised Surveyor NI',
         'boat-surveys': 'Boat Surveys | McCollam Marine – Pre-Purchase & Insurance Surveys NI',
         'stability': 'Stability Documentation | McCollam Marine – Vessel Stability Assessments',
         'fishing-vessels': 'Fishing Vessel Surveys | McCollam Marine – SEAFISH Authorised Surveyor',
         'boat-design': 'Boat Design & Naval Architecture | McCollam Marine – Northern Ireland',
         'gallery': 'Gallery | McCollam Marine – Marine Survey & Naval Architecture Projects',
         'contact': 'Contact McCollam Marine | Naval Architects & Marine Surveyors NI',
         'terms': 'Terms of Business | McCollam Marine – Naval Architects & Surveyors'}
OG_IMG = 'https://mccollammarine.com/wp-content/uploads/2026/04/mccollam-marine-og.jpg'
LD = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"ProfessionalService",'
      '"name":"McCollam Marine","description":"Naval Architects and Marine Surveyors",'
      '"url":"https://mccollammarine.com/","email":"info@mccollammarine.com","foundingDate":"2011",'
      '"logo":"https://mccollammarine.com/wp-content/uploads/2018/01/mccollam-logo-grey-blue-with-sections-and-grid.jpg",'
      '"image":"' + OG_IMG + '","areaServed":["Northern Ireland","Ireland","United Kingdom"]}</script>')
def esc(t):
    return t.replace('&', '&amp;').replace('"', '&quot;')
os.makedirs('wp', exist_ok=True)
def link(m):
    name, frag = m.group(1), m.group(2) or ''
    return 'href="' + SLUG[name] + frag + '"'
for f in ['index.html'] + sorted(glob.glob('pages/*.html')):
    name = os.path.basename(f)[:-5]
    h = open(f).read()
    h = re.sub(r'(src|href)="(?:\.\./)?assets/', r'\1="' + BASE + 'assets/', h)
    h = re.sub(r'href="(?:\.\./|pages/)?([a-z-]+)\.html(#[a-z-]+)?"', link, h)
    if name == 'index':
        h = h.replace('href="#contact" class="btn btn-ghost">Enquiry Form', 'href="/contact-us/" class="btn btn-ghost">Enquiry Form')
    left = re.findall(r'(?:href|src)="(?!https?:|/|#|mailto:|tel:)[^"]*"', h)
    assert not left, (f, left[:5])
    url = 'https://mccollammarine.com' + SLUG[name]
    desc = re.search(r'<meta name="description" content="([^"]*)">', h).group(1)
    h = re.sub(r'<title>.*?</title>', '<title>' + esc(TITLE[name]) + '</title>', h, count=1)
    h = re.sub(r'\s*<meta property="og:image"[^>]*>', '', h)
    tags = ['<meta name="robots" content="index, follow, max-image-preview:large">',
            '<meta property="og:locale" content="en_GB">', '<meta property="og:type" content="website">',
            '<meta property="og:site_name" content="McCollam Marine">',
            '<meta property="og:title" content="' + esc(TITLE[name]) + '">',
            '<meta property="og:description" content="' + desc + '">',
            '<meta property="og:url" content="' + url + '">', '<meta property="og:image" content="' + OG_IMG + '">',
            '<meta name="twitter:card" content="summary_large_image">', LD]
    h = h.replace('</head>', '\n'.join(tags) + '\n</head>', 1)
    h = h.replace('</head>', '<link rel="canonical" href="https://mccollammarine.com' + SLUG[name] + '">\n</head>', 1)
    open('wp/' + name + '.html', 'w').write(h)
print('built', len(os.listdir('wp')), 'pages')
