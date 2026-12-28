# Assemblage final : romaji, JS, en-tête, écriture de index.html
# Exécuté par build.py dans un espace de noms partagé.
print('grammar verbs', len(_GV), 'forms', sum(len(v['f']) for v in _GV.values()), 'parts', len(_PARTS))

main = add_romaji(main)
# Menu « Kanji » : sens de chaque kanji, un par un, pour les mots à plusieurs kanji
import re as _re, json as _jj, kanji_gloss as _kg
_KC = _re.compile('[一-鿿々]')
_nkd = [0]
def _kjd(m):
    t = _re.sub(r'<[^>]+>', '', m.group(2)).strip()
    if len(_KC.findall(t)) < 2 or len(t) > 12 or _re.search('[。、！？ ]', t): return m.group(0)
    _nkd[0] += 1
    return m.group(1) + m.group(2) + '<details class="kjd" data-w="' + t + '"><summary><span>Kanji</span><span class="kj-btn"></span></summary><div class="kjb"></div></details>' + m.group(3)
main = _re.sub(r'(<td[^>]*(?:data-k="1"|data-label="Kanji")[^>]*>)(.*?)(</td>)', _kjd, main)
_GLJ = _jj.dumps(_kg.G, ensure_ascii=False)
print('mots avec menu Kanji', _nkd[0])
main = search_html + main
# searchbar must sit after the header so it sticks at the very top of main: keep as first child

js = _cat_files('js', sorted(f for f in os.listdir(os.path.join(HERE, 'js')) if f.endswith('.js')))

head = '''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Japonais Référence</title>
<meta name="theme-color" content="#1c1510">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="日本語">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<script>document.documentElement.classList.add("boot");setTimeout(function(){document.documentElement.classList.remove("boot")},6000)</script>
<script>try{var t=localStorage.getItem("jp-theme");document.documentElement.setAttribute("data-theme",t==="dark"||t==="light"?t:(t==="auto"?"":"light"));if(!document.documentElement.getAttribute("data-theme"))document.documentElement.removeAttribute("data-theme")}catch(e){document.documentElement.setAttribute("data-theme","light")}</script>
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="icon" type="image/png" href="icon-192.png">
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+JP:wght@400;700&family=DM+Mono:wght@300;400;500&display=swap" rel="stylesheet">
<style>
html { -webkit-text-size-adjust: 100%; }
body { margin: 0; padding-top: env(safe-area-inset-top, 0px); padding-bottom: env(safe-area-inset-bottom, 0px); }
''' + css + extra_css + quiz_css + '''</style>
</head>
<body>
''' 
import json as _jm
def _mapjson():
    """carte du Japon + position du chef-lieu de chaque préfecture (champ c = [x, y] dans le repère de la carte)"""
    m = _jm.load(open(os.path.join(HERE, 'data', 'japanmap.json'), encoding='utf-8'))
    pos = _jm.load(open(os.path.join(HERE, 'data', 'capitales_pos.json'), encoding='utf-8'))
    for o in m['p']: o['c'] = pos[o['n']]
    return _jm.dumps(m, ensure_ascii=False, separators=(',', ':'))
html = head + main + '\n<script type="application/json" id="kanji-data">' + _KJ.replace('</', '<\\/') + '</script>\n<script type="application/json" id="kanji-gloss">' + _GLJ.replace('</', '<\\/') + '</script>\n<script type="application/json" id="vocab-data">' + _VJ.replace('</', '<\\/') + '</script>\n<script type="application/json" id="geo-words">' + _GW.replace('</', '<\\/') + '</script>\n<script type="application/json" id="grammar-data">' + _GJ.replace('</', '<\\/') + '</script>\n<script type="application/json" id="map-data">' + _mapjson().replace('</', '<\\/') + '</script>\n<script type="application/json" id="counter-data">' + _CJ.replace('</', '<\\/') + '</script>\n<script type="application/json" id="yokai-data">' + open(os.path.join(HERE, 'data', 'yokai.json'), encoding='utf-8').read().replace('</', '<\\/') + '</script>\n<script>' + js + '</script>\n</body>\n</html>\n'
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(html)
print(len(html))

