/* =========================================================
   이모지 상자 – 검색 · 복사 · 조합함 · PNG 저장
   ========================================================= */
(function () {
  'use strict';

  var DATA = window.EMOJI_DATA || [];
  var byId = {};
  DATA.forEach(function (d) { byId[d.i] = d; });

  var EMOJI_FONT = '"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji","Segoe UI Symbol",sans-serif';
  var TEXT_FONT = '"Pretendard",-apple-system,"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif';
  var TRAY_KEY = 'emoji-box-tray-v1';
  var TRAY_MAX = 60;

  /* ------------------------------------------------ 유틸 */
  function $(sel, root) { return (root || document).querySelector(sel); }
  function norm(s) { return String(s || '').toLowerCase().replace(/\s+/g, ' ').trim(); }

  var toastEl = $('#toast');
  var toastTimer;
  function toast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add('is-on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove('is-on'); }, 1800);
  }

  function legacyCopy(text) {
    return new Promise(function (resolve, reject) {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.top = '-1000px';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      ta.setSelectionRange(0, text.length);
      var ok = false;
      try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
      document.body.removeChild(ta);
      if (ok) resolve(); else reject(new Error('copy failed'));
    });
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).catch(function () { return legacyCopy(text); });
    }
    return legacyCopy(text);
  }

  /* ------------------------------------------------ 조합함 */
  var tray = [];
  try {
    var saved = JSON.parse(localStorage.getItem(TRAY_KEY) || '[]');
    if (Array.isArray(saved)) {
      tray = saved.filter(function (id) { return byId[id]; }).slice(0, TRAY_MAX);
    }
  } catch (e) { tray = []; }

  var trayEl = $('#tray');
  var trayChips = $('#trayChips');
  var trayCount = $('#trayCount');

  function saveTray() {
    try { localStorage.setItem(TRAY_KEY, JSON.stringify(tray)); } catch (e) {}
  }

  function renderTray() {
    if (!trayEl) return;
    trayCount.textContent = tray.length + '개';
    trayChips.textContent = '';
    tray.forEach(function (id, idx) {
      var d = byId[id];
      if (!d) return;
      var chip = document.createElement('span');
      chip.className = 'tray-chip';

      var g = document.createElement('span');
      g.className = 'g';
      g.textContent = d.c;
      g.title = d.n;

      var x = document.createElement('button');
      x.type = 'button';
      x.className = 'x';
      x.setAttribute('aria-label', d.n + ' 빼기');
      x.textContent = '✕';
      x.addEventListener('click', function (ev) {
        ev.stopPropagation();
        tray.splice(idx, 1);
        saveTray();
        renderTray();
      });

      chip.appendChild(g);
      chip.appendChild(x);
      chip.addEventListener('click', function () {
        copyText(d.c).then(function () {
          toast('"' + d.n + '" 복사했어요');
        }).catch(function () {
          toast('복사가 막혀 있어요. 길게 눌러 복사해 주세요');
        });
      });
      trayChips.appendChild(chip);
    });
    var open = tray.length > 0;
    trayEl.classList.toggle('is-open', open);
    document.body.classList.toggle('has-tray', open);
  }

  function addToTray(d) {
    if (tray.length >= TRAY_MAX) {
      toast('조합함이 가득 찼어요. 조금 비우고 다시 담아 주세요');
      return false;
    }
    tray.push(d.i);
    saveTray();
    renderTray();
    return true;
  }

  function handleCopy(d, card) {
    copyText(d.c).then(function () {
      toast('"' + d.n + '" 복사 · 조합함에 담았어요');
    }).catch(function () {
      toast('복사가 막혀 있어요. 조합함에서 길게 눌러 복사해 주세요');
    });
    addToTray(d);
    if (card) {
      card.classList.add('is-copied');
      setTimeout(function () { card.classList.remove('is-copied'); }, 700);
    }
  }

  /* ------------------------------------------------ PNG */
  function drawGlyph(canvas, d, size) {
    var ctx = canvas.getContext('2d');
    canvas.width = size;
    canvas.height = size;
    ctx.clearRect(0, 0, size, size);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';

    if (d.t === 'text') {
      var fs = size * 0.3;
      ctx.font = fs + 'px ' + TEXT_FONT;
      var w = ctx.measureText(d.c).width;
      if (w > size * 0.9) {
        fs = Math.max(size * 0.05, fs * (size * 0.9) / w);
        ctx.font = fs + 'px ' + TEXT_FONT;
      }
      ctx.fillStyle = '#322a24';
      ctx.fillText(d.c, size / 2, size / 2);
    } else {
      ctx.font = Math.round(size * 0.76) + 'px ' + EMOJI_FONT;
      ctx.fillText(d.c, size / 2, size / 2 + size * 0.02);
    }
  }

  function savePng(d, size) {
    if (!d) { toast('먼저 이모지를 골라 주세요'); return; }
    var canvas = document.createElement('canvas');
    drawGlyph(canvas, d, size || 512);
    var name = 'emoji-' + d.i + '-' + (size || 512) + 'px.png';
    canvas.toBlob(function (blob) {
      if (!blob) { toast('저장에 실패했어요. 다시 눌러 주세요'); return; }
      var url = URL.createObjectURL(blob);
      var a = document.createElement('a');
      a.href = url;
      a.download = name;
      document.body.appendChild(a);
      a.click();
      if (studio && current === d) document.dispatchEvent(new Event('nld:png'));
      document.body.removeChild(a);
      setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
      toast('PNG로 저장했어요 (' + (size || 512) + '×' + (size || 512) + ')');
    }, 'image/png');
  }

  /* ------------------------------------------------ 조합함 버튼 */
  var copyBtn = $('#trayCopy');
  var pngBtn = $('#trayPng');
  var clearBtn = $('#trayClear');

  if (copyBtn) {
    copyBtn.addEventListener('click', function () {
      if (!tray.length) return;
      var text = tray.map(function (id) { return byId[id] ? byId[id].c : ''; }).join('');
      copyText(text).then(function () {
        toast(tray.length + '개를 이어 붙여 복사했어요');
      }).catch(function () {
        toast('복사가 막혀 있어요. 브라우저 권한을 확인해 주세요');
      });
    });
  }

  if (pngBtn) {
    pngBtn.addEventListener('click', function () {
      var last = tray.length ? byId[tray[tray.length - 1]] : null;
      if (!last) { toast('먼저 이모지를 담아 주세요'); return; }
      savePng(last, 512);
    });
  }

  if (clearBtn) {
    clearBtn.addEventListener('click', function () {
      if (!tray.length) return;
      tray = [];
      saveTray();
      renderTray();
      toast('조합함을 비웠어요');
    });
  }

  /* ------------------------------------------------ 검색 */
  var input = $('#q');
  var clearQ = $('#qClear');
  var main = $('#main');
  var tool = $('.tool');
  var results = null;
  var hiddenEls = [];

  if (tool && main) {
    results = document.createElement('section');
    results.className = 'section container results';
    results.id = 'results';
    results.hidden = true;
    tool.insertAdjacentElement('afterend', results);
  }

  function hideRest() {
    Array.prototype.forEach.call(main.children, function (el) {
      if (el === tool || el === results) return;
      if (el.classList.contains('hero')) return;
      if (el.style.display === 'none') return;
      hiddenEls.push([el, el.style.display]);
      el.style.display = 'none';
    });
  }

  function showRest() {
    hiddenEls.forEach(function (pair) { pair[0].style.display = pair[1]; });
    hiddenEls = [];
  }

  function makeCard(d) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'ec' + (d.t === 'text' ? ' is-text' : '');
    b.setAttribute('data-id', d.i);
    b.setAttribute('aria-label', d.c + ' 복사');
    var g = document.createElement('span');
    g.className = 'ec-g';
    g.setAttribute('aria-hidden', 'true');
    g.textContent = d.c;
    var n = document.createElement('span');
    n.className = 'ec-n';
    n.textContent = d.n;
    b.appendChild(g);
    b.appendChild(n);
    return b;
  }

  function buildGrid(list, cls) {
    var div = document.createElement('div');
    div.className = cls;
    list.forEach(function (d) { div.appendChild(makeCard(d)); });
    return div;
  }

  function matches(d, q) {
    if (!q) return false;
    var hay = norm(d.c + ' ' + d.n + ' ' + d.k);
    var parts = q.split(' ');
    for (var i = 0; i < parts.length; i++) {
      if (hay.indexOf(parts[i]) === -1) return false;
    }
    return true;
  }

  function runSearch(raw) {
    if (!results) return;
    var q = norm(raw);
    if (!q) {
      results.hidden = true;
      results.textContent = '';
      showRest();
      if (clearQ) clearQ.hidden = true;
      return;
    }
    if (clearQ) clearQ.hidden = false;

    var hits = DATA.filter(function (d) { return matches(d, q); });
    var emo = hits.filter(function (d) { return d.t === 'emoji'; });
    var txt = hits.filter(function (d) { return d.t === 'text'; });

    results.textContent = '';

    var head = document.createElement('div');
    head.className = 'results-head';
    var h2 = document.createElement('h2');
    h2.textContent = '‘' + raw.trim() + '’ 검색 결과 ' + hits.length + '개';
    var p = document.createElement('p');
    p.textContent = '카드를 누르면 복사되고 조합함에 담깁니다.';
    head.appendChild(h2);
    head.appendChild(p);
    results.appendChild(head);

    if (!hits.length) {
      var empty = document.createElement('div');
      empty.className = 'results-empty';
      empty.innerHTML = '찾는 이모지가 없습니다. ‘하트’, ‘눈물’, ‘별’, ‘크리스마스’, ‘카오모지’처럼 짧게 입력해 보세요.<br>영어(heart, cry, star)로도 찾을 수 있습니다.';
      results.appendChild(empty);
      hideRest();
      results.hidden = false;
      return;
    }

    if (emo.length) {
      var sub1 = document.createElement('h3');
      sub1.className = 'results-sub';
      sub1.textContent = '이모지 ' + emo.length;
      results.appendChild(sub1);
      results.appendChild(buildGrid(emo, 'grid-emoji'));
    }
    if (txt.length) {
      var sub2 = document.createElement('h3');
      sub2.className = 'results-sub';
      sub2.textContent = '카오모지·특수문자 ' + txt.length;
      results.appendChild(sub2);
      results.appendChild(buildGrid(txt, 'grid-text'));
    }

    hideRest();
    results.hidden = false;
  }

  if (input) {
    var timer;
    input.addEventListener('input', function () {
      clearTimeout(timer);
      var v = input.value;
      timer = setTimeout(function () { runSearch(v); }, 90);
    });
    input.addEventListener('search', function () { runSearch(input.value); });
  }

  if (clearQ && input) {
    clearQ.addEventListener('click', function () {
      input.value = '';
      runSearch('');
      input.focus();
    });
  }

  /* ------------------------------------------------ 카드 클릭 */
  document.addEventListener('click', function (ev) {
    var card = ev.target.closest ? ev.target.closest('.ec') : null;
    if (!card) return;
    var d = byId[card.getAttribute('data-id')];
    if (!d) return;
    if (card.closest('#pngStudio')) {
      selectForPng(d, card);
      return;
    }
    handleCopy(d, card);
  });

  /* ------------------------------------------------ PNG 스튜디오 */
  var studio = $('#pngStudio');
  var canvas = $('#pngCanvas');
  var pngName = $('#pngName');
  var pngSave = $('#pngSave');
  var pngGrid = $('#pngGrid');
  var pngInput = $('#pq');
  var current = null;
  var currentSize = 512;

  function selectForPng(d, card) {
    document.dispatchEvent(new Event('nld:clear'));
    current = d;
    if (pngName) pngName.textContent = d.c + '  ' + d.n;
    if (pngSave) pngSave.disabled = false;
    if (canvas) drawGlyph(canvas, d, 512);
    var prev = $('#pngGrid') ? $('#pngGrid').querySelector('.ec.is-selected') : null;
    if (prev) prev.classList.remove('is-selected');
    if (card) card.classList.add('is-selected');
  }

  if (studio) {
    Array.prototype.forEach.call(studio.querySelectorAll('.size-btn'), function (btn) {
      btn.addEventListener('click', function () {
        Array.prototype.forEach.call(studio.querySelectorAll('.size-btn'), function (b) {
          b.classList.toggle('is-active', b === btn);
        });
        currentSize = parseInt(btn.getAttribute('data-size'), 10) || 512;
      });
    });

    if (pngSave) {
      pngSave.addEventListener('click', function () { savePng(current, currentSize); });
    }

    if (pngInput && pngGrid) {
      var ptimer;
      pngInput.addEventListener('input', function () {
        clearTimeout(ptimer);
        var q = norm(pngInput.value);
        ptimer = setTimeout(function () {
          pngGrid.textContent = '';
          if (!q) {
            DATA.filter(function (d) { return d.t === 'emoji'; }).slice(0, 60).forEach(function (d) {
              pngGrid.appendChild(makeCard(d));
            });
            return;
          }
          var list = DATA.filter(function (d) { return d.t === 'emoji' && matches(d, q); }).slice(0, 120);
          if (!list.length) {
            var none = document.createElement('p');
            none.className = 'results-empty';
            none.textContent = '찾는 이모지가 없습니다. 짧게 입력해 보세요.';
            pngGrid.appendChild(none);
            return;
          }
          list.forEach(function (d) { pngGrid.appendChild(makeCard(d)); });
        }, 90);
      });
    }
  }

  /* ------------------------------------------------ 헤더 높이 */
  var header = $('.site-header');
  function syncHeader() {
    if (!header) return;
    document.documentElement.style.setProperty('--header-h', header.offsetHeight + 'px');
  }
  syncHeader();
  window.addEventListener('load', syncHeader);
  var rt;
  window.addEventListener('resize', function () {
    clearTimeout(rt);
    rt = setTimeout(syncHeader, 120);
  });

  renderTray();
})();
