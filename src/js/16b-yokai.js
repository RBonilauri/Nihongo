  /* ═══════════ YOKAI : une créature par jour à attraper en répondant à une question de vocabulaire ═══════════ */
  function initYokai(mainEl) {
    var YD = []; try { YD = JSON.parse(document.getElementById('yokai-data').textContent); } catch (e) {}
    var VD = []; try { VD = JSON.parse(document.getElementById('vocab-data').textContent); } catch (e) {}
    if (!YD.length || !VD.length || !MIXREG.vocab) return;
    var TRIES = 3, byY = {}; YD.forEach(function (y) { byY[y.id] = y; });
    var Y = ST.yk = ST.yk || { c: {}, day: null }; Y.c = Y.c || {};
    var WORDS = VD.filter(function (x) {
      return VCATS.indexOf(x.c) >= 0 && x.c !== 'Particules' && x.g !== 'Adjectifs:Conjugaison' && x.jp && x.jp.length <= 8 && !/[。？！、・\/ ～]/.test(x.jp) && x.fr && x.fr.length <= 40;
    });
    function shuffle(a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
    function nCaught() { return YD.filter(function (y) { return Y.c[y.id]; }).length; }
    function today() {
      var d = ymd(Date.now()), D = Y.day;
      if (D && D.d === d) return D;
      var left = YD.filter(function (y) { return !Y.c[y.id]; });
      if (!left.length) Y.day = { d: d, id: null, left: 0, st: 'done', used: [] };
      else Y.day = { d: d, id: left[dayNum(d) % left.length].id, left: TRIES, st: 'open', used: [] };
      save(); return Y.day;
    }
    /* mot de l’essai : d’abord les mots ratés en ce moment, puis ceux déjà ratés, puis les mal sus, les jamais vus, enfin les maîtrisés */
    function pickWord(used) {
      var tiers = [[], [], [], [], []];
      WORDS.forEach(function (x) {
        if (used.indexOf(x.i) >= 0) return;
        var s = ST.vq && ST.vq[x.i], t = !s ? 3 : s.w ? 0 : (s.x > 0 && s.st < 3) ? 1 : s.st < 3 ? 2 : 4;
        tiers[t].push(x);
      });
      for (var t = 0; t < 5; t++) if (tiers[t].length) return tiers[t][Math.floor(Math.random() * tiers[t].length)];
      return WORDS[Math.floor(Math.random() * WORDS.length)];
    }

    var el = document.createElement('div'); el.className = 'quiz'; el.hidden = true;
    el.innerHTML = '<div class="q-top"><button class="x" type="button" aria-label="Fermer">×</button><div class="ttl">Yokai</div><div class="prog"></div></div><div class="q-body"></div>';
    document.body.appendChild(el);
    var body = el.querySelector('.q-body'), ttl = el.querySelector('.ttl');
    var card = document.createElement('button'); card.type = 'button'; card.className = 'quizcard';
    function paintCard() {
      var D = Y.day && Y.day.d === ymd(Date.now()) ? Y.day : null, st = !D ? 'Une créature t’attend' : D.st === 'open' ? 'Une créature t’attend' : D.st === 'caught' ? 'Attrapé aujourd’hui' : D.st === 'fled' ? 'Enfuie, retour demain' : 'Bestiaire complet';
      card.innerHTML = '<span class="qc-jp">妖怪</span><span class="qc-t">Yokai<small>' + nCaught() + ' / ' + YD.length + ' attrapés · ' + st + '</small></span><span class="qc-go">›</span>';
    }
    paintCard();
    quizHost(mainEl).appendChild(card);
    card.addEventListener('click', function () { open(true); showDay(); });

    function hideYok() { try { MIXREG.vocab.hide(); } catch (e) {} el.hidden = true; document.body.style.overflow = ''; paintCard(); }
    function open(v) { if (v) { if (el.hidden) bkPush(hideYok); el.hidden = false; document.body.style.overflow = 'hidden'; } else bkClose(hideYok); }
    el.querySelector('.x').addEventListener('click', function () { if (view === 'detail') { showBestiary(); return; } if (view === 'bestiary') { showDay(); return; } open(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !el.hidden && !document.querySelector('.quiz[style*="z-index: 95"]:not([hidden])')) open(false); });

    var view = 'day';
    function art(y, sil, cls) { return '<div class="yk-art ' + (sil ? 'sil' : 'col') + (cls ? ' ' + cls : '') + '" aria-hidden="true"><svg viewBox="0 0 120 140" xmlns="http://www.w3.org/2000/svg">' + y.svg + '</svg></div>'; }
    function dots(D) {
      var h = '<div class="yk-tries" aria-label="Essais">';
      for (var i = 0; i < TRIES; i++) h += '<span class="' + (D.st === 'caught' && i === TRIES - D.left ? 'win' : i < TRIES - D.left ? 'lost' : 'on') + '"></span>';
      return h + '</div>';
    }
    function nameBlock(y) {
      return '<div class="yk-name"><span class="yk-jp">' + esc(y.jp) + '</span><span class="yk-ka">' + esc(y.ka) + ' · ' + esc(y.ro) + '</span><b>' + esc(y.fr) + '</b></div>';
    }
    function showDay(msg) {
      view = 'day'; ttl.textContent = 'Yokai · créature du jour'; el.querySelector('.prog').textContent = nCaught() + ' / ' + YD.length;
      var D = today(), y = D.id ? byY[D.id] : null, h = '';
      if (D.st === 'done') {
        h += '<div class="yk-card"><p class="yk-msg">Ton bestiaire est complet : les ' + YD.length + ' yokai sont attrapés. De nouvelles créatures arriveront dans une prochaine mise à jour.</p></div>';
      } else {
        h += '<div class="yk-card">' + (msg ? '<p class="yk-msg ' + msg[0] + '">' + msg[1] + '</p>' : '');
        if (D.st === 'caught') h += art(y, false, 'pop') + nameBlock(y) + '<p class="yk-where">Habitat : ' + esc(y.where) + '</p><p class="yk-story">' + esc(y.story) + '</p>' + dots(D);
        else if (D.st === 'fled') h += art(y, true) + '<div class="yk-name"><span class="yk-jp">？？？</span></div><p class="yk-story">La créature a disparu dans la brume. Elle reviendra peut-être un autre jour.</p>' + dots(D);
        else h += art(y, true) + '<div class="yk-name"><span class="yk-jp">？？？</span></div><p class="yk-story">Une silhouette se découpe dans la brume. Réponds juste à une question de vocabulaire pour l’attraper : tu as ' + D.left + ' essai' + (D.left > 1 ? 's' : '') + '. Les mots viennent de ceux que tu rates le plus.</p>' + dots(D);
        h += '</div>';
      }
      if (D.st === 'open') h += '<button type="button" class="qgo" id="yk-go">Tenter de l’attraper</button>';
      h += '<div class="q-end"><button type="button" class="mini" id="yk-best">Bestiaire · ' + nCaught() + ' / ' + YD.length + '</button></div>';
      body.innerHTML = h; body.scrollTop = 0; paintCard();
    }
    function showBestiary() {
      view = 'bestiary'; ttl.textContent = 'Bestiaire'; el.querySelector('.prog').textContent = nCaught() + ' / ' + YD.length;
      var h = '<p class="conj-note">Touche une créature attrapée pour relire son histoire.</p><div class="yk-grid">' + YD.map(function (y) {
        var c = Y.c[y.id];
        return '<button type="button" class="yk-tile' + (c ? ' got' : '') + '"' + (c ? ' data-y="' + y.id + '"' : ' disabled') + '>' + art(y, !c) + '<span>' + (c ? esc(y.jp) : '？？？') + '</span></button>';
      }).join('') + '</div><div class="q-end"><button type="button" class="qgo" id="yk-back">Retour</button></div>';
      body.innerHTML = h; body.scrollTop = 0;
    }
    function showDetail(id) {
      view = 'detail'; var y = byY[id]; ttl.textContent = y.fr; el.querySelector('.prog').textContent = '';
      body.innerHTML = '<div class="yk-card">' + art(y, false) + nameBlock(y) + '<p class="yk-where">Habitat : ' + esc(y.where) + '</p><p class="yk-story">' + esc(y.story) + '</p><p class="yk-when">Attrapé le ' + new Date(Y.c[id] + 'T12:00:00').toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' }) + '</p></div>' +
        '<div class="q-end"><button type="button" class="mini" id="yk-say" data-k="' + esc(y.ka) + '">🔊 Écouter</button><button type="button" class="qgo" id="yk-back2">Retour au bestiaire</button></div>';
      body.scrollTop = 0;
    }

    /* un essai = une question du quiz de vocabulaire (mêmes statistiques, mêmes corrections) */
    function attempt() {
      var D = today(); if (D.st !== 'open' || D.left < 1) return;
      var w = pickWord(D.used), n0 = (ST.vq[w.i] || { n: 0 }).n, no = TRIES - D.left + 1;
      var done = false, hooks = { next: function () { fin(); }, quit: function () { fin(); } };
      function fin() {
        if (done) return; done = true; MIXREG.vocab.hide();
        var s = ST.vq[w.i], answered = !!s && s.n > n0;
        if (!answered) { showDay(['info', 'Question abandonnée : l’essai n’est pas compté.']); return; }
        D.used.push(w.i);
        if (!s.w) {
          D.st = 'caught'; Y.c[D.id] = D.d; save(); showDay(['ok', 'Attrapé ! ' + esc(byY[D.id].fr) + ' rejoint ton bestiaire.']);
          try { toast(byY[D.id].jp + ' attrapé !'); } catch (e) {}
        } else {
          D.left--; if (D.left <= 0) D.st = 'fled'; save();
          showDay(D.st === 'fled' ? ['bad', 'Raté. La créature s’enfuit dans la brume.'] : ['bad', 'Raté. Il te reste ' + D.left + ' essai' + (D.left > 1 ? 's' : '') + '.']);
        }
      }
      MIXREG.vocab.show({ i: w.i, t: 'j2f' }, hooks, no, 99);
      var ov = [].filter.call(document.querySelectorAll('.quiz'), function (q) { return !q.hidden && q.style.zIndex === '95'; })[0];
      if (ov) {
        var p = ov.querySelector('.prog'), t = ov.querySelector('.ttl'), tg = ov.querySelector('.q-tag-mix'), bar = ov.querySelector('.q-bar i');
        if (p) p.textContent = 'Essai ' + no + ' / ' + TRIES; if (t) t.textContent = 'Yokai'; if (tg) tg.innerHTML = '<b>Yokai</b> › essai ' + no + ' sur ' + TRIES; if (bar) bar.style.width = ((no - 1) / TRIES * 100) + '%';
      }
    }

    body.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b || b.disabled) return;
      if (b.id === 'yk-go') attempt();
      else if (b.id === 'yk-best' || b.id === 'yk-back2') showBestiary();
      else if (b.id === 'yk-back') showDay();
      else if (b.id === 'yk-say') speak([b.dataset.k]);
      else if (b.dataset.y) showDetail(b.dataset.y);
    });
  }
