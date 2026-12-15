"""Build the static site. Only reviewed public assets are published."""
from pathlib import Path
import json
from html import escape
import os
import countries as atlas_pages
import policy

root = Path(__file__).resolve().parent.parent
os.chdir(root)
domain='https://abcatlas.app/'
rows=[l.split('|') for l in Path('tools/text.txt').read_text().splitlines()]
data=json.loads(Path('tools/demo.json').read_text())
paths={r[0]:r[0].split('-')[0]+'/' for r in rows}
paths['pt-BR']=''
apple_url='https://apps.apple.com/app/id6834418517'
play_url='https://play.google.com/store/apps/details?id=com.leonardosantos.abcatlas'
play_labels={
    'pt-BR':'Baixar no Google Play', 'en-US':'Get it on Google Play',
    'es-ES':'Descargar en Google Play', 'fr-FR':'Télécharger sur Google Play',
    'de-DE':'Bei Google Play laden', 'it':'Scarica su Google Play',
    'ja':'Google Play でダウンロード', 'ko':'Google Play에서 다운로드',
}
downloads={}
words={key:values for key,*values in (line.split('|') for line in Path('tools/daily.txt').read_text().splitlines())}
games=[]
for suffix in ('','daily/'):
  for row in rows:
    code,language,tag,title,lead,download,free,question,*rest=row
    labels=rest[:6]
    about,benefits,offer,support,privacy,game,*captions=rest[6:]
    assert len(captions)==3
    lang=code.split('-')[0]
    daily,description,share,continue_app,_=words[lang]
    home=paths[code]
    path=home+suffix
    games.append(path)
    prefix='/'
    other=home if suffix else home+'daily/'
    link=title if suffix else daily
    if suffix:
        title,lead=daily,description
    alternates=''.join(f'<link rel="alternate" hreflang="{c}" href="{domain}{dest}{suffix}">' for c,dest in paths.items())
    def relative(dest):
        return prefix+dest+suffix
    lang=code.split('-')[0]
    countries={k:[name[lang],cap[lang]] for k,(name,cap) in data.items()}
    params=json.dumps(dict(countries=countries,labels=labels,daily=bool(suffix)),ensure_ascii=False).replace('<',r'\u003c')
    options=''.join(f'<option value="{relative(paths[c])}" {"selected" if code==c else ""}>{name}</option>' for c,name,*_ in rows)
    shots=''.join(f'<img loading="lazy" src="{prefix}assets/shots/{code}-{file}.jpg" alt="{caption}" width="1320" height="2868">' for file,caption in zip(['2_quiz','3_map','4_detail'],captions))
    links=' '.join(f'<a hreflang="{c}" href="{relative(paths[c])}">{name}</a>' for c,name,*_ in rows)
    downloads[code]=cta=(
        '<div class="stores">'
        f'<a class="cta" href="{apple_url}"><img src="/assets/stores/{lang}.svg" alt="{escape(download)}"></a>'
        f'<a class="cta play" href="{play_url}"><img src="/assets/stores/{lang}.png" alt="{escape(play_labels[code])}"></a>'
        '</div>'
    )
    html=f'''<!doctype html>
<html lang="{code}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ABC Atlas · {title}</title>
<meta name="description" content="{escape(lead+' '+benefits)}">
<meta name="apple-itunes-app" content="app-id=6834418517">
<meta property="og:image" content="{domain}assets/shots/{code}-2_quiz.jpg">
<link rel="canonical" href="{domain}{path}">{alternates}
<link rel="icon" href="{prefix}assets/icon.png"><link rel="stylesheet" href="{prefix}assets/site.css">
</head>
<body data-mode="{'daily' if suffix else 'demo'}">
<header><a class="brand" href="/{home}"><img src="{prefix}assets/icon.png" alt="" width="46" height="46">ABC Atlas</a>
<nav><a href="{prefix}support.html">{support}</a><select id="language" aria-label="{language}">{options}</select></nav></header>
<main>
<section class="hero"><div class="intro"><div class="tag"><i></i>{tag}</div><h1>{title}</h1><p>{lead}</p>
{cta}<small>{free}</small><a class="directory" href="/{home}atlas/">{atlas_pages.WORDS[lang][0]} →</a></div>
<article id="quiz" aria-label="{game}">
<div class="counter"><b id="step">1 / 5</b><b id="score"></b></div>
<div id="playing"><h2>{question}</h2>
<div class="stage"><img id="flag" src="{prefix}assets/flags/br.png" alt="{game}"></div>
<div id="options"></div><div role="status" id="answer"></div></div>
<div id="result" hidden><h2 tabindex="-1" id="total"></h2><strong>{continue_app}</strong><div id="download"></div>
<button id="share">{share}</button><p id="message" role="status"></p></div>
<button id="next" hidden></button>
<a class="challenge" href="/{other}#quiz">{link} →</a>
</article></section>
<section class="show"><h2>{about}</h2><p>{benefits}</p><div class="shots">{shots}</div><p>{offer}</p>{cta}</section>
</main>
<footer><nav>{links}</nav><nav><a href="{prefix}support.html">{support}</a><a href="/{home}privacy.html">{privacy}</a></nav></footer>
<script id="data" type="application/json">{params}</script>
<script src="/assets/metrics.js"></script><script src="{prefix}assets/quiz.js"></script></body></html>'''
    Path(path).mkdir(exist_ok=True,parents=True)
    (Path(path)/'index.html').write_text(html)
Path('robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+domain+'sitemap.xml\n')
policy.build(domain,paths,rows,words)
extra=atlas_pages.build(domain,rows,paths,downloads)
Path('sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{domain}{path}</loc></url>\n' for path in games+extra)+'</urlset>\n')
