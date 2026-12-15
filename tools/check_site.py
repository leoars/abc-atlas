"""Validate all sitemap URLs and local resources inside a deployment archive."""
from urllib.parse import urljoin, urlsplit
import re
import sys
import tarfile
import xml.etree.ElementTree as ET

with tarfile.open(sys.argv[1]) as archive:
    files = {p.name: archive.extractfile(p).read() if p.name.endswith(("index.html", "sitemap.xml", "privacy.html")) else None for p in archive if p.isfile()}
    urls = [n.text for n in ET.fromstring(files["sitemap.xml"]).findall('.//{*}loc')]
    assert len(urls) == len(set(urls)) == 8*(197+2)
    for prefix in ('','en/','es/','fr/','de/','it/','ja/','ko/'):
        policy = files[prefix+'privacy.html'].decode()
        assert policy.count('rel="alternate"') == 8
        assert 'https://abcatlas.app/'+prefix+'privacy.html' in policy
        assert all(x in policy for x in ('Game Center', 'Google Play', 'iCloud', 'mailto:contato@smartlabs.com.br'))
    for url in urls:
        path = urlsplit(url).path.lstrip('/')
        page = files[path+"index.html"].decode()
        assert f'rel="canonical" href="{url}"' in page
        assert page.count('rel="alternate"') == 8
        if path.endswith('atlas/'):
            assert page.count('class="tiles"') == 5 and page.count('loading="lazy"') == 197
        for ref in re.findall(r'(?:src|href)="([^"]+)"', page):
            if ref.startswith('https://apps.apple.com/'):
                assert ref.endswith('id6834418517')
                continue
            dest = urlsplit(urljoin(url,ref))
            assert dest.hostname == 'abcatlas.app'
            target = dest.path.lstrip('/')
            if dest.path.endswith('/'):
                target += 'index.html'
            assert target in files, (url,ref)
    print(len(urls), 'URLs válidas no pacote')
