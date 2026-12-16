"""Build wp/*.html: the static pages with links and asset paths rewritten for mccollammarine.com."""
import re, glob, os, html
BASE = '/wp-content/plugins/mccollam-site/'
SLUG = {'index': '/', 'about': '/about-mccollam-marine/', 'services': '/services/',
        'passenger-boat-coding': '/passenger-boat-coding/', 'boat-surveys': '/boat-surveys/',
        'stability': '/stability-book/', 'fishing-vessels': '/fishing-vessels/', 'boat-design': '/boat-design/',
        'gallery': '/gallery/', 'terms': '/tob/', 'contact': '/contact-us/', 'codedok': '/codedok/'}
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
         'codedok': 'CodedOK App | Vessel Compliance for Coded Boats – McCollam Marine',
         'terms': 'Terms of Business | McCollam Marine – Naval Architects & Surveyors'}
OG_IMG = 'https://mccollammarine.com/wp-content/uploads/2026/04/mccollam-marine-og.jpg'
import json
SITE = 'https://mccollammarine.com'
ORG = {"@type": ["ProfessionalService", "LocalBusiness"], "@id": SITE + "/#business", "name": "McCollam Marine",
       "description": "Naval Architects and Marine Surveyors providing expert coding, survey, stability and architectural services across Northern Ireland, Ireland and the UK.",
       "url": SITE + "/", "email": "info@mccollammarine.com", "telephone": "+447557912520", "foundingDate": "2011",
       "logo": SITE + "/wp-content/uploads/2018/01/mccollam-logo-grey-blue-with-sections-and-grid.jpg", "image": OG_IMG,
       "address": {"@type": "PostalAddress", "streetAddress": "Dalriada", "addressLocality": "Cushendall",
                   "addressRegion": "Co. Antrim", "postalCode": "BT44 0QF", "addressCountry": "GB"},
       "areaServed": ["Northern Ireland", "Ireland", "United Kingdom"],
       "sameAs": ["https://www.facebook.com/McCollam.Marine/"],
       "founder": {"@type": "Person", "name": "Joe McCollam", "jobTitle": "Founder & Principal Naval Architect",
                   "alumniOf": "Solent University"},
       "knowsAbout": ["Naval architecture", "Marine surveying", "Passenger boat coding", "Vessel stability", "Fishing vessel surveys", "Tonnage measurement"]}
WEBSITE = {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "McCollam Marine",
           "inLanguage": "en-GB", "publisher": {"@id": SITE + "/#business"}}
CRUMB = {'about': 'About', 'services': 'Services', 'passenger-boat-coding': 'Passenger Boat Coding', 'boat-surveys': 'Boat Surveys',
         'stability': 'Stability Documentation', 'fishing-vessels': 'Fishing Vessels', 'boat-design': 'Naval Architecture & Boat Design',
         'gallery': 'Gallery', 'terms': 'Terms of Business', 'contact': 'Contact', 'codedok': 'CodedOK'}
SERVICE = {'passenger-boat-coding', 'boat-surveys', 'stability', 'fishing-vessels', 'boat-design'}
def schema(name, url, title, desc):
    kind = {'about': 'AboutPage', 'contact': 'ContactPage'}.get(name, 'WebPage')
    g = [ORG, WEBSITE, {"@type": kind, "@id": url + "#webpage", "url": url, "name": title, "description": desc,
                        "inLanguage": "en-GB", "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#business"}}]
    if name != 'index':
        items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"}]
        if name in SERVICE:
            items.append({"@type": "ListItem", "position": 2, "name": "Services", "item": SITE + "/services/"})
        items.append({"@type": "ListItem", "position": len(items) + 1, "name": CRUMB[name], "item": url})
        g.append({"@type": "BreadcrumbList", "itemListElement": items})
    if name in SERVICE:
        g.append({"@type": "Service", "name": CRUMB[name], "serviceType": CRUMB[name], "description": desc, "url": url,
                  "provider": {"@id": SITE + "/#business"}, "areaServed": ["Northern Ireland", "Ireland", "United Kingdom"]})
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False) + '</script>'
def esc(t):
    return t.replace('&', '&amp;').replace('"', '&quot;')
# CodedOK stays on the prototype only until Joe has approved it for the live site.
CODEDOK_LIVE = False
os.makedirs('wp', exist_ok=True)
def link(m):
    name, frag = m.group(1), m.group(2) or ''
    return 'href="' + SLUG[name] + frag + '"'
for f in ['index.html'] + sorted(glob.glob('pages/*.html')):
    name = os.path.basename(f)[:-5]
    if name == 'codedok' and not CODEDOK_LIVE:
        continue
    h = open(f).read()
    if not CODEDOK_LIVE:
        h = re.sub(r'<!-- ============ CODEDOK ============ -->.*?</section>\s*', '', h, flags=re.S)
        h = re.sub(r'\s*<li><a href="[^"]*codedok\.html">CodedOK app</a></li>', '', h)
    h = re.sub(r'(?<=["\s,])(?:\.\./)?assets/', BASE + 'assets/', h)
    h = re.sub(r'<meta name="robots"[^>]*>\n?', '', h)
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
            '<meta name="twitter:card" content="summary_large_image">',
            schema(name, url, TITLE[name], html.unescape(desc))]
    h = h.replace('</head>', '\n'.join(tags) + '\n</head>', 1)
    h = h.replace('</head>', '<link rel="canonical" href="https://mccollammarine.com' + SLUG[name] + '">\n</head>', 1)
    open('wp/' + name + '.html', 'w').write(h)
print('built', len(os.listdir('wp')), 'pages')
