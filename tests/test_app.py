"""Tests de non-régression de l'application (navigateur mobile simulé).
Lancer :  python3 tests/test_app.py   (ou  make test)   — sort avec un code ≠ 0 en cas d'échec."""
import os, re, sys, json
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.environ.get('APP') or 'file://' + os.path.join(ROOT, 'index.html')
fails, errs = [], []

def check(cond, msg):
    print(('  ok   ' if cond else '  ÉCHEC ') + msg)
    if not cond: fails.append(msg)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script("window.speechSynthesis.speak=function(){};")
    pg.add_init_script("document.addEventListener('DOMContentLoaded',function(){window.__v=getComputedStyle(document.querySelector('main')).visibility})")
    pg.goto(APP); pg.wait_for_timeout(900)
    print('Démarrage')
    check(pg.evaluate('window.__v') == 'hidden', 'contenu masqué pendant le chargement (%s)' % pg.evaluate('window.__v'))
    check(pg.evaluate("getComputedStyle(document.querySelector('main')).visibility") == 'visible' and not pg.evaluate("document.documentElement.classList.contains('boot')"), 'contenu visible une fois prêt')
    title = lambda: pg.evaluate("document.querySelector('.tb-title').textContent")

    print('Navigation')
    check(pg.evaluate("document.querySelectorAll('#tabbar button').length") == 4, 'barre de 4 onglets')
    check(pg.is_hidden('#tb-back'), 'pas de bouton retour sur l’accueil')
    pg.click('#tabbar [data-tab=learn]')
    poles = pg.evaluate("[...document.querySelectorAll('.npole[data-p]')].map(e=>e.dataset.p)")
    check(len(poles) == 4, '4 pôles : %s' % poles)
    n_sub = n_empty = 0
    for pole in poles:
        pg.click('#tabbar [data-tab=learn]'); pg.click('.npole[data-p=%s]' % pole)
        secs = pg.evaluate("[...document.querySelectorAll('.nsec')].map(e=>e.dataset.sj)")
        for sj in secs:
            pg.click('.nsec[data-sj="%s"]' % sj)
            if pg.evaluate("!!document.querySelector('.sec.cur details.sub.cur')"):
                if pg.evaluate("document.querySelector('.sec.cur details.sub.cur').innerText.length") < 30: n_empty += 1
                n_sub += 1; pg.click('#tb-back'); continue
            ids = pg.evaluate("[...document.querySelectorAll('.sec.cur .nsub')].map(e=>e.dataset.id)")
            if not ids and pg.evaluate("document.querySelector('.sec.cur').innerText.length") < 50: n_empty += 1
            for i in ids:
                pg.click('.sec.cur .nsub[data-id="%s"]' % i)
                if pg.evaluate("document.querySelector('.sec.cur details.sub.cur').innerText.length") < 30: n_empty += 1; print('   page vide :', i, title())
                n_sub += 1
                pg.click('#tb-back')
            pg.click('#tb-back')
    check(n_sub > 100 and n_empty == 0, '%d sous-rubriques ouvertes, %d vide(s)' % (n_sub, n_empty))

    print('Retour après un long défilement')
    pg.click('#tabbar [data-tab=learn]'); pg.click('.npole[data-p=voc]'); pg.click('.nsec[data-sj=常用]')
    pg.evaluate("window.scrollTo(0, 60000)"); pg.wait_for_timeout(200)
    pg.go_back(); pg.wait_for_timeout(600)
    check(pg.evaluate("window.scrollY") == 0 and 'Vocabulaire' in title(), 'retour du téléphone : page en haut')

    print('Carte')
    pg.click('.npole[data-p=voc]') if False else None
    pg.click('#tabbar [data-tab=learn]'); pg.click('.npole[data-p=voc]'); pg.click('.nsec[data-sj=地理]'); pg.click('.sec.cur .nsub >> nth=0'); pg.wait_for_timeout(300)
    check(pg.evaluate("document.querySelectorAll('.jm-svg .jm-p').length") == 47, '47 préfectures dessinées')
    pg.evaluate("document.querySelector('.jm-p[data-n=\"京都\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))")
    check('Kyōto' in pg.evaluate("document.querySelector('#jm-card').innerText"), 'fiche de préfecture affichée')

    print('Recherche')
    pg.click('#tabbar [data-tab=search]'); pg.wait_for_timeout(300); pg.fill('#q', 'mamoru'); pg.wait_for_timeout(400)
    check(pg.evaluate("document.querySelectorAll('.res').length") > 0, 'la recherche trouve « mamoru »')
    pg.click('.res >> nth=0'); pg.wait_for_timeout(800)
    check('Verbes' in title() or '語彙' in title(), 'un résultat ouvre la bonne page')

    print('Recherche avancée')
    def hits(txt):
        pg.fill('#q', ''); pg.fill('#q', txt); pg.wait_for_timeout(450)
        return pg.evaluate("document.querySelectorAll('.res').length")
    pg.click('#tabbar [data-tab=search]'); pg.wait_for_timeout(300)
    check(hits('eau') > 0 and hits('éau') > 0, 'accents indifférents')
    check(hits('toukyou') > 0, 'romaji « toukyou » trouve')
    check(hits('particules') > 0 and hits('particule') > 0, 'singulier / pluriel')
    check(hits('conjugasion') > 0, 'faute de frappe corrigée (« conjugasion »)')
    check(hits("l'eau") > 0, 'élision « l\'eau »')
    pg.click('.res >> nth=0'); pg.wait_for_timeout(700)
    pg.click('#tabbar [data-tab=search]'); pg.wait_for_timeout(300); pg.fill('#q', ''); pg.wait_for_timeout(200)
    check(pg.evaluate("!document.getElementById('shist').hidden && document.querySelectorAll('#shist .chip').length") >= 1, 'recherches récentes affichées')
    # filtre par rubrique
    pg.fill('#q', 'eau'); pg.wait_for_timeout(450)
    tot = pg.evaluate("document.querySelectorAll('#results .res:not(.more)').length")
    chips = pg.evaluate("[...document.querySelectorAll('#scopes .chip')].map(c=>[c.dataset.sc, c.textContent])")
    check(len(chips) >= 10, 'filtre : %d rubriques proposées' % len(chips))
    target = pg.evaluate("(()=>{const c=[...document.querySelectorAll('#scopes .chip')].find(c=>c.dataset.sc&&!c.classList.contains('zero'));return c&&c.dataset.sc})()")
    pg.click('#scopes .chip[data-sc="%s"]' % target); pg.wait_for_timeout(300)
    sub = pg.evaluate("document.querySelectorAll('#results .res:not(.more)').length")
    check(0 < sub <= tot and pg.evaluate("document.querySelector('#scopes .chip.on').dataset.sc") == target, 'filtre « %s » : %d résultat(s) sur %d' % (target, sub, tot))
    pg.click('#scopes .chip[data-sc=""]'); pg.wait_for_timeout(300)
    check(pg.evaluate("document.querySelectorAll('#results .res:not(.more)').length") == tot, 'filtre « Tout » rétabli')
    pg.fill('#q', 'a'); pg.wait_for_timeout(450)
    check(pg.evaluate("!!document.querySelector('#results .more')"), 'bouton « Afficher plus » sur une recherche large')
    pg.fill('#q', ''); pg.wait_for_timeout(200)
    check(pg.is_hidden('#tb-back'), 'page Recherche : pas de flèche retour')
    pg.click('.nstats') if False else pg.click('#tabbar [data-tab=home]'); pg.wait_for_timeout(300)

    print('Quiz')
    KDS = []
    pg.click('#tabbar [data-tab=quiz]'); pg.wait_for_timeout(200)
    cards = pg.evaluate("[...document.querySelectorAll('.quizlist .quizcard')].map(e=>e.querySelector('.qc-t').firstChild.textContent)")
    check(len(cards) >= 7, '%d quiz : %s' % (len(cards), cards))
    for k, name in enumerate(cards):
        pg.evaluate("document.querySelectorAll('.quizlist .quizcard')[%d].click()" % k); pg.wait_for_timeout(250)
        Q = '.quiz:not([hidden])'
        go = pg.query_selector(Q + ' .qgo')
        ok = go is not None and not go.is_disabled()
        if ok:
            go.click(); pg.wait_for_timeout(200)
            for _ in range(6):
                if not pg.query_selector(Q + ' .qopt'): break
                pg.evaluate("document.querySelector('%s .qopt').click()" % Q); pg.wait_for_timeout(80)
                kd = pg.evaluate("""(Q) => { const fb = document.querySelector(Q + ' .q-fb'); if (!fb) return null; const c = fb.cloneNode(true); c.querySelectorAll('.fbh,.fbb,.vq-ex,.jm-mini,.vq-tr,.cq-row,.cq-det,.fbd').forEach(n => n.remove());
                    const K = new Set(JSON.parse(document.getElementById('kanji-data').textContent).map(x => x.k)); const has = !c.querySelector('.fbk') && [...c.textContent].some(ch => K.has(ch)); const d = fb.querySelector('details.fbd'); return { ex: !!fb.querySelector('.vq-ex'), cd: !!fb.querySelector('details.cq-det'), nc: fb.querySelectorAll('.cq-c').length, fbk: !!c.querySelector('.fbk'), has, det: !!d, sp: d ? d.querySelectorAll('.kspk').length : 0 }; }""", Q)
                if kd: KDS.append((name, kd))
                pg.evaluate("(document.querySelector('%s .q-fb .qgo')||{click(){}}).click()" % Q); pg.wait_for_timeout(80)
        check(ok, 'quiz « %s » : lancement et questions' % name)
        pg.evaluate("document.querySelector('.quiz:not([hidden]) .x').click()"); pg.wait_for_timeout(150)

    kk = [(n, k) for n, k in KDS if k['has']]
    kx = pg.evaluate("() => { const v = JSON.parse(document.getElementById('vocab-data').textContent).filter(x => x.c === 'Keigo'); return [v.length, v.filter(x => x.ex && x.ex[0] && x.ex[1]).length]; }")
    check(kx[0] >= 90 and kx[0] == kx[1], 'vocabulaire Keigo : phrase d’exemple pour chaque expression %s' % kx)
    cqk = [k for n, k in KDS if n == 'Quiz compteurs']
    check(len(cqk) >= 3 and all(k['ex'] and k['cd'] and k['nc'] >= 4 for k in cqk), 'réponses compteurs : phrase d’exemple + menu déroulant des lectures (%d réponses)' % len(cqk))
    cx = pg.evaluate("""() => { const d = JSON.parse(document.getElementById('counter-data').textContent); let n = 0, ok = 0; const ids = d.reads.map(r => 'r:' + r.k); d.counters.forEach(c => { if (c.k !== 'つ') ids.push('c:' + c.k); c.ex.forEach(w => ids.push('w:' + w[0])); }); ids.forEach(i => { n++; const e = d.exs[i]; if (e && e.length >= 2 && e[0][0] !== e[1][0]) ok++; }); return [n, ok]; }""")
    check(cx[0] == cx[1] and cx[0] > 300, 'chaque élément du quiz compteurs a 2 phrases d’exemple différentes %s' % cx)
    # phrase en kana sous chaque exemple : présente, sans kanji ni chiffre, et jours du mois corrects
    ck = pg.evaluate("""() => { const K = /[一-鿿々]/, d = JSON.parse(document.getElementById('counter-data').textContent), kd = JSON.parse(document.getElementById('kanji-data').textContent); let bad = 0, n = 0;
      Object.keys(d.exs).forEach(k => d.exs[k].forEach(e => { n++; if (!e[2] || K.test(e[2]) || /[0-9]/.test(e[2])) bad++; }));
      let kb = 0, kn = 0; kd.forEach(x => x.kw.forEach(w => { if (w[4]) { kn++; if (w[4][2] && (K.test(w[4][2]) || /[0-9]/.test(w[4][2]))) kb++; } }));
      const f = (k, i) => (d.exs[k] || [[]])[i][2] || '';
      return [n, bad, kn, kb, f('r:1日', 0), f('r:19日', 0), f('r:20日', 0), f('r:24日', 0)]; }""")
    check(ck[0] > 700 and ck[1] == 0 and ck[2] > 10000 and ck[3] == 0, 'phrases en kana : compteurs complets, aucun kanji ni chiffre restant %s' % ck[:4])
    check('ついたち' in ck[4] and 'じゅうくにち' in ck[5] and 'はつか' in ck[6] and 'にじゅうよっか' in ck[7], 'phrases en kana : jours du mois (1, 19, 20, 24) lus correctement %s' % ck[4:])
    check(len(kk) >= 8 and all(k['det'] and k['sp'] >= 1 for n, k in kk) and all(not k['det'] for n, k in KDS if not k['has'] and not k['fbk']), 'réponse contenant un kanji : rubrique « Détails » dans tous les quiz (%d réponses, quiz : %s)' % (len(kk), [(n, k) for n, k in KDS if (k['has'] and not (k['det'] and k['sp'] >= 1)) or (not k['has'] and k['det'] and not k['fbk'])][:4]))
    print('Statistiques des quiz')
    dayn = lambda: pg.evaluate("(JSON.parse(localStorage.getItem('jp-state')).day||{}).n||0")
    pg.click('#tabbar [data-tab=quiz]'); pg.wait_for_timeout(200)
    names = pg.evaluate("[...document.querySelectorAll('.quizlist .quizcard')].map(e=>e.querySelector('.qc-t').firstChild.textContent)")
    for k, name in enumerate(names):
        if 'général' in name or name == 'Yokai': continue
        pg.evaluate("document.querySelectorAll('.quizlist .quizcard')[%d].click()" % k); pg.wait_for_timeout(250)
        Q = '.quiz:not([hidden])'
        pg.evaluate("document.querySelector('%s .q-body').scrollTop = 400" % Q)
        pg.evaluate("document.querySelector('%s .qstat-btn').click()" % Q); pg.wait_for_timeout(200)
        top = pg.evaluate("document.querySelector('%s .q-body').scrollTop" % Q)
        extra = pg.evaluate("document.querySelectorAll('%s .q-stats .pg-card').length" % Q)
        check(top == 0 and extra >= 1, '« %s » : stats en haut de page, avec avancement (scroll=%s)' % (name, top))
        pg.evaluate("document.querySelector('%s .x').click()" % Q); pg.wait_for_timeout(150)
    n0 = dayn()
    pg.evaluate("[...document.querySelectorAll('.quizlist .quizcard')].filter(e=>e.textContent.includes('général'))[0].click()"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('.quiz:not([hidden]) .qgo').click()"); pg.wait_for_timeout(300)
    for _ in range(3):
        pg.evaluate("document.querySelector('.quiz:not([hidden]) .qopt').click()"); pg.wait_for_timeout(80)
        pg.evaluate("(document.querySelector('.quiz:not([hidden]) .q-fb .qgo')||{click(){}}).click()"); pg.wait_for_timeout(80)
    check(dayn() - n0 == 3, 'quiz général : 3 réponses = +3 au compteur du jour (%d)' % (dayn() - n0))
    pg.evaluate("document.querySelector('.quiz:not([hidden]) .x').click()"); pg.wait_for_timeout(150)
    # la géographie est bien sauvegardée après rechargement
    pg.reload(); pg.wait_for_timeout(800)
    gq = pg.evaluate("Object.keys(JSON.parse(localStorage.getItem('jp-state')).gq||{}).length")
    check(gq > 0, 'progression géographie conservée après rechargement (%d)' % gq)

    print('Tri des plus ratés')
    import json as _j
    kq = {k: {'n': n, 'st': 0, 'w': True, 'x': x} for k, (x, n) in zip('一二三四五六七八', [(2, 2), (1, 5), (2, 4), (1, 1), (2, 3), (1, 2), (3, 3), (1, 3)])}
    st0 = pg.evaluate("localStorage.getItem('jp-state')")
    pg.evaluate("s=>localStorage.setItem('jp-state',s)", _j.dumps(dict(_j.loads(st0), kq=kq))); pg.reload(); pg.wait_for_timeout(800)
    pg.click('#tabbar [data-tab=quiz]'); pg.evaluate("document.querySelectorAll('.quizlist .quizcard')[0].click()"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('.quiz:not([hidden]) .qstat-btn').click()"); pg.wait_for_timeout(300)
    order = pg.evaluate("[...document.querySelectorAll('.quiz:not([hidden]) .q-miss .qs-cnt')].map(e=>e.textContent)")
    check(order == ['3 / 3', '2 / 2', '2 / 3', '2 / 4', '1 / 1', '1 / 2', '1 / 3', '1 / 5'], 'ordre erreurs puis taux : %s' % order)
    check(pg.evaluate("document.querySelectorAll('.quiz:not([hidden]) .q-stats > .q-miss-list .q-miss').length") == 5 and pg.evaluate("!!document.querySelector('.quiz:not([hidden]) details.q-more')"), '5 visibles + menu déroulant pour le reste')
    pg.evaluate("document.querySelector('.quiz:not([hidden]) .x').click()"); pg.wait_for_timeout(150)
    pg.evaluate("s=>localStorage.setItem('jp-state',s)", st0); pg.reload(); pg.wait_for_timeout(800)

    print('Traduction des formes verbales')
    pg.click('#tabbar [data-tab=quiz]'); pg.wait_for_timeout(200)
    pg.evaluate("[...document.querySelectorAll('.quizlist .quizcard')].filter(e=>e.textContent.includes('conjugaison'))[0].click()"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('.quiz:not([hidden]) .qgo').click()"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('.quiz:not([hidden]) .qopt').click()"); pg.wait_for_timeout(200)
    res = []
    for _q in range(25):
        pg.evaluate("document.querySelector('.quiz:not([hidden]) .qopt') && document.querySelector('.quiz:not([hidden]) .qopt').click()"); pg.wait_for_timeout(120)
        res.append(pg.evaluate("""() => { const q = document.querySelector('.quiz:not([hidden])'); const e = q.querySelector('.q-fb .vq-ex'); return [!!q.querySelector('#g-tr, #g-trb'), e ? [e.querySelector('.vq-exh').textContent, e.querySelector('.vq-exjp').textContent, e.querySelector('.vq-exfr').textContent, (e.querySelector('.vq-exk') || {}).textContent || ''] : null]; }"""))
        pg.evaluate("document.querySelector('.quiz:not([hidden]) #g-next') && document.querySelector('.quiz:not([hidden]) #g-next').click()"); pg.wait_for_timeout(120)
    check(not any(r[0] for r in res), 'bouton « Traduction » supprimé de la correction')
    okx = [r[1] for r in res if r[1]]
    check(len(okx) >= 21 and all(e[0] == 'Phrase modèle' and e[1] and e[2] and not re.search('[一-鿿]', e[3]) for e in okx), 'conjugaison : phrase modèle (JP + kana sans kanji + FR) dans la correction %s %s' % (len(okx), [e for e in okx if not (e[0] == 'Phrase modèle' and e[1] and e[2] and not re.search('[一-鿿]', e[3]))][:2]))
    pg.evaluate("document.querySelector('.quiz:not([hidden]) .x').click()"); pg.wait_for_timeout(150)
    # fiche « Conjuguer »
    pg.evaluate("document.querySelector('details.cjd[data-k=食べる]').open = true"); pg.wait_for_timeout(300)
    n_fr = pg.evaluate("document.querySelectorAll('details.cjd[data-k=食べる] .cj-fr').length")
    check(n_fr >= 15, 'fiche « Conjuguer » : %d traductions pour 食べる' % n_fr)
    tj = pg.evaluate("[...document.querySelectorAll('details.cjd[data-k=食べる] .cj-j')].map(e=>e.textContent)")
    need = ['食べさせられる', '食べさせられない', '食べたかった', '食べたくなかった', '食べてほしい', '食べないでほしい', '食べてほしくない', '食べてほしかった', '食べないでほしかった']
    check(all(n in tj for n in need), 'tableau « Conjuguer » : toutes les formes du quiz présentes (%s manquantes)' % [n for n in need if n not in tj])
    # couverture : chaque forme du quiz conjugaison a sa fiche dans Apprendre
    src_f = open(os.path.join(ROOT, 'src/js/05b-fiches-conjugaison.js'), encoding='utf-8').read()
    _html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    check(all(t in _html for t in ['たり — Énumération', '〜ましょうか — proposer de faire', 'Regret et obligation à l\'oral', 'Négatif, passé et poli — modèle 書く']), 'leçons ajoutées : たり, ましょうか, ばよかった/なきゃ, formes dérivées')
    ids = re.findall(r"^    cj\('(\w+)'", src_f, re.M)
    for need_id in ['cpass', 'takatta', 'takunakatta', 'hoshii', 'naihoshii', 'hoshikunai', 'hoshikatta', 'naihoshikatta', 'tari', 'mashouka', 'bayokatta', 'nakya']:
        check(need_id in ids and ("'" + need_id + "'") in src_f.split('var CJ_SUBS')[1], 'fiche %s présente et rattachée à une rubrique' % need_id)
    ex = pg.evaluate("[...document.querySelectorAll('details.cjd[data-k=食べる] .cj-fr')].slice(0,3).map(e=>e.textContent)")
    check(any('mange' in e for e in ex), 'exemple : %s' % ex)

    print('Objectif du jour')
    st = pg.evaluate("JSON.parse(localStorage.getItem('jp-state')).day")
    check(st and st['n'] >= 6, 'les réponses de quiz sont comptées (%s)' % st)
    pg.click('#tabbar [data-tab=home]'); pg.wait_for_timeout(200)
    check(pg.evaluate("!!document.querySelector('.nday .nd-bar i')"), 'carte objectif du jour sur l’accueil')
    check(pg.evaluate("(document.querySelector('.nday .nd-h span')||{}).textContent") .startswith('%d / 20' % min(st['n'], 20)), 'compteur affiché cohérent')

    print('Quiz vocabulaire : sous-rubriques')
    pg.click('#tabbar [data-tab=quiz]'); pg.wait_for_timeout(300)
    pg.evaluate("[...document.querySelectorAll('.quizlist .quizcard')].find(c=>/Quiz vocabulaire/.test(c.textContent)).click()"); pg.wait_for_timeout(400)
    check(pg.evaluate("!!document.querySelector('#v-sub')"), 'menu « Sous-rubriques » visible quand Vocabulaire est coché')
    pg.click('.quiz:not([hidden]) [data-n="0"]'); pg.wait_for_timeout(150)
    nAll = pg.evaluate("+document.querySelector('#v-go').textContent.match(/Lancer · (\\d+)/)[1]")
    pg.click('#v-sub summary'); pg.click('#v-sub [data-vsnone]'); pg.wait_for_timeout(200)
    n0 = pg.evaluate("+document.querySelector('#v-go').textContent.match(/Lancer · (\\d+)/)[1]")
    pg.click('#v-sub [data-vs="Vocabulaire:家族"]'); pg.click('.quiz:not([hidden]) [data-n="0"]'); pg.wait_for_timeout(200)
    n1 = pg.evaluate("+document.querySelector('#v-go').textContent.match(/Lancer · (\\d+)/)[1]")
    pg.click('#v-sub [data-vsall]'); pg.wait_for_timeout(200)
    check(pg.evaluate("document.querySelector('#v-sub').open") and n0 < n1 < nAll, 'sous-rubriques : aucune %d < Famille %d < toutes %d questions' % (n0, n1, nAll))
    pg.click('.quiz:not([hidden]) .x'); pg.wait_for_timeout(300)

    print('Quiz vocabulaire : exemples de verbes')
    pg.click('#tabbar [data-tab=quiz]'); pg.wait_for_timeout(300)
    pg.evaluate("[...document.querySelectorAll('.quizlist .quizcard')].find(c=>/Quiz vocabulaire/.test(c.textContent)).click()"); pg.wait_for_timeout(400)
    for _ in range(14):
        if not pg.evaluate("(() => { const b = [...document.querySelectorAll('.quiz:not([hidden]) [data-c]')].find(b => b.dataset.c !== 'Verbes' && b.classList.contains('on')); if (b) b.click(); return !!b; })()"): break
        pg.wait_for_timeout(80)
    if not pg.evaluate("document.querySelector('.quiz:not([hidden]) [data-c=Verbes]').classList.contains('on')"): pg.click('.quiz:not([hidden]) [data-c=Verbes]'); pg.wait_for_timeout(120)
    pg.click('#v-go'); pg.wait_for_timeout(300)
    vx = []
    for _ in range(6):
        if not pg.evaluate("!!document.querySelector('.quiz:not([hidden]) .qopt')"): break
        pg.evaluate("document.querySelector('.quiz:not([hidden]) .qopt').click()"); pg.wait_for_timeout(120)
        vx.append(pg.evaluate("() => { const f = document.querySelector('.quiz:not([hidden]) .q-fb'); return f ? [(f.querySelector('.vq-jp') || {}).textContent, f.querySelectorAll('.vq-exv .ex-s').length, f.querySelectorAll('.vq-exv .ex-jp').length && [...f.querySelectorAll('.vq-exv .ex-fr')].every(e => e.textContent.length > 3)] : null; }"))
        pg.evaluate("(document.querySelector('.quiz:not([hidden]) #v-next')||{click(){}}).click()"); pg.wait_for_timeout(100)
    vx = [v for v in vx if v]
    check(len(vx) >= 4 and sum(1 for v in vx if v[1] == 2 and v[2]) >= len(vx) - 1, 'quiz vocabulaire (verbes) : 2 phrases d’exemple JP + FR à temps différents sous la traduction %s' % vx)
    pg.click('.quiz:not([hidden]) .x'); pg.wait_for_timeout(300)

    print('Compte à rebours')
    pg.click('#tabbar [data-tab=home]'); pg.wait_for_timeout(200)
    check(pg.evaluate("!!document.querySelector('.ntrip [data-act=trip-set]')"), 'sans date : invitation à choisir la date')
    pg.click('#menu'); pg.wait_for_timeout(400)
    pg.fill('#trip-date', '2099-01-01'); pg.dispatch_event('#trip-date', 'change'); pg.wait_for_timeout(300)
    pg.click('#dr-close'); pg.wait_for_timeout(400)
    check(pg.evaluate("(document.querySelector('.ntrip .tr-n b')||{}).textContent||''").startswith('J-') and pg.evaluate("!!document.querySelector('.ntrip .tr-plane')"), 'date choisie : J-xxx et avion affichés')
    pg.click('#menu'); pg.wait_for_timeout(400); pg.click('#sw-trip'); pg.click('#dr-close'); pg.wait_for_timeout(400)
    check(pg.evaluate("!document.querySelector('.ntrip')"), 'option « masquer » : la carte disparaît')
    pg.click('#menu'); pg.wait_for_timeout(400); pg.click('#sw-trip'); pg.click('#trip-clear'); pg.click('#dr-close'); pg.wait_for_timeout(300)

    print('Mode « seulement mes ratés » sans raté')
    pg.evaluate("""() => { var s = JSON.parse(localStorage['jp-state']); ['kqc','vqc','gqc','gqc_c','gqc_p','cqc'].forEach(function (k) { if (s[k]) s[k].wrong = true; }); ['kq','vq','gq','gq_c','gq_p','cq'].forEach(function (k) { Object.keys(s[k] || {}).forEach(function (i) { s[k][i].w = false; s[k][i].x = 0; }); }); localStorage['jp-state'] = JSON.stringify(s); }""")
    for qi in range(6):
        pg.reload(); pg.wait_for_timeout(900)
        pg.evaluate("[...document.querySelectorAll('button.quizcard')][%d].click()" % qi); pg.wait_for_timeout(300)
        r = pg.evaluate("(() => { var q = document.querySelector('.quiz:not([hidden])'), sw = q.querySelector('button.sw[role=switch]'), go = [...q.querySelectorAll('button')].find(b => /^Lancer/.test(b.innerText)); return [sw && sw.getAttribute('aria-checked'), go && !go.disabled]; })()")
        check(r[0] == 'false' and r[1], 'quiz %d : aucun raté → mode ratés désactivé, lancement possible' % qi)
        pg.evaluate("document.querySelector('.quiz:not([hidden]) .x').click()"); pg.wait_for_timeout(200)

    print('Quiz : cibler les plus ratés')
    pg.reload(); pg.wait_for_timeout(900)
    pg.evaluate("""() => { var kd = JSON.parse(document.getElementById('kanji-data').textContent), s = JSON.parse(localStorage['jp-state']); s.kq = {}; s.kqc = { lv: ['N5','N4','N3'], types: ['k2s'], n: 25, wrong: false, top: 0 };
      kd.slice(0, 60).forEach(function (k, i) { s.kq[k.k] = { n: 20, st: 0, w: i < 3, x: 60 - i }; }); localStorage['jp-state'] = JSON.stringify(s); }""")
    pg.reload(); pg.wait_for_timeout(900)
    top25 = pg.evaluate("JSON.parse(document.getElementById('kanji-data').textContent).slice(0, 25).map(function (k) { return k.k; })")
    pg.evaluate("[...document.querySelectorAll('button.quizcard')].find(b => /quiz kanji/i.test(b.innerText)).click()"); pg.wait_for_timeout(300)
    pg.click('.quiz:not([hidden]) #q-wrong'); pg.wait_for_timeout(200)
    opts = pg.evaluate("[...document.querySelectorAll('.quiz:not([hidden]) .qmiss [data-top]')].map(b => b.dataset.top)")
    check(opts == ['0', '10', '25', '50', 'all'], 'options Top 10/25/50 affichées, Top 100 masquée (60 ratés) : %s' % opts)
    pg.click('.quiz:not([hidden]) [data-top="25"]'); pg.wait_for_timeout(200)
    check(pg.evaluate("[...document.querySelectorAll('.quiz:not([hidden]) button')].some(b => /^Lancer · 25 questions/.test(b.innerText))"), 'Top 25 : 25 questions proposées')
    pg.evaluate("[...document.querySelectorAll('.quiz:not([hidden]) button')].find(b => /^Lancer/.test(b.innerText)).click()"); pg.wait_for_timeout(300)
    got = []
    for _ in range(25):
        got.append((pg.evaluate("(document.querySelector('.quiz:not([hidden]) .q-big') || {innerText: ''}).innerText") or '').strip()[:1])
        pg.evaluate("(() => { var n = document.querySelector('.quiz:not([hidden]) #q-next'); if (n) n.click(); })()"); pg.wait_for_timeout(60)
    check(len(got) == 25 and all(k in top25 for k in got), 'Top 25 : toutes les questions portent sur les 25 plus ratés')
    pg.evaluate("document.querySelector('.quiz:not([hidden]) .x') && document.querySelector('.quiz:not([hidden]) .x').click()"); pg.wait_for_timeout(200)

    print('Carte : noms en kanji, kana ou rōmaji')
    r = pg.evaluate("""() => { var out = [], c = function () { return [].map.call(document.querySelectorAll('.jm-chip'), function (b) { return b.innerText.trim(); }).join('|'); };
      document.querySelector('.jm-svg .jm-p[data-n="京都"]').dispatchEvent(new MouseEvent('click', { bubbles: true }));
      ['k', 'a', 'r'].forEach(function (m) { document.querySelector('.jm-mode [data-ml="' + m + '"]').click(); out.push([c(), document.querySelector('#jm-sl').textContent, document.querySelector('#jm-card .jm-k').textContent, document.querySelector('.jm-t[data-r="kan"]').textContent]); });
      document.querySelector('.jm-mode [data-ml="k"]').click(); return out; }""")
    check(r[0][0].startswith('北海道|東北') and r[0][1] == '京都' and r[0][3] == '関東', 'carte en kanji')
    check(r[1][0].startswith('ほっかいどう|とうほく') and r[1][1] == 'きょうと' and r[1][3] == 'かんとう', 'carte en kana : régions, carte et étiquette')
    check(r[2][0].startswith('Hokkaidō|Tōhoku') and r[2][1] == 'Kyōto' and r[2][3] == 'Kantō', 'carte en rōmaji : régions, carte et étiquette')
    check(all(x[2] == '京都' for x in r), 'la fiche du bas ne change pas')

    print('Mode nuit : sélections renforcées')
    pg.evaluate("document.documentElement.setAttribute('data-theme', 'dark')")
    pg.evaluate("[...document.querySelectorAll('button.quizcard')].find(b => /quiz kanji/i.test(b.innerText)).click()"); pg.wait_for_timeout(300)
    r = pg.evaluate("(() => { var c = document.querySelector('.quiz:not([hidden]) .qchip.on'), st = getComputedStyle(c), af = getComputedStyle(c, '::before'); return [st.backgroundColor, st.color, af.content]; })()")
    check(r[0] == 'rgb(179, 166, 144)' and r[1] == 'rgb(28, 21, 16)' and '✓' in r[2], 'pastille sélectionnée : fond clair, texte sombre, coche (%s)' % r)
    pg.evaluate("document.querySelector('.quiz:not([hidden]) .x').click()"); pg.wait_for_timeout(200)
    pg.evaluate("document.documentElement.setAttribute('data-theme', 'light')")

    print('Ma progression')
    pg.click('#tabbar [data-tab=home]'); pg.wait_for_timeout(200)
    pg.click('.nstats'); pg.wait_for_timeout(300)
    check('progression' in title().lower(), 'page « Ma progression » ouverte')
    check(pg.evaluate("document.querySelectorAll('.pg-card').length") == 6 and pg.evaluate("document.querySelectorAll('.pg-week:not(.pg-mini) .pg-d').length") == 7, '6 quiz et 7 jours affichés')
    check(pg.evaluate("document.querySelectorAll('.pg-det .pg-sub').length") == 6 and pg.evaluate("!document.querySelector('.pg-det').open"), 'volet « Détails par quiz » : 6 graphiques, replié par défaut')
    check(pg.evaluate("document.querySelector('.pg-sum b').textContent") != '0', 'réponses totales comptées')
    pg.click('#tb-back'); pg.wait_for_timeout(300)
    check('Référence' in title() or 'REF' in title().upper(), 'retour à l’accueil')

    print('Records')
    rc0 = pg.evaluate("(() => { var r = JSON.parse(localStorage.getItem('jp-state')).rc; return [Object.keys(r.cnt).length, Object.values(r.cnt).reduce((a, b) => a + b, 0)]; })()")
    check(rc0[0] == 6 and rc0[1] > 0, 'compteurs de records cumulés par type (%s)' % rc0)
    check(pg.evaluate("!!document.querySelector('#tb-rec') && document.querySelector('#tb-rec').nextElementSibling.id === 'menu'"), 'bouton trophée à côté de l’engrenage')
    pg.click('#tb-rec'); pg.wait_for_timeout(300)
    check('records' in title().lower(), 'page « Records » ouverte')
    check(pg.evaluate("document.querySelectorAll('.rc-row').length") == 6 and pg.evaluate("document.querySelectorAll('.rc-row svg.rc-cup').length") == 6, '6 types de quiz, chacun avec sa coupe')
    check(pg.evaluate("document.querySelectorAll('.rc-spd > div').length") == 4 and pg.evaluate("document.querySelectorAll('.rc-grid > div').length") == 7, 'séries, meilleure journée, 4 tranches de rapidité')
    shown = pg.evaluate("+document.querySelector('.rc-hero b').textContent.replace(/\\s| /g, '')")
    check(shown == rc0[1], 'total affiché = total enregistré (%s)' % shown)
    st0 = pg.evaluate("localStorage.getItem('jp-state')")
    fake = _j.loads(st0); fake['rc'].update({'bestRun': 37, 'bestStrk': 9, 'bd': {'p': 95.5, 'n': 40, 'd': '2026-10-01'}, 'big': {'n': 321, 'd': '2026-10-04'}, 'days': 12, 'spd': {'10': {'t': 84, 'd': '2026-10-02'}}}); fake['kq'] = {k['k']: {'n': 3, 'st': 3, 'w': False} for k in _j.loads(pg.evaluate("document.getElementById('kanji-data').textContent"))[:2100]}
    pg.evaluate("s=>localStorage.setItem('jp-state',s)", _j.dumps(fake)); pg.reload(); pg.wait_for_timeout(800)
    pg.click('#tb-rec'); pg.wait_for_timeout(300)
    txt = pg.evaluate("document.querySelector('.rc').innerText")
    _base = pg.evaluate("""() => { const J = id => JSON.parse(document.getElementById(id).textContent); const G = J('grammar-data'); let raw = 0; G.verbs.forEach(v => raw += Object.keys(v.f).length); return raw + J('kanji-data').length + J('vocab-data').length + G.parts.length; }""")
    _nt = int(re.search(r'sur\s+([\d\s\u202f\u00a0]+)', txt).group(1).replace('\u202f', '').replace('\u00a0', '').replace(' ', '').strip() or 0)
    check(_nt > _base + 1000, 'records : le total tient compte des formes dérivées de conjugaison (%d > %d + 1000)' % (_nt, _base))
    check('37' in txt and '95,5 %' in txt and '1 min 24 s' in txt and '321' in txt and 'palier maximum atteint' in txt and '84 % maîtrisé' in txt, 'records affichés (série, meilleure journée, rapidité, palier de coupe)')
    pg.evaluate("s=>localStorage.setItem('jp-state',s)", st0); pg.reload(); pg.wait_for_timeout(800)
    pg.click('#tb-rec'); pg.wait_for_timeout(200); pg.click('#tb-back'); pg.wait_for_timeout(300)
    check('Référence' in title() or 'REF' in title().upper(), 'retour depuis les records')

    print('Fiches de tous les temps')
    pg.click('#tabbar [data-tab=learn]'); pg.wait_for_timeout(200)
    pg.click('.npole[data-p=gram]'); pg.wait_for_timeout(200)
    pg.evaluate("[...document.querySelectorAll('.nsec')].find(b => b.dataset.sj === '動詞').click()"); pg.wait_for_timeout(300)
    check(pg.evaluate("(() => { const d = document.querySelector('main > details.sec.cur .ndeck'), q = document.querySelector('main > details.sec.cur .nquiz'); return !!d && !!q && d.nextElementSibling === q; })()"), 'bouton « Fiches de tous les temps » juste au-dessus du quiz')
    pg.evaluate("document.querySelector('main > details.sec.cur .ndeck').click()"); pg.wait_for_timeout(300)
    nprog = pg.evaluate("(() => { const d = document.querySelector('.deck'); return [!d.hidden, +d.querySelector('.prog').textContent.split('/')[1], d.querySelector('.ttl').textContent, d.querySelector('#card .flab') ? d.querySelector('#card .flab').textContent : '']; })()")
    check(nprog[0] and nprog[1] == 36 and 'tous les temps' in nprog[2] and nprog[3] != '', 'paquet de fiches regroupées ouvert (%s)' % nprog)
    pg.evaluate("document.querySelector('.deck #card').click()"); pg.wait_for_timeout(100)
    check(pg.evaluate("document.querySelectorAll('.deck #card .back > div').length") == 8 and pg.evaluate("[...document.querySelectorAll('.deck #card .back b')].map(b => b.textContent.slice(0, 5)).join()").startswith('Sens,Conte,Group,Group,Irrég,Exemp'), 'la fiche se retourne : 8 rubriques uniformes (sens, contexte, groupes, exemple, lecture, traduction)')
    pg.evaluate("document.querySelector('.deck .x').click()"); pg.wait_for_timeout(300)
    check(pg.evaluate("document.querySelector('.deck').hidden"), 'paquet fermé')
    sub5 = pg.evaluate("""() => { const s = document.querySelector('main > details.sec.cur'), d = [...s.querySelectorAll(':scope > .sec-body > details.sub')].find(x => x.querySelector('summary').firstChild.textContent.trim().startsWith('て —')), b = d && d.querySelector('.deckbtn'); if (!b) return [0, '']; b.click(); const k = document.querySelector('.deck'); const r = [+k.querySelector('.prog').textContent.split('/')[1], k.querySelector('.ttl').textContent]; k.querySelector('.x').click(); return r; }""")
    check(sub5[0] == 7 and 'Forme' in sub5[1], 'sous-rubrique « て » : paquet de fiches uniformes (%s)' % sub5)
    pg.click('#tabbar [data-tab=home]'); pg.wait_for_timeout(300)

    print('Réponses non évidentes')
    leak = pg.evaluate("""() => { const v = JSON.parse(document.getElementById('vocab-data').textContent);
        const strip = s => String(s).replace(/\\s*[（(][^）)]*[぀-ヿ㐀-鿿][^）)]*[）)]/g, '').trim();
        const all = []; (function w(o){ if (Array.isArray(o)) o.forEach(w); else if (o && typeof o === 'object') { if (typeof o.fr === 'string') all.push(o.fr); Object.values(o).forEach(w); } })(v);
        return all.filter(f => !strip(f)).length; }""")
    check(leak == 0, 'aucune traduction française vide une fois les indices japonais retirés (%s)' % leak)

    print('Outils : exemples d’utilisation')
    ox = pg.evaluate("""() => { const v = JSON.parse(document.getElementById('vocab-data').textContent).filter(x => x.g.startsWith('Outils:')); return [v.length, v.filter(x => !x.ex || !x.ex[0] || !x.ex[1]).length]; }""")
    check(ox[0] >= 141 and ox[1] == 0, 'chaque mot Outils a un exemple (%s)' % ox)

    print('Vocabulaire : réponses lisibles')
    vx4 = pg.evaluate("""() => { const v = JSON.parse(document.getElementById('vocab-data').textContent); return [v.filter(x => /⚠/.test(x.fr)).map(x => x.jp), v.filter(x => x.g === 'Temps:月' && /^\\d+$|^1er$/.test(x.fr)).length, v.filter(x => x.g === 'Temps:時刻' && /^\\d+h$/.test(x.fr)).length]; }""")
    vx5 = pg.evaluate("""() => JSON.parse(document.getElementById('vocab-data').textContent).filter(x => x.g === 'Adjectifs:Conjugaison' && (/·|adjectif en/.test(x.fr) || / /.test(x.jp.replace(' / ', '')))).map(x => x.jp)""")
    check(vx5 == [], "conjugaison des adjectifs : réponses en français lisible, sans étiquette · ni espaces dans le japonais %s" % vx5)
    check(vx4[0] == [] and vx4[1] == 0 and vx4[2] == 0, 'aucune réponse de vocabulaire avec ⚠ ni réduite à un chiffre (« 7 ⚠ », « 7h ») %s' % vx4)

    print('Vocabulaire / Adjectifs : exemples partout')
    vx2 = pg.evaluate("""() => { const v = JSON.parse(document.getElementById('vocab-data').textContent).filter(x => /^(Vocabulaire|Adjectifs):/.test(x.g)); const bad = v.filter(x => !x.ex || !x.ex[0] || !x.ex[1] || (/[一-鿿]/.test(x.ex[0]) && !x.ex[2])); const kj = v.filter(x => x.ex && x.ex[2] && /[一-鿿]/.test(x.ex[2])); return [v.length, bad.length, kj.length, bad.slice(0, 5).map(x => x.jp)]; }""")
    check(vx2[0] >= 1000 and vx2[1] == 0 and vx2[2] == 0, 'chaque mot Vocabulaire et Adjectifs a un exemple JP + FR (+ kana sans kanji quand la phrase contient des kanji) (%s)' % vx2)
    vx3 = pg.evaluate("""() => { const v = JSON.parse(document.getElementById('vocab-data').textContent).filter(x => /^Vocabulaire:/.test(x.g) && x.ex); return v.filter(x => !x.ex[0].includes(x.jp.replace(/[〜~]/g, '').slice(0, 1))).length; }""")
    check(vx3 == 0, 'les exemples contiennent bien le mot ou sa première lettre (%s)' % vx3)

    print('Listes de kanji complètes')
    kc = pg.evaluate("""() => { const d = JSON.parse(document.getElementById('kanji-data').textContent); const c = {}; d.forEach(x => c[x.l] = (c[x.l] || 0) + 1);
        return [c.N5, c.N4, c.N3, c.N2, d.length - new Set(d.map(x => x.k)).size, d.filter(x => !x.kw.length || !x.s).length, '駅少多店世事発局機'.split('').filter(k => !d.some(x => x.k === k)).length]; }""")
    kv = pg.evaluate("""() => { const ks = new Set(JSON.parse(document.getElementById('kanji-data').textContent).map(x => x.k)); const v = JSON.parse(document.getElementById('vocab-data').textContent); const m = new Set(); v.forEach(x => [...x.jp].forEach(c => { if (c >= '一' && c <= '鿿' && !ks.has(c)) m.add(c); })); return [...m].join(''); }""")
    km = pg.evaluate("""() => { const c = [...document.querySelectorAll('table.stack-kanji td[data-label="Mots clés"]')], rows = c;
        const nw = c.map(x => x.querySelectorAll(':scope > .kws > .kw').length);
        return [rows.length, c.filter(x => x.querySelector('details.kmore > summary')).length, c.filter(x => x.querySelector('ruby rt')).length, nw.filter(n => n >= 3).length, c.filter(x => /＋/.test(x.textContent)).length]; }""")
    check(km[0] == 2504 and km[1] >= 1800 and km[2] >= 2400 and km[3] >= 2250 and km[4] == 0, 'mots clés : lecture au-dessus des mots, 3 mots visibles, « + » pour plus d’exemples %s' % km)
    check(kv == '', 'tout kanji du vocabulaire figure dans les listes N5 à N1 (%s)' % kv)
    check(kc[0] == 103 and kc[1] == 181 and kc[2] >= 340 and kc[3] >= 350 and kc[4] == 0 and kc[5] == 0 and kc[6] == 0, 'kanji N5 à N2 complets, sans doublon, avec sens et mots %s' % kc)
    n1 = pg.evaluate("""() => { const d = JSON.parse(document.getElementById('kanji-data').textContent), n1 = d.filter(x => x.l === 'N1'); const sec = [...document.querySelectorAll('.sec.cur .nsub')];
        return [n1.length, new Set(n1.map(x => x.g)).size, n1.filter(x => !x.kw.length || !x.s).length, '嵐刀霧紡彗柚搾芹磯凱剝頰'.split('').filter(k => !n1.some(x => x.k === k) && !d.some(x => x.k === k)).length]; }""")
    check(n1[0] >= 1400 and n1[1] >= 10 and n1[2] == 0 and n1[3] == 0, 'liste N1 : kanji, rubriques, sens et mots présents %s' % n1)

    print('Quiz kanji : niveau N1')
    pg.reload(); pg.wait_for_timeout(900)
    pg.evaluate("[...document.querySelectorAll('button.quizcard')].find(b => /quiz kanji/i.test(b.innerText)).click()"); pg.wait_for_timeout(300)
    lv = pg.evaluate("[...document.querySelectorAll('.quiz:not([hidden]) #q-lv button')].map(b => b.innerText.replace(/\\s+/g, ' ').trim())")
    check(len(lv) == 6 and lv[0].startswith('N5') and lv[3].startswith('N2') and lv[4].startswith('N1') and lv[5].startswith('Tous'), 'quiz kanji : puces de niveau N5 à N1 + Tous %s' % lv)
    pg.click('.quiz:not([hidden]) [data-lv="ALL"]'); pg.wait_for_timeout(200)
    lv2 = pg.evaluate("[...document.querySelectorAll('.quiz:not([hidden]) #q-lv button')].map(b => b.classList.contains('on') || b.getAttribute('aria-pressed') === 'true')")
    check(len(lv2) == 6 and all(lv2), 'quiz kanji : « Tous » sélectionne les 5 niveaux %s' % lv2)
    pg.evaluate("[...document.querySelectorAll('.quiz:not([hidden]) button')].find(b => /^Lancer/.test(b.innerText)).click()"); pg.wait_for_timeout(300)
    big = pg.evaluate("(document.querySelector('.quiz:not([hidden]) .q-big') || {innerText: ''}).innerText.trim()")
    check(len(big) > 0, 'quiz kanji tous niveaux : une question s’affiche')
    pg.evaluate("document.querySelector('.quiz:not([hidden]) .x').click()"); pg.wait_for_timeout(200)

    print('Quiz kanji : lecture → kanji')
    pg.evaluate("[...document.querySelectorAll('button.quizcard')].find(b => /quiz kanji/i.test(b.innerText)).click()"); pg.wait_for_timeout(300)
    pg.click('.quiz:not([hidden]) [data-lv="ALL"]'); pg.wait_for_timeout(200)
    for _ in range(8):   # l'écran se redessine à chaque clic : un chip par tour
        pg.evaluate("(() => { const b = [...document.querySelectorAll('.quiz:not([hidden]) [data-t]')].find(b => (b.dataset.t === 'on2k' || b.dataset.t === 'kun2k') !== b.classList.contains('on')); if (b) b.click(); })()"); pg.wait_for_timeout(120)
    has_l2k = pg.evaluate("document.querySelectorAll('.quiz:not([hidden]) [data-t=\"on2k\"], .quiz:not([hidden]) [data-t=\"kun2k\"]').length") == 2
    check(has_l2k, 'quiz kanji : types « Lecture On → kanji » et « Lecture Kun → kanji » proposés')
    pg.evaluate("[...document.querySelectorAll('.quiz:not([hidden]) button')].find(b => /^Lancer/.test(b.innerText)).click()"); pg.wait_for_timeout(300)
    lk = []
    for _ in range(40):
        r = pg.evaluate("""() => { const q = document.querySelector('.quiz:not([hidden]) .q-card'); if (!q) return null; const big = q.querySelector('.q-big'); if (!big) return null;
            const o = [...document.querySelectorAll('.quiz:not([hidden]) .qopt')].map(b => b.textContent.trim());
            const KD = JSON.parse(document.getElementById('kanji-data').textContent), by = {}; KD.forEach(x => by[x.k] = x);
            const rd = c => (c || '').split(/[・･]/).map(p => p.trim()).filter(Boolean).flatMap(p => [p.replace(/[()（）]/g, ''), p.replace(/[(（][^)）]*[)）]/g, '')]);
            const ask = q.querySelector('.q-ask').textContent, f = /On/.test(ask) ? 'on' : 'kun', rq = rd(big.textContent);
            const own = o.filter(k => by[k] && rd(by[k][f]).some(z => rq.indexOf(z) >= 0));
            const full = o.filter(k => by[k] && by[k][f] && by[k][f].replace(/\s/g, '') === big.textContent.replace(/\s/g, ''));
            return { ask, big: big.textContent, o, own, full }; }""")
        if not r: break
        lk.append(r)
        pg.evaluate("document.querySelector('.quiz:not([hidden]) .qopt').click()"); pg.wait_for_timeout(50)
        pg.evaluate("(document.querySelector('.quiz:not([hidden]) #q-next') || {click(){}}).click()"); pg.wait_for_timeout(50)
    check(len(lk) >= 20 and all(r['ask'].startswith('À quel kanji') and len(r['o']) == 4 and all(re.match(r'^[\u4e00-\u9fff\u3005]$', k) for k in r['o']) for r in lk),
          'lecture → kanji : question + 4 kanji %s' % (lk[:1],))
    check(all(len(r['own']) == 1 and len(r['full']) == 1 for r in lk), 'lecture → kanji : une seule bonne réponse (aucune autre proposition ne partage une lecture) %s' % [r for r in lk if len(r['own']) != 1][:2])
    check(any('On' in r['ask'] for r in lk) and any('Kun' in r['ask'] for r in lk), 'lecture → kanji : On et Kun tirés')
    pg.evaluate("document.querySelector('.quiz:not([hidden]) .x').click()"); pg.wait_for_timeout(200)

    print('Quiz kanji : lecture → mot')
    pg.evaluate("[...document.querySelectorAll('button.quizcard')].find(b => /quiz kanji/i.test(b.innerText)).click()"); pg.wait_for_timeout(300)
    pg.click('.quiz:not([hidden]) [data-lv="ALL"]'); pg.wait_for_timeout(200)
    for _ in range(12):   # seul « Lecture → mot » reste coché (un chip par tour : l'écran se redessine)
        pg.evaluate("(() => { const b = [...document.querySelectorAll('.quiz:not([hidden]) [data-t]')].find(b => (b.dataset.t === 'r2w') !== b.classList.contains('on')); if (b) b.click(); })()"); pg.wait_for_timeout(120)
    has_r2w = pg.evaluate("!![...document.querySelectorAll('.quiz:not([hidden]) [data-t=\"r2w\"]')].find(b => /Lecture → mot/.test(b.innerText))")
    check(has_r2w, 'quiz kanji : type « Lecture → mot » proposé séparément')
    pg.evaluate("[...document.querySelectorAll('.quiz:not([hidden]) button')].find(b => /^Lancer/.test(b.innerText)).click()"); pg.wait_for_timeout(300)
    rw = []
    for _ in range(40):
        r = pg.evaluate("""() => { const q = document.querySelector('.quiz:not([hidden]) .q-card'); if (!q) return null; const big = q.querySelector('.q-big'); if (!big) return null;
            const o = [...document.querySelectorAll('.quiz:not([hidden]) .qopt')].map(b => b.textContent.trim());
            const KD = JSON.parse(document.getElementById('kanji-data').textContent), rd = {}, who = {};
            KD.forEach(x => x.kw.forEach(w => { rd[w[0]] = w[1]; (who[w[1]] = who[w[1]] || {})[w[0]] = 1; }));
            const R = big.textContent.trim(), same = o.filter(w => rd[w] === R), homo = Object.keys(who[R] || {}).length > 1;
            const sens = q.querySelector('.r2w-sens');
            return { ask: q.querySelector('.q-ask').textContent, R, o, same, homo, sens: sens ? sens.textContent : '', hasKana: /^[ぁ-ゟ゠-ヿー]+$/.test(R) }; }""")
        if not r: break
        rw.append(r)
        pg.evaluate("(() => { const R = %s; const KD = JSON.parse(document.getElementById('kanji-data').textContent), rd = {}; KD.forEach(x => x.kw.forEach(w => rd[w[0]] = w[1])); [...document.querySelectorAll('.quiz:not([hidden]) .qopt')].find(b => rd[b.textContent.trim()] === R).click(); })()" % json.dumps(r['R'])); pg.wait_for_timeout(50)
        rw[-1]['good'] = pg.evaluate("document.querySelectorAll('.quiz:not([hidden]) .qopt.good').length") == 1 and pg.evaluate("!!document.querySelector('.quiz:not([hidden]) .q-fb.good .fbw')")
        pg.evaluate("(document.querySelector('.quiz:not([hidden]) #q-next') || {click(){}}).click()"); pg.wait_for_timeout(50)
    check(len(rw) >= 20 and all(r['ask'] == 'Quel est ce mot ?' and r['hasKana'] and len(r['o']) == 4 and all(re.search('[\u4e00-\u9fff]', w) for w in r['o']) for r in rw), 'lecture → mot : lecture en kana + 4 mots en kanji %s' % (rw[:1],))
    check(all(len(r['same']) == 1 for r in rw), 'lecture → mot : une seule bonne réponse (aucun homophone parmi les propositions) %s' % [r for r in rw if len(r['same']) != 1][:2])
    check(all(r['good'] for r in rw), 'lecture → mot : la bonne réponse est validée et la correction montre le mot')
    check(all(bool(r['sens']) == r['homo'] for r in rw) and any(r['homo'] for r in rw), 'lecture → mot : sens affiché seulement quand la lecture est ambiguë (%d questions ambiguës)' % sum(r['homo'] for r in rw))
    pg.evaluate("document.querySelector('.quiz:not([hidden]) .x').click()"); pg.wait_for_timeout(200)

    print('Quiz kanji : ampoule des lectures')
    sg = pg.evaluate("""() => { const d = JSON.parse(document.getElementById('kanji-data').textContent); let w = 0, s = 0; d.forEach(x => x.kw.forEach(k => { w++; if (k[3]) s++; })); const m = d.find(x => x.k === '満').kw.find(k => k[0] === '満室'); return [w, s, m && m[3]]; }""")
    check(sg[1] / sg[0] > 0.9 and sg[2] == 'まん|しつ', 'découpage des lectures par kanji : >90 %% des mots, 満室 = まん|しつ %s' % sg)
    pg.evaluate("[...document.querySelectorAll('button.quizcard')].find(b => /quiz kanji/i.test(b.innerText)).click()"); pg.wait_for_timeout(300)
    pg.click('.quiz:not([hidden]) [data-lv="ALL"]'); pg.wait_for_timeout(200)
    pg.evaluate("[...document.querySelectorAll('.quiz:not([hidden]) button')].find(b => /^Mots$/.test(b.innerText.trim()))?.click()"); pg.wait_for_timeout(150)
    pg.evaluate("[...document.querySelectorAll('.quiz:not([hidden]) button')].find(b => /^Lancer/.test(b.innerText)).click()"); pg.wait_for_timeout(300)
    amp = []; dets = []; cmp_ = []; cmp_ = []; spk = None
    for _ in range(40):
        info = pg.evaluate("""() => { const q = document.querySelector('.quiz:not([hidden]) .q-card'); if (!q) return null; const w = q.querySelector('.q-big.word'); if (!w) return null;
            const h = q.querySelector('.qhint'); const n = [...w.textContent].filter(c => /[\\u4e00-\\u9fff\\u3005]/.test(c)).length; const t = w.querySelector('b'); return { ask: q.querySelector('.q-ask').textContent, n, hint: h ? h.dataset.k : null, tk: t ? t.textContent : '', lv: (q.querySelector(':scope > .lvp') || {}).textContent || '' }; }""")
        if info and 'lit ce mot' in info['ask']:
            amp.append(info)
        if not pg.evaluate("!!document.querySelector('.quiz:not([hidden]) .qopt')"): break
        pg.evaluate("document.querySelector('.quiz:not([hidden]) .qopt').click()"); pg.wait_for_timeout(60)
        pg.evaluate("document.querySelector('.quiz:not([hidden]) .qopt').click()"); pg.wait_for_timeout(60)
        if info and 'lit ce mot' in info['ask']:
            dt = pg.evaluate("""() => { const d = document.querySelector('.quiz:not([hidden]) details.fbd'); if (!d) return null; return [d.querySelectorAll('.fbd-k').length, d.querySelectorAll('.fbd-k .fbi b').length, d.querySelectorAll('.fbd-k .qsay2').length, d.querySelector('.fbd-k .fbk').textContent, (document.querySelector('.q-fb > .fbkr .lvp') || {}).textContent || '', (d.querySelector('.fbd-k .lvp') || {}).textContent || '', (document.querySelector('.q-fb .fbw .fbex-j') || {}).textContent || '', (document.querySelector('.q-fb .fbw .fbex-f') || {}).textContent || '', (document.querySelector('.q-fb .fbw .fbex-k') || {}).textContent || '']; }""")
            dets.append((info['n'], dt))
            cmp_.append(pg.evaluate("() => { const f = document.querySelector('.quiz:not([hidden]) .q-fb'); return [f.querySelectorAll('.fbwr').length, f.querySelectorAll('.fbwl > b').length, f.querySelectorAll('details.fbc').length, f.querySelectorAll('details.fbc .fbcc b').length, f.querySelectorAll('.fbi .fbwr, .fbi details').length]; }"))
            if info['n'] >= 2 and not spk:
                spk = pg.evaluate("""() => new Promise(r => { window.__said = []; window.SpeechSynthesisUtterance = function (t) { window.__said.push(t); }; speechSynthesis.speak = () => {}; speechSynthesis.cancel = () => {};
                    const f = document.querySelector('.quiz:not([hidden]) .q-fb'), m = f.querySelector(':scope > .fbkr .kspk'), d = f.querySelectorAll('details.fbd .kspk');
                    const want = a => JSON.parse(a.dataset.say); const w1 = want(m); m.click();
                    setTimeout(() => { const s1 = window.__said.slice(); window.__said = []; d[0].click(); setTimeout(() => r({ n: d.length, w1, s1, w2: want(d[0]), s2: window.__said.slice(), bottom: !!f.querySelector('.fbb #q-say') }), 700); }, 700); })""")
        pg.evaluate("(document.querySelector('.quiz:not([hidden]) #q-next') || [...document.querySelectorAll('.quiz:not([hidden]) button')].find(b => /Suivant|Continuer|Résultat/.test(b.innerText)) || {click(){}}).click()"); pg.wait_for_timeout(60)
    multi = [a for a in amp if a['n'] >= 2 and ' → ' in a['hint']]
    check(len(amp) >= 5 and len(multi) >= 3 and all((a['tk'] + ' →') not in a['hint'] for a in multi) and all(a['hint'] for a in amp) and all(a['hint'].startswith('Sens :') for a in amp if a['n'] < 2),
          'questions « Comment se lit ce mot ? » : ampoule avec la lecture des autres kanji (sans celui à lire) %s' % amp[:3])
    check(spk and spk['n'] >= 1 and spk['w1'] and spk['w2'] and spk['s1'][:1] == spk['w1'][:1] and spk['s2'][:1] == spk['w2'][:1] and spk['bottom'], 'haut-parleur à droite de chaque kanji : lit les lectures on et kun (kanji de la question et kanji supplémentaires) %s' % spk)
    mk = [d for n, d in dets if n >= 2]
    check(len(cmp_) >= 5 and all(c[0] >= 1 and c[1] >= 1 and c[0] >= c[1] for c in cmp_) and sum(1 for c in cmp_ if c[2] >= 1 and c[3] >= 1) >= 3 and all(c[4] == 0 for c in cmp_), '« Mots » en liste (mot, lecture, sens) et menu « Composants » (radical + éléments) dans les détails de kanji %s' % cmp_[:3])
    cpd = pg.evaluate("""() => { const d = JSON.parse(document.getElementById('kanji-data').textContent); const K = new Set(d.map(x => x.k)); let n = 0, bad = 0, wc = 0; d.forEach(x => { if (!x.cp) return; n++; if (x.cp[0] === x.k || (x.cp[1] && (x.cp[1].length < 1 || x.cp[1].length > 4 || x.cp[1].includes(x.k)))) bad++; }); const w = d.find(x => x.k === '望'); return [n, bad, w && w.cp]; }""")
    rad = pg.evaluate("""() => { const d = JSON.parse(document.getElementById('kanji-data').textContent); const used = new Set(d.filter(x => x.cp && x.cp[0]).map(x => x.cp[0] + '|' + (x.cp[2] || ''))); const cards = [...document.querySelectorAll('.rcard')]; const have = new Set(cards.map(c => c.dataset.g + '|' + c.dataset.p)); const nom = cards.filter(c => !c.dataset.n).length; return [used.size, cards.length, [...used].filter(k => !have.has(k)), nom, cards.filter(c => c.dataset.p).length, document.querySelectorAll('.rcard .rtag').length]; }""")
    check(rad[2] == [] and rad[1] >= 230 and rad[3] == 0 and rad[4] >= 20 and rad[5] == rad[4], 'rubrique Radicaux : %d cartes (214 radicaux + variantes), tous les radicaux du menu Composants présents (%d), tous nommés, variantes signalées %s' % (rad[1], rad[0], rad[2]))
    kmd = pg.evaluate("""() => { const out = {}, sub = [...document.querySelectorAll('details.sub')].find(d => d.dataset.kmLv === 'N5'), sel = sub.querySelector('.kmsel');
      const go = m => { sel.value = m; sel.dispatchEvent(new Event('change')); return sub.querySelector(m === 'theme' ? '.kview-theme' : '.kview-alt'); };
      const base = sub.querySelectorAll('.kview-theme tbody tr').length; out.base = base; out.opts = sel.options.length;
      ['traits', 'rad', 'freq', 'rev'].forEach(m => { out[m] = go(m).querySelectorAll('tbody tr').length; });
      let v = go('on'), ok = true, ng = 0; v.querySelectorAll('.section-title').forEach(h => { const g = h.firstElementChild.textContent.trim(); ng++; let t = h.nextElementSibling; t.querySelectorAll('tbody tr').forEach(tr => { const mk = tr.querySelector('mark.kmk'); if (!mk || mk.textContent.trim() !== g) ok = false; }); });
      out.onOk = ok; out.onGroups = ng; const names = [...v.querySelectorAll('.section-title > span')].map(e => e.textContent.trim().normalize('NFC')); out.sorted = names.every((n, i) => !i || n.replace(/[ァ-ヶ]/g, c => String.fromCharCode(c.charCodeAt(0) - 96)) >= names[i - 1].replace(/[ァ-ヶ]/g, c => String.fromCharCode(c.charCodeAt(0) - 96)));
      v = go('hon'); out.honMin = Math.min(...[...v.querySelectorAll('.section-title')].map(h => h.nextElementSibling.querySelectorAll('tbody tr').length));
      v = go('kun'); out.kunOk = [...v.querySelectorAll('.section-title > span')].some(e => e.textContent.trim() === 'あ');
      v = go('traits'); const tn = [...v.querySelectorAll('.section-title > span')].map(e => parseInt(e.textContent)); out.traitsAsc = tn.every((n, i) => !i || n >= tn[i - 1]);
      out.saved = (JSON.parse(localStorage.getItem('jp-state') || '{}').km || {}).N5;
      go('theme'); out.back = !sub.querySelector('.kview-alt') && !sub.querySelector('.kview-theme').hidden; out.savedAfter = (JSON.parse(localStorage.getItem('jp-state') || '{}').km || {}).N5 || '';
      return out; }""")
    check(kmd['opts'] == 9 and all(kmd[m] == kmd['base'] for m in ('traits', 'rad', 'freq', 'rev')) and kmd['base'] >= 100, 'listes de kanji : menu « Affichage » (9 modes), chaque kanji une seule fois dans traits / radical / fréquence / à revoir %s' % kmd)
    check(kmd['onOk'] and kmd['onGroups'] > 50 and kmd['sorted'] and kmd['honMin'] >= 2 and kmd['kunOk'] and kmd['traitsAsc'], 'listes de kanji : groupes par lecture on (surlignée, ordre des kana), homophones ≥ 2 kanji, racines kun, traits croissants %s' % kmd)
    check(kmd['saved'] == 'traits' and kmd['back'] and kmd['savedAfter'] == '', 'listes de kanji : mode mémorisé par niveau, retour au thème restaure la liste d’origine %s' % kmd)
    check(cpd[0] >= 2000 and cpd[1] == 0 and cpd[2] == ['月', '亡王'], 'données de composants : radical + 1 à 4 kanji complets, 望 = radical 月 + 亡 + 王 %s' % cpd)
    check(len(mk) >= 3 and all(len(d[6]) >= 4 and len(d[7]) >= 4 for d in mk), 'réponse d’un mot : phrase d’exemple japonaise + traduction française sous le sens %s' % [d[6:] for d in mk[:2]])
    check(len(mk) >= 3 and sum(1 for d in mk if len(d[8]) >= 4) >= 0.8 * len(mk) and not any(re.search(r'[一-鿿]', d[8]) for d in mk), 'réponse d’un mot : la phrase d’exemple est répétée en kana (petit) sous le japonais %s' % [d[8] for d in mk[:2]])
    ex = pg.evaluate("""() => { const d = JSON.parse(document.getElementById('kanji-data').textContent); let n = 0, ok = 0, lg = 0; d.forEach(x => x.kw.forEach(k => { n++; const e = k[4]; if (e && e[0] && e[1] && (e[0].includes(k[0]) || e[0].includes(k[0].slice(0, -1)) || e[0].includes(k[0].slice(0, -2)))) ok++; if (e && e[0].length > 28) lg++; })); return [n, ok, lg]; }""")
    check(ex[0] == ex[1] and ex[2] == 0, 'chaque mot de chaque liste de kanji a une phrase d’exemple courte contenant le mot %s' % ex)
    check(len(amp) >= 5 and all(re.fullmatch(r'N[1-5]', a['lv']) for a in amp) and all(re.fullmatch(r'N[1-5]', d[4]) and re.fullmatch(r'N[1-5]', d[5]) for d in mk), 'pastille de niveau : sur chaque question (quiz multi-niveaux) et à côté de chaque kanji de la réponse %s' % [a['lv'] for a in amp[:5]])
    check(len(mk) >= 3 and all(d and d[0] >= 1 and d[1] >= 3 * d[0] and d[2] == d[0] for d in mk), 'réponse d’un mot composé : rubrique « Détails » avec On/Kun/Sens et bouton écouter pour chaque autre kanji %s' % mk[:3])
    check(all(d is None for n, d in dets if n < 2), 'mot d’un seul kanji : pas de rubrique « Détails »')
    pg.evaluate("(document.querySelector('.quiz:not([hidden]) .x') || {click(){}}).click()"); pg.wait_for_timeout(200)

    print('Grammaire N4 / N3')
    gn = pg.evaluate("""() => ['N4','N3'].map(j => { const s = [...document.querySelectorAll('main > details.sec')].find(d => d.querySelector(':scope > summary .jp').textContent.trim() === j); return s ? [s.querySelectorAll(':scope > .sec-body > details.sub').length, s.querySelectorAll('tbody tr').length] : null; })""")
    check(gn[0] and gn[1] and gn[0][0] >= 8 and gn[1][0] >= 8 and gn[0][1] >= 60 and gn[1][1] >= 70, 'pages Grammaire N4 et N3 présentes %s' % gn)
    check(pg.evaluate("[...document.querySelectorAll('.quizcard')].length") >= 6, 'quiz inchangés')
    tf = pg.evaluate("""() => { const D = JSON.parse(document.getElementById('grammar-data').textContent).verbs, L = ['Désidératif négatif', 'Désidératif passé', 'Désidératif passé négatif', 'Souhait sur autrui (てほしい)', 'Souhait sur autrui négatif (ないでほしい)', 'Souhait sur autrui négatif (てほしくない)', 'Souhait sur autrui passé (てほしかった)', 'Souhait sur autrui passé négatif (ないでほしかった)'];
        const w = D.filter(v => v.f['Désidératif']), t = D.find(v => v.v === '食べる'), k = D.find(v => v.v === '書く');
        return [w.length, w.filter(v => L.every(l => v.f[l])).length, t.f[L[1]] + '|' + t.f[L[2]], t.f[L[3]] + '|' + t.f[L[4]] + '|' + t.f[L[5]] + '|' + t.f[L[6]] + '|' + t.f[L[7]], k.f[L[3]] + '|' + k.f[L[4]]]; }""")
    check(tf[0] >= 350 and tf[0] == tf[1] and tf[2] == '食べたかった|食べたくなかった' and tf[3] == '食べてほしい|食べないでほしい|食べてほしくない|食べてほしかった|食べないでほしかった' and tf[4] == '書いてほしい|書かないでほしい', 'quiz conjugaison : たい à 4 temps et てほしい à 5 formes pour chaque verbe %s' % tf)
    # toutes les familles du quiz conjugaison (verbes dérivés, adjectifs…) : une question s'affiche, se corrige, sans erreur
    print('Quiz conjugaison : toutes les familles')
    pg.click('#tabbar [data-tab=quiz]'); pg.wait_for_timeout(200)
    def _open_conj():
        pg.evaluate("[...document.querySelectorAll('.quizlist .quizcard')].filter(e=>e.textContent.includes('conjugaison'))[0].click()"); pg.wait_for_timeout(250)
    _open_conj()
    fams = pg.evaluate("[...document.querySelectorAll('.quiz:not([hidden]) [data-f]')].map(b=>b.dataset.f)")
    check(len(fams) >= 15 and {'prg', 'dem', 'dpo', 'dpa', 'dca', 'dcp', 'tar', 'adj'} <= set(fams), 'quiz conjugaison : %d familles dont dérivées, énumération/regret et adjectifs' % len(fams))
    card_t = pg.evaluate("[...document.querySelectorAll('.quizlist .quizcard')].filter(e=>e.textContent.includes('conjugaison'))[0].textContent")
    check('adjectifs' in card_t, 'carte du quiz : verbes + adjectifs (%s)' % card_t[:70])
    for fid in fams:
        for _ in range(30):   # chaque clic ré-affiche les puces : on retire une famille à la fois
            if not pg.evaluate("f => { const b = [...document.querySelectorAll('.quiz:not([hidden]) [data-f].on')].find(b => b.dataset.f !== f); if (b) b.click(); return !!b; }", fid): break
        pg.evaluate("f => { const b = document.querySelector('.quiz:not([hidden]) [data-f=' + f + ']'); if (b && !b.classList.contains('on')) b.click(); }", fid); pg.wait_for_timeout(40)
        ons = pg.evaluate("[...document.querySelectorAll('.quiz:not([hidden]) [data-f].on')].map(b=>b.dataset.f)")
        nq = pg.evaluate("+(document.querySelector('.quiz:not([hidden]) .qgo').textContent.match(/\\d+/)||[0])[0]")
        pg.evaluate("document.querySelector('.quiz:not([hidden]) .qgo').click()"); pg.wait_for_timeout(120)
        ok_q = pg.evaluate("document.querySelectorAll('.quiz:not([hidden]) .qopt').length") == 4 and pg.evaluate("document.querySelector('.quiz:not([hidden]) .q-big').textContent.trim().length") > 0
        pg.evaluate("document.querySelector('.quiz:not([hidden]) .qopt').click()"); pg.wait_for_timeout(80)
        has_fb = pg.evaluate("!!document.querySelector('.quiz:not([hidden]) .q-fb')")
        check(ons == [fid] and nq > 0 and ok_q and has_fb, 'famille %s : %s question(s), 4 réponses, correction affichée' % (fid, nq))
        pg.evaluate("document.querySelector('.quiz:not([hidden]) .x').click()"); pg.wait_for_timeout(100)
        _open_conj()
    for _ in range(30):   # on réactive toutes les familles
        if not pg.evaluate("() => { const b = [...document.querySelectorAll('.quiz:not([hidden]) [data-f]')].find(b => !b.classList.contains('on')); if (b) b.click(); return !!b; }"): break
    pg.evaluate("document.querySelector('.quiz:not([hidden]) .x').click()"); pg.wait_for_timeout(100)

    print('Exemples de verbes')
    ex = pg.evaluate("""() => { let n = 0, bad = 0; document.querySelectorAll('details.exd').forEach(d => { d.open = true; d.dispatchEvent(new Event('toggle')); n++; if (d.querySelectorAll('.ex-s').length < 2) bad++; });
        return [n, bad, document.querySelectorAll('details.vgrp').length]; }""")
    check(ex[0] >= 300 and ex[1] == 0 and ex[2] >= 10, 'exemples (>=2 phrases par verbe) et rubriques repliables %s' % ex)
    ex2 = pg.evaluate("""() => { let n = 0, same = 0; document.querySelectorAll('details.exd').forEach(d => { if (!d.dataset.ex2) return; n++; const a = JSON.parse(d.dataset.ex), b = JSON.parse(d.dataset.ex2); if (a[0] === b[0] && a[3] === b[3]) same++; }); return [n, same]; }""")
    check(ex2[0] >= 380 and ex2[1] == 0, 'chaque verbe a une 2e phrase au contexte différent %s' % ex2)

    print('Écoute ciblée')
    pg.evaluate("""() => { window.__said = []; window.SpeechSynthesisUtterance = function (t) { window.__said.push(t); }; speechSynthesis.speak = () => {}; speechSynthesis.cancel = () => {};
        document.querySelector('.fab').click();
        const d = document.querySelector('details.cjd'); d.open = true; d.dispatchEvent(new Event('toggle')); const e = document.querySelector('details.exd'); e.open = true; e.dispatchEvent(new Event('toggle'));
        window.__a = d.querySelector('.cj-row:not(.cj-h) > span:not(.cj-l) .cj-j'); window.__b = e.querySelector('.ex-s'); window.__a.dispatchEvent(new MouseEvent('click', { bubbles: true })); }""")
    pg.wait_for_timeout(300)
    pg.evaluate("() => window.__b.querySelector('.ex-fr').dispatchEvent(new MouseEvent('click', { bubbles: true }))"); pg.wait_for_timeout(300)
    said = pg.evaluate("() => [window.__said, window.__a.textContent, window.__b.querySelector('.ex-jp').textContent.replace('。', '')]")
    pg.evaluate("document.querySelector('.fab').click()")
    check(said[0] == [said[1], said[2]], 'écoute : une conjugaison / un exemple = une seule lecture %s' % said)

    print('Menu Kanji un par un')
    kj = pg.evaluate("""() => { let n = 0, miss = [], wrong = 0; document.querySelectorAll('details.kjd').forEach(d => { d.open = true; d.dispatchEvent(new Event('toggle')); n++;
        const cs = [...new Set(d.dataset.w.match(/[一-鿿]/g))]; const rs = [...d.querySelectorAll('.kj-r')];
        if (rs.length !== cs.length) wrong++; rs.forEach(r => { if (r.querySelector('.kj-m').textContent.trim() === '—') miss.push(r.querySelector('.kj-c').textContent); }); });
        return [n, wrong, miss.slice(0, 10)]; }""")
    check(kj[0] >= 700 and kj[1] == 0 and not kj[2], 'chaque mot à plusieurs kanji a son menu, chaque kanji a un sens %s' % kj)

    print('Écoute : alternative')
    def ear_run(silent, name):
        pg.evaluate("s=>{const o=JSON.parse(localStorage.getItem('jp-state')||'{}'); o.silent=s; localStorage.setItem('jp-state',JSON.stringify(o));}", silent); pg.reload(); pg.wait_for_timeout(600)
        pg.click('#tabbar [data-tab=quiz]')
        pg.evaluate("n=>[...document.querySelectorAll('.quizlist .quizcard')].filter(e=>e.textContent.includes(n))[0].click()", name); pg.wait_for_timeout(250)
        Q = '.quiz:not([hidden])'; go = pg.query_selector(Q + ' .qgo'); e = a = 0
        if go and not go.is_disabled():
            go.click(); pg.wait_for_timeout(200)
            for _ in range(12):
                if not pg.query_selector(Q + ' .qopt'): break
                if pg.query_selector(Q + ' .vq-ear'):
                    e += 1; a += 1 if pg.query_selector(Q + ' .ear-alt .ear-show') else 0
                pg.evaluate("document.querySelector('%s .qopt').click()" % Q); pg.wait_for_timeout(30)
                pg.evaluate("(document.querySelector('%s .fbb .qgo')||{click(){}}).click()" % Q); pg.wait_for_timeout(30)
        return e, a
    r_s = [ear_run(True, n) for n in ('vocabulaire', 'compteurs', 'géographie')]
    r_n = [ear_run(False, n) for n in ('vocabulaire', 'compteurs', 'géographie')]
    check(all(x[0] == 0 for x in r_s), 'mode silencieux : aucune question d’écoute %s' % r_s)
    check(sum(x[0] for x in r_n) > 0 and all(x[0] == x[1] for x in r_n), 'écoute normale : « Voir le texte » toujours proposé %s' % r_n)
    pg.evaluate("s=>{const o=JSON.parse(localStorage.getItem('jp-state')||'{}'); o.silent=false; localStorage.setItem('jp-state',JSON.stringify(o));}", False)

    print('Données')
    counts = pg.evaluate("""() => ({ kanji: JSON.parse(document.getElementById('kanji-data').textContent).length,
        vocab: JSON.parse(document.getElementById('vocab-data').textContent).length,
        verbes: JSON.parse(document.getElementById('grammar-data').textContent).verbs.length })""")
    check(counts['kanji'] > 600 and counts['vocab'] > 2000 and counts['verbes'] > 300, 'données présentes : %s' % counts)

    _src = open(os.path.join(ROOT, 'src/js/11-quiz-grammaire.js'), encoding='utf-8').read()
    check("du verbe ') + vlabel(x.v)" in _src, 'f2c : ligne du verbe = lecture · sens · groupe (comme c2f)')
    # particules : rôles tous déclarés dans GROLES, couverture des finales et équilibre par particule
    import importlib.util, collections
    _sp = importlib.util.spec_from_file_location('pb', os.path.join(ROOT, 'src/content/parts_bank.py'))
    _pb = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_pb)
    _gr = _src[_src.index('var GROLES'):_src.index('function incompat')]
    _roles = {r[5] for r in _pb.PB}
    _miss = [r for r in _roles if r and ("'" + r + "'") not in _gr]
    check(not _miss, 'tous les rôles de particules sont dans GROLES (manquants : %s)' % _miss[:3])
    check(all(r[5] for r in _pb.PB), 'chaque phrase de particule a un rôle')
    _cnt = collections.Counter(r[1] for r in _pb.PB)
    _reb = ['や','ので','ながら','たら','ば','ぐらい','こそ','すら','さえ','だって','について','によって','として','に対して','において','ほど','なんか']
    _few = [a for a in _reb if _cnt.get(a, 0) < 2]
    check(not _few, 'particules rééquilibrées : ≥ 2 phrases chacune (manque : %s)' % _few[:5])
    _fin = ['かい','かな','かしら','よね','わ','わよ','わね','ぞ','ぜ','さ','もん','こと','の','のよ','のね','って','っけ','じゃない','でしょ','だろ']
    _nof = [f for f in _fin if f not in _cnt and not any(r[1].startswith(f) for r in _pb.PB)]
    check(not _nof, 'finales toutes testées (absentes : %s)' % _nof)
    _hh = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    _items = re.findall(r'\{"i":"p\d+","s":.*?"g":"\w+","k":"[^"]*"[^}]*\}\}?', _hh)
    _kj = re.compile(r'[一-鿿]')
    _bad = [x[:40] for x in _items if (_kj.search(re.search(r'"a":"([^"]*)"', x).group(1)) or _kj.search(re.search(r'"d":\[([^\]]*)\]', x).group(1))) and '"km"' not in x]
    check(len(_items) > 200 and not _bad, 'particules à kanji (に関して…) : lecture en kana fournie (%d items, manquants %s)' % (len(_items), _bad[:2]))
    _qk = open(os.path.join(ROOT, 'src/js/09-quiz-kanji.js'), encoding='utf-8').read()
    check("hintBtn(otherReadings(q.w, x.k) || (q.w[2] ?" in _qk, 'Mot → lecture : ampoule toujours présente (lectures des autres kanji, sinon le sens)')
    _kd = __import__('json').loads(re.search(r'id="kanji-data"[^>]*>(.*?)</script>', _hh, re.S).group(1))
    check(all(w[2] for x in _kd for w in x['kw']), 'tous les mots de kanji ont un sens (repli de l’ampoule)')
    _qg = open(os.path.join(ROOT, 'src/js/17-quiz-geographie.js'), encoding='utf-8').read()
    check(all(("it.t === '%s') {" % t) in _qg and _qg.count("jpMiniSet(setOf(x), 'jm-quiz')") >= 5 for t in ('reg', 'cap', 'rd')) and
          all(re.search(r"it\.t === '%s'\) \{[^\n]*jpMiniSet\(setOf\(x\)" % t, _qg) for t in ('reg', 'cap', 'rd')) and not re.search(r"it\.t === 'c2p'\) \{[^\n]*jpMiniSet\(setOf", _qg),
          'géographie : préfecture surlignée sur la carte pour région / chef-lieu / lecture (chef-lieu → préfecture : point seul, sans surbrillance)')
    check("class=\"vq-pl\"" in _qg and "REGK[x.r]" in _qg and "esc(o.k)" in _qg, 'géographie : correction d’une région = kana + romaji + liste des préfectures lues en kana')
    _mp = __import__('json').loads(re.search(r'id="map-data">(.*?)</script>', _hh, re.S).group(1).replace('<\\/', '</'))
    check(len(_mp['p']) == 47 and all(len(o.get('c', [])) == 2 for o in _mp['p']), 'carte : position du chef-lieu connue pour les 47 préfectures')
    check("jpMiniSet([], 'jm-quiz', x.o.n)" in _qg and "jpMiniSet(setOf(x), 'jm-mini', x.o && x.o.n)" in _qg, 'géographie : chef-lieu → préfecture montre le point du chef-lieu ; la correction aussi')
    _kg = re.findall(r'<table class="particle-grid kana-grid".*?</table>', _hh, re.S)
    check(len(_kg) == 5 and all('<thead' not in t and not re.search(r'<tr>\s*<td class="desc"', t) for t in _kg) and '.particle-grid.kana-grid td:first-child { position: static' in _hh,
          'kana : 5 tableaux (hiragana/katakana : base, dakuten, yōon) sans en-tête ni colonne de gauche, sans défilement horizontal')
    _vd = __import__('json').loads(re.search(r'id="vocab-data"[^>]*>(.*?)</script>', _hh, re.S).group(1))
    check(not [v for v in _vd if v['jp'].endswith('…') and re.fullmatch(r'[\d\s,–\-…]+', v['fr'])] and any(v['jp'] == '十五日' for v in _vd), 'vocabulaire : lignes-raccourcis (« 11–13, 16–19… ») absentes du quiz, jours réels conservés')
    print('Yokai')
    YD = json.loads(re.search(r'id="yokai-data"[^>]*>(.*?)</script>', _hh, re.S).group(1))
    check(len(YD) == 20 and len({y['id'] for y in YD}) == 20 and len({y['jp'] for y in YD}) == 20, 'yokai : 20 créatures distinctes')
    check(all(re.fullmatch(r'[ぁ-ゟ゠-ヿー]+', y['ka']) and y['ro'] and y['fr'] and y['where'] and len(y['story']) >= 100 and y['svg'].startswith('<g') and '<script' not in y['svg'] for y in YD), 'yokai : lecture en kana, rōmaji, nom français, habitat, histoire et dessin SVG pour chacun')
    def yk_state(fn):
        pg.evaluate("(%s)()" % fn); pg.reload(); pg.wait_for_timeout(900)
    def yk_open():
        pg.evaluate("[...document.querySelectorAll('button.quizcard')].find(b => /yokai/i.test(b.innerText)).click()"); pg.wait_for_timeout(300)
    def yk_close():
        pg.evaluate("document.querySelector('.quiz:not([hidden]) .x').click()"); pg.wait_for_timeout(200)
    def yk_answer(good):
        r = pg.evaluate("""(good) => { const q = document.querySelector('.quiz[style*="95"]:not([hidden])'); const big = q.querySelector('.q-big').textContent.trim();
            const strip = t => t.replace(/\\s*[（(][^）)]*[぀-ヿ㐀-鿿][^）)]*[）)]/g, '').replace(/\\s+/g, ' ').trim();
            const VD = JSON.parse(document.getElementById('vocab-data').textContent), frs = VD.filter(x => x.jp === big).map(x => strip(x.fr));
            const opts = [...q.querySelectorAll('.qopt')], ok = opts.filter(b => frs.indexOf(b.textContent.trim()) >= 0), ko = opts.filter(b => frs.indexOf(b.textContent.trim()) < 0);
            (good ? ok[0] : ko[0]).click(); return { big, n: ok.length }; }""", good)
        pg.wait_for_timeout(200)
        pg.evaluate("document.querySelector('#v-next').click()"); pg.wait_for_timeout(300)
        return r
    yk_state("() => { var s = JSON.parse(localStorage['jp-state']); delete s.yk; var VD = JSON.parse(document.getElementById('vocab-data').textContent), w = VD.filter(x => x.jp === '枝豆')[0]; s.vq = {}; s.vq[w.i] = { n: 3, st: 0, w: true, x: 2 }; localStorage['jp-state'] = JSON.stringify(s); }")
    check(pg.evaluate("[...document.querySelectorAll('button.quizcard')].some(b => /yokai/i.test(b.innerText) && /0 \\/ 20/.test(b.innerText))"), 'yokai : carte sur l’accueil du quiz (0 / 20 attrapés)')
    yk_open()
    d0 = pg.evaluate("({ sil: !!document.querySelector('.quiz:not([hidden]) .yk-art.sil'), name: document.querySelector('.quiz:not([hidden]) .yk-jp').textContent, dots: document.querySelectorAll('.quiz:not([hidden]) .yk-tries span').length, go: !!document.querySelector('#yk-go') })")
    check(d0['sil'] and d0['name'] == '？？？' and d0['dots'] == 3 and d0['go'], 'yokai : silhouette, nom masqué, 3 essais, bouton pour tenter %s' % d0)
    pg.evaluate("document.getElementById('yk-go').click()"); pg.wait_for_timeout(300)
    q1 = pg.evaluate("({ big: document.querySelector('.quiz[style*=\"95\"]:not([hidden]) .q-big').textContent.trim(), prog: document.querySelector('.quiz[style*=\"95\"]:not([hidden]) .prog').textContent })")
    check(q1['big'] == '枝豆' and q1['prog'] == 'Essai 1 / 3', 'yokai : le mot tiré est celui qu’on rate en ce moment (%s)' % q1)
    n0 = pg.evaluate("JSON.parse(localStorage['jp-state']).vq[Object.keys(JSON.parse(localStorage['jp-state']).vq).filter(k => JSON.parse(localStorage['jp-state']).vq[k].x === 2)[0]].n")
    r1 = yk_answer(False)
    st1 = pg.evaluate("JSON.parse(localStorage['jp-state']).yk.day")
    check(st1['left'] == 2 and st1['st'] == 'open' and pg.evaluate("!!document.querySelector('.yk-msg.bad') && document.querySelectorAll('.quiz:not([hidden]) .yk-tries .lost').length") == 1, 'yokai : mauvaise réponse = un essai de moins, la créature reste là %s' % st1)
    check(pg.evaluate("JSON.parse(localStorage['jp-state']).vq[JSON.parse(document.getElementById('vocab-data').textContent).filter(x => x.jp === '枝豆')[0].i].n") == n0 + 1, 'yokai : la réponse compte dans les statistiques du quiz de vocabulaire')
    pg.evaluate("document.getElementById('yk-go').click()"); pg.wait_for_timeout(300)
    r2 = yk_answer(True)
    st2 = pg.evaluate("JSON.parse(localStorage['jp-state']).yk")
    d2 = pg.evaluate("({ col: !!document.querySelector('.quiz:not([hidden]) .yk-art.col'), name: document.querySelector('.quiz:not([hidden]) .yk-jp').textContent, story: document.querySelector('.quiz:not([hidden]) .yk-story').textContent.length, go: !!document.querySelector('#yk-go') })")
    check(st2['day']['st'] == 'caught' and len(st2['c']) == 1 and d2['col'] and d2['name'] != '？？？' and d2['story'] > 80 and not d2['go'], 'yokai : bonne réponse = créature attrapée, dessin en couleur, nom et histoire révélés %s' % d2)
    yk_close(); pg.reload(); pg.wait_for_timeout(900); yk_open()
    check(pg.evaluate("!document.getElementById('yk-go') && !!document.querySelector('.quiz:not([hidden]) .yk-art.col')") and pg.evaluate("JSON.parse(localStorage['jp-state']).yk.c") == st2['c'], 'yokai : l’état est conservé après rechargement (pas de nouvel essai le même jour)')
    pg.evaluate("document.getElementById('yk-best').click()"); pg.wait_for_timeout(200)
    bt = pg.evaluate("({ tiles: document.querySelectorAll('.quiz:not([hidden]) .yk-tile').length, got: document.querySelectorAll('.quiz:not([hidden]) .yk-tile.got').length, dis: document.querySelectorAll('.quiz:not([hidden]) .yk-tile:disabled').length })")
    check(bt == {'tiles': 20, 'got': 1, 'dis': 19}, 'yokai : bestiaire de 20 cases, 1 révélée %s' % bt)
    pg.evaluate("document.querySelector('.quiz:not([hidden]) .yk-tile.got').click()"); pg.wait_for_timeout(200)
    check(pg.evaluate("!!document.querySelector('.quiz:not([hidden]) .yk-when') && document.querySelector('.quiz:not([hidden]) .yk-story').textContent.length > 80"), 'yokai : fiche d’une créature attrapée (histoire et date)')
    yk_close(); yk_close(); yk_close()
    # lendemain : nouvelle créature, jamais celle déjà attrapée ; 3 mauvaises réponses = elle s’enfuit
    yk_state("() => { var s = JSON.parse(localStorage['jp-state']); s.yk.day.d = '2020-01-01'; localStorage['jp-state'] = JSON.stringify(s); }")
    caught = st2['c']; yk_open()
    nid = pg.evaluate("JSON.parse(localStorage['jp-state']).yk.day.id")
    check(nid not in caught and pg.evaluate("JSON.parse(localStorage['jp-state']).yk.day.left") == 3 and pg.evaluate("!!document.getElementById('yk-go')"), 'yokai : le lendemain, une nouvelle créature (jamais une déjà attrapée) avec 3 essais')
    for i in range(3):
        pg.evaluate("document.getElementById('yk-go').click()"); pg.wait_for_timeout(300); yk_answer(False)
    st3 = pg.evaluate("JSON.parse(localStorage['jp-state']).yk")
    check(st3['day']['st'] == 'fled' and len(st3['c']) == 1 and pg.evaluate("!document.getElementById('yk-go') && /disparu/.test(document.querySelector('.quiz:not([hidden]) .yk-story').textContent)"), 'yokai : 3 ratés = la créature s’enfuit, pas ajoutée au bestiaire %s' % st3['day'])
    yk_close()
    yk_state("() => { var s = JSON.parse(localStorage['jp-state']); s.yk.day.d = '2020-01-02'; localStorage['jp-state'] = JSON.stringify(s); }")
    yk_open(); nid2 = pg.evaluate("JSON.parse(localStorage['jp-state']).yk.day.id")
    check(nid2 not in caught, 'yokai : une créature enfuie peut revenir un autre jour, jamais une déjà attrapée')
    pg.evaluate("document.getElementById('yk-go').click()"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('.quiz[style*=\"95\"]:not([hidden]) .x').click()"); pg.wait_for_timeout(300)
    check(pg.evaluate("JSON.parse(localStorage['jp-state']).yk.day.left") == 3 and pg.evaluate("!!document.getElementById('yk-go')"), 'yokai : quitter une question sans répondre ne consomme pas l’essai')
    yk_close()
    pg.click('#tb-rec'); pg.wait_for_timeout(300)
    check(pg.evaluate("[...document.querySelectorAll('.rc-grid b')].some(b => b.textContent.trim() === '1 / 20')"), 'records : le bestiaire Yokai figure dans les records (1 / 20)')

    check(not errs, 'aucune erreur JavaScript %s' % errs[:2])
    b.close()
print('\n%s' % ('TOUT PASSE' if not fails else '%d ÉCHEC(S)' % len(fails)))
sys.exit(1 if fails else 0)
