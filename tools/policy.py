"""Generate standalone localized policies, including a language switch without JS."""
from pathlib import Path
from html import escape

def build(domain, paths, rows, words):
    for code, language, *fields in rows:
        lang = code.split('-')[0]
        lines = Path('tools/privacy', lang+'.txt').read_text().splitlines()
        assert len(lines) == 13 and all(lines), code
        tags = ['h1','p','h2','p','h2','p','h2','p','p','h2','p','h2','p']
        body = '\n'.join(f'<{tag}>{escape(line)}</{tag}>' for tag,line in zip(tags,lines))
        path = paths[code]+'privacy.html'
        alternatives = ''.join(f'<link rel="alternate" hreflang="{c}" href="{domain}{p}privacy.html">' for c,p in paths.items())
        menu = ' · '.join(f'<a href="/{paths[c]}privacy.html" hreflang="{c}" lang="{c}">{name}</a>' if c!=code else f'<strong>{name}</strong>' for c,name,*_ in rows)
        Path(path).write_text(f'''<!doctype html>
<html lang="{code}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{lines[0]} · ABC Atlas</title>
<link rel="canonical" href="{domain}{path}">{alternatives}
<link rel="stylesheet" href="/style.css"><link rel="icon" href="/assets/icon.png">
</head><body><main>
<header><a class="brand" href="/{paths[code]}">ABC Atlas</a><a href="/support.html">{fields[15]}</a></header>
<nav>{menu}</nav>
<section>
{body}
<p>{escape(words[lang][-1])}</p>
<p>Leonardo Santos · <a href="mailto:contato@smartlabs.com.br">contato@smartlabs.com.br</a></p>
<p><a href="https://www.apple.com/legal/privacy/">Apple</a> · <a href="https://policies.google.com/privacy?hl={lang}">Google</a></p>
</section></main></body></html>
''')
