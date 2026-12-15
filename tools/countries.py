"""Generate one browsable directory and 197 flag cards per language."""
import json
from pathlib import Path
from html import escape
import unicodedata

WORDS = {
    'pt': ('Bandeiras do mundo','Bandeira','Continente','Revelar a capital','Compare as bandeiras'),
    'en': ('Flags of the world','Flag','Continent','Reveal the capital','Compare flags'),
    'es': ('Banderas del mundo','Bandera','Continente','Ver la capital','Compara las banderas'),
    'fr': ('Drapeaux du monde','Drapeau','Continent','Voir la capitale','Comparer les drapeaux'),
    'it': ('Bandiere del mondo','Bandiera','Continente','Scopri la capitale','Confronta le bandiere'),
    'de': ('Flaggen der Welt','Flagge','Kontinent','Hauptstadt zeigen','Flaggen vergleichen'),
    'ja': ('世界の国旗','国旗','大陸','首都を見る','国旗を比べよう'),
    'ko': ('세계의 국기','국기','대륙','수도 보기','국기 비교'),
}

def build(domain, rows, paths, downloads):
    atlas = json.loads(Path('tools/atlas.json').read_text())
    assert len(atlas) == 197
    urls = []
    for code, language, tag, title, lead, download, free, question, *rest in rows:
        lang = code.split('-')[0]
        directory, flag, continent, reveal, compare = WORDS[lang]
        capital = rest[3]
        base = '/' + paths[code]
        groups = {}
        names = {}
        for key, (name, city, region) in atlas.items():
            assert len(key)==2 and key.isalpha() and Path('assets/flags/'+key+'.png').is_file()
            names[key] = escape(name[lang])
            groups.setdefault(region[lang], []).append(key)

        def render(key, heading, description, content):
            suffix = 'atlas/' + (key+'/' if key else '')
            path = paths[code]+suffix
            urls.append(path)
            alternates = ''.join(f'<link rel="alternate" hreflang="{c}" href="{domain}{p}{suffix}">' for c,p in paths.items())
            languages = ' '.join(f'<a hreflang="{c}" lang="{c}" href="/{paths[c]}{suffix}">{label}</a>' for c,label,*_ in rows)
            preview = 'flags/'+key+'.png' if key else 'icon.png'
            page = f'''<!doctype html>
<html lang="{code}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{heading} · ABC Atlas</title>
<meta name="description" content="{description}">
<meta name="apple-itunes-app" content="app-id=6834418517">
<meta property="og:image" content="{domain}assets/{preview}">
<link rel="canonical" href="{domain}{path}">{alternates}
<link rel="icon" href="/assets/icon.png"><link rel="stylesheet" href="/assets/site.css"></head>
<body data-mode="atlas"><script defer src="/assets/metrics.js"></script>
<header><a class="brand" href="{base}"><img src="/assets/icon.png" width="46" height="46" alt="">ABC Atlas</a><a class="back" href="{base}atlas/">{directory}</a></header>
<main><div class="atlas">{content}</div></main>
<footer><nav>{languages}</nav><nav><a href="/support.html">{rest[9]}</a><a href="{base}privacy.html">{rest[10]}</a></nav></footer>
</body></html>'''
            dest = Path(path)
            dest.mkdir(parents=True,exist_ok=True)
            (dest/'index.html').write_text(page)

        def tile(k):
            return f'<a href="{base}atlas/{k}/"><img loading="lazy" alt="" src="/assets/flags/{k}.png">{names[k]}</a>'

        sections = []
        jumps = []
        for index, (region, keys) in enumerate(sorted(groups.items())):
            keys.sort(key=lambda k: unicodedata.normalize('NFD',names[k].casefold()))
            jumps.append(f'<a href="#g{index}">{region} · {len(keys)}</a>')
            sections.append(f'<section id="g{index}"><h2>{region}</h2><div class="tiles">{"".join(map(tile, keys))}</div></section>')
            for i,k in enumerate(keys):
                name = names[k]
                city = escape(atlas[k][1].get(lang,''))
                heading = f'{name} · {flag}' + (f' / {capital}' if city else '')
                description = f'{flag} · {name}. {continent} · {region}. ' + (f'{capital} · {city}. ' if city else '') + title
                details = f'<details><summary>{reveal}</summary><strong>{city}</strong></details>' if city else ''
                nearby = ''.join(tile(keys[(i+j)%len(keys)]) for j in (-2,-1,1,2))
                render(k, heading, description, f'''<div class="study">
<article><img class="country" src="/assets/flags/{k}.png" alt="{flag} · {name}"></article>
<div><a class="tag" href="{base}atlas/#g{index}"><i></i>{region}</a>
<h1>{name}</h1>{details}<a class="cta" href="{base}#quiz">{title} →</a></div></div>
<section><h2>{compare}</h2><div class="tiles">{nearby}</div></section>
{downloads[code]}<small>{free}</small>''')
        render('', directory, lead, f'<h1>{directory}</h1><nav class="regions">{"".join(jumps)}</nav>{"".join(sections)}{downloads[code]}<small>{free}</small>')
    return urls
