/* Jai Bharath — site interactions (vanilla JS, no dependencies) */
(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));

  /* ---------- Mobile nav ---------- */
  const burger = $('.burger'), nav = $('.nav');
  if (burger) burger.addEventListener('click', () => {
    nav.classList.toggle('open');
    nav.style.top = $('.header').getBoundingClientRect().bottom + 'px';
    burger.setAttribute('aria-expanded', nav.classList.contains('open'));
  });
  $$('.nav > li > button').forEach(b => b.addEventListener('click', () => {
    if (window.innerWidth <= 1240) b.parentElement.classList.toggle('exp');
  }));

  /* ---------- Toast ---------- */
  const toast = $('#toast');
  function showToast(msg) {
    if (!toast) return;
    $('span', toast).textContent = msg;
    toast.classList.add('show');
    clearTimeout(showToast.t);
    showToast.t = setTimeout(() => toast.classList.remove('show'), 4200);
  }
  window.jbToast = showToast;

  /* ---------- Website-built controls (no native dropdowns, pickers or bubbles) ---------- */
  $$('form').forEach(f => f.noValidate = true);
  const CHEV = '<svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.8"><path d="m3 4.5 3 3 3-3"/></svg>';
  const openSelects = new Set();
  function enhanceSelect(sel) {
    if (sel.closest('.cselect')) return;
    const wrap = document.createElement('div'); wrap.className = 'cselect';
    sel.parentNode.insertBefore(wrap, sel); wrap.appendChild(sel);
    sel.tabIndex = -1;
    const btn = document.createElement('button'); btn.type = 'button'; btn.className = 'cs-btn';
    btn.setAttribute('aria-haspopup', 'listbox');
    if (sel.getAttribute('aria-label')) btn.setAttribute('aria-label', sel.getAttribute('aria-label'));
    const list = document.createElement('ul'); list.className = 'cs-list'; list.setAttribute('role', 'listbox');
    wrap.append(btn, list);
    let act = -1;
    const opts = () => Array.from(sel.options);
    function paint() {
      const o = sel.options[sel.selectedIndex];
      btn.innerHTML = `<span>${o ? o.text : ''}</span>${CHEV}`;
      btn.classList.toggle('ph', !sel.value);
      list.innerHTML = opts().map((o, i) => `<li role="option" data-i="${i}" class="${o.value === '' ? 'ph ' : ''}${i === sel.selectedIndex ? 'sel' : ''}" aria-selected="${i === sel.selectedIndex}">${o.text}</li>`).join('');
    }
    function open() {
      openSelects.forEach(c => c !== close && c());
      const r = btn.getBoundingClientRect();
      wrap.classList.toggle('up', innerHeight - r.bottom < 280 && r.top > 300);
      wrap.classList.add('open'); openSelects.add(close);
      act = sel.selectedIndex; mark();
      const s = list.querySelector('.sel'); if (s) list.scrollTop = s.offsetTop - 80;
    }
    function close() { wrap.classList.remove('open'); openSelects.delete(close); }
    function mark() { $$('li', list).forEach((li, i) => li.classList.toggle('act', i === act)); const a = list.children[act]; if (a) a.scrollIntoView({ block: 'nearest' }); }
    function pick(i) {
      sel.selectedIndex = i; paint(); close(); btn.focus();
      sel.dispatchEvent(new Event('change', { bubbles: true }));
    }
    btn.addEventListener('click', () => wrap.classList.contains('open') ? close() : open());
    list.addEventListener('mousedown', e => e.preventDefault());
    list.addEventListener('click', e => { const li = e.target.closest('li'); if (li) pick(+li.dataset.i); });
    btn.addEventListener('keydown', e => {
      const n = sel.options.length, isOpen = wrap.classList.contains('open');
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault(); if (!isOpen) { open(); return; }
        act = Math.max(0, Math.min(n - 1, act + (e.key === 'ArrowDown' ? 1 : -1))); mark();
      } else if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault(); isOpen && act > -1 ? pick(act) : open();
      } else if (e.key === 'Escape' || e.key === 'Tab') close();
      else if (e.key.length === 1) {  // type-ahead
        const k = e.key.toLowerCase(), i = opts().findIndex((o, j) => j > act && o.text.toLowerCase().startsWith(k));
        const j = i > -1 ? i : opts().findIndex(o => o.text.toLowerCase().startsWith(k));
        if (j > -1) { if (!isOpen) open(); act = j; mark(); }
      }
    });
    sel.addEventListener('jb:sync', paint);
    paint();
  }
  $$('select').forEach(enhanceSelect);
  document.addEventListener('click', e => { if (!e.target.closest('.cselect')) openSelects.forEach(c => c()); });
  $$('form').forEach(f => f.addEventListener('reset', () => setTimeout(() => {
    $$('select', f).forEach(s => s.dispatchEvent(new Event('jb:sync')));
    $$('.up-name', f).forEach(n => n.textContent = 'No file chosen');
    $$('.invalid', f).forEach(clearErr);
  })));

  // file pickers
  $$('.upload input[type=file]').forEach(inp => inp.addEventListener('change', () => {
    const n = Array.from(inp.files).map(f => f.name);
    $('.up-name', inp.closest('.upload')).textContent = n.length ? n.join(', ') : 'No file chosen';
  }));

  // date of birth (day / month / year)
  $$('.dob').forEach(d => d.addEventListener('change', () => {
    const v = $$('select', d).map(s => s.value);
    d.parentElement.querySelector('input[name=dob]').value = v.every(Boolean) ? v.join(' ') : '';
  }));

  // inline validation
  const MSG = { required: 'Please fill in this field.', choose: 'Please choose an option.', pattern: 'Please enter a valid mobile number.', email: 'Please enter a valid email address.', mobile: 'Please enter a valid 10-digit mobile number.', aadhaar: 'Please enter a valid 12-digit Aadhaar card number.', appcode: 'Please enter a valid application code or mobile number.', check: 'Please confirm to continue.' };
  // Aadhaar numbers end in a Verhoeff check digit, so a mistyped number is caught here
  const VD = ['0123456789', '1234067895', '2340178956', '3401289567', '4012395678', '5987604321', '6598710432', '7659821043', '8765932104', '9876543210'];
  const VP = ['0123456789', '1576283094', '5803796142', '8916043527', '9453126870', '4286573901', '2793806415', '7046913258'];
  const KIND = {
    mobile: v => /^(?:\+?91|0)?[6-9]\d{9}$/.test(v.replace(/[\s-]/g, '')),
    aadhaar: v => { const n = v.replace(/\s/g, ''); return /^[2-9]\d{11}$/.test(n) && [...n].reverse().reduce((c, d, i) => +VD[c][VP[i % 8][d]], 0) === 0; },
    appcode: v => /^[+A-Za-z0-9][A-Za-z0-9 \/-]{3,24}$/.test(v)
  };
  $$('input[data-kind=aadhaar]').forEach(el => el.addEventListener('input', () => {
    const end = el.selectionStart === el.value.length, v = el.value.replace(/\D/g, '').slice(0, 12).replace(/(\d{4})(?=\d)/g, '$1 ');
    if (v !== el.value && (end || /[^\d ]/.test(el.value))) el.value = v;
  }));
  function holder(el) { return el.closest('.field') || el.closest('.check') || el.parentElement; }
  function clearErr(h) { h.classList.remove('invalid'); const e = h.querySelector('.err'); if (e) e.remove(); }
  function problem(el) {
    if (el.type === 'hidden' || el.disabled) return '';
    const v = (el.value || '').trim();
    if (el.type === 'checkbox') return el.required && !el.checked ? MSG.check : '';
    if (el.required && !v) return el.tagName === 'SELECT' ? MSG.choose : MSG.required;
    if (v && el.dataset.kind && !KIND[el.dataset.kind](v)) return MSG[el.dataset.kind];
    if (v && el.pattern && !new RegExp('^(?:' + el.pattern + ')$').test(v)) return MSG.pattern;
    if (v && el.type === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) return MSG.email;
    return '';
  }
  function validate(scope) {
    let first = null;
    const seen = new Set();
    $$('input,select,textarea', scope).forEach(el => {
      const h = holder(el), msg = problem(el);
      if (!seen.has(h)) { clearErr(h); seen.add(h); }
      if (msg && !h.classList.contains('invalid')) {
        h.classList.add('invalid'); h.insertAdjacentHTML('beforeend', `<small class="err">${msg}</small>`);
        if (!first) first = el;
      }
    });
    if (first) {
      const f = first.tagName === 'SELECT' ? first.closest('.cselect').querySelector('.cs-btn') : first;
      f.focus({ preventScroll: true }); f.scrollIntoView({ block: 'center', behavior: 'smooth' });
    }
    return !first;
  }
  document.addEventListener('input', e => { const h = e.target.closest && e.target.closest('.invalid'); if (h && !problem(e.target)) clearErr(h); });
  document.addEventListener('change', e => { const h = e.target.closest && e.target.closest('.invalid'); if (h && !problem(e.target)) clearErr(h); });
  window.jbValidate = validate;

  /* ---------- Modals ---------- */
  function openModal(id) { const m = $('#' + id); if (m) { m.classList.add('open'); document.documentElement.style.overflow = 'hidden'; } }
  function closeModal(m) { m.classList.remove('open'); document.documentElement.style.overflow = ''; }
  document.addEventListener('click', e => { const el = e.target.closest('[data-open]'); if (el) { e.preventDefault(); openModal(el.dataset.open); } });
  $$('.modal').forEach(m => {
    m.addEventListener('click', e => { if (e.target === m || e.target.closest('.modal-close')) closeModal(m); });
  });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') $$('.modal.open').forEach(closeModal); });

  /* ---------- Forms (front-end only, not connected to a server yet) ---------- */
  $$('form[data-enquiry]').forEach(f => f.addEventListener('submit', e => {
    e.preventDefault();
    if (!validate(f)) return;
    showToast(f.dataset.enquiry || 'Thank you. Our admissions team will call you.');
    f.reset();
    const m = f.closest('.modal'); if (m) closeModal(m);
  }));
  $$('[data-toast]').forEach(el => el.addEventListener('click', e => { e.preventDefault(); showToast(el.dataset.toast); }));

  /* ---------- Reveal + counters ---------- */
  const io = new IntersectionObserver(entries => entries.forEach(en => {
    if (!en.isIntersecting) return;
    en.target.classList.add('in');
    $$('[data-count]', en.target).forEach(countUp);
    if (en.target.dataset.count) countUp(en.target);
    io.unobserve(en.target);
  }), { threshold: .12 });
  $$('.reveal').forEach(el => io.observe(el));
  function countUp(el) {
    if (el.dataset.done) return; el.dataset.done = 1;
    const end = +el.dataset.count, suf = el.dataset.suffix || '', t0 = performance.now(), d = 1600;
    (function f(t) {
      const p = Math.min((t - t0) / d, 1), v = Math.round(end * (1 - Math.pow(1 - p, 3)));
      el.textContent = v.toLocaleString('en-IN') + suf;
      if (p < 1) requestAnimationFrame(f);
    })(t0);
  }

  /* ---------- Gallery tabs ---------- */
  $$('[data-tabs]').forEach(wrap => {
    const tabs = $$('.tab', wrap), tiles = $$('.gtile', wrap.nextElementSibling || document);
    tabs.forEach(t => t.addEventListener('click', () => {
      tabs.forEach(x => x.classList.toggle('on', x === t));
      const k = t.dataset.k;
      tiles.forEach(g => g.classList.toggle('hide', k !== 'all' && g.dataset.k !== k));
    }));
  });

  /* ---------- Apply wizard ---------- */
  const wiz = $('#wizard');
  if (wiz) {
    const panels = $$('.wpanel', wiz), steps = $$('.ws', wiz);
    let i = 0;
    const go = n => {
      i = n;
      panels.forEach((p, k) => p.classList.toggle('on', k === i));
      steps.forEach((s, k) => { s.classList.toggle('on', k === i); s.classList.toggle('done', k < i); });
      if (i === panels.length - 1) {
        const out = $('#review-out'); out.innerHTML = '';
        $$('input,select,textarea', wiz).forEach(el => {
          if (!el.name || el.type === 'checkbox' || el.hasAttribute('data-skip')) return;
          let v = el.type === 'file' ? Array.from(el.files).map(f => f.name).join(', ') : el.value;
          if (el.dataset.kind === 'aadhaar' && v) v = 'XXXX XXXX ' + v.replace(/\D/g, '').slice(-4);
          out.insertAdjacentHTML('beforeend', `<dt>${el.dataset.label || el.name}</dt><dd>${v ? v.replace(/</g, '&lt;') : '—'}</dd>`);
        });
      }
      wiz.scrollIntoView({ behavior: 'smooth', block: 'start' });
    };
    $$('[data-next]', wiz).forEach(b => b.addEventListener('click', () => {
      if (!validate(panels[i])) return;
      go(i + 1);
    }));
    $$('[data-prev]', wiz).forEach(b => b.addEventListener('click', () => go(i - 1)));
    wiz.addEventListener('submit', e => {
      e.preventDefault();
      if (!validate($('#declare').closest('.check'))) return;
      const val = n => (wiz.elements[n] || {}).value || '';
      try { sessionStorage.setItem('jb-application', JSON.stringify({ name: val('name'), course: val('course'), ref: val('mobile') })); } catch (_) {}
      showToast('Details saved. Continue to the application fee.');
      setTimeout(() => location.href = wiz.dataset.next, 1400);
    });
  }

  /* ---------- Application fee and coupon ---------- */
  const pay = $('#payform');
  if (pay) {
    const FEE = 1000, COUPONS = { JB10: 10 };     // code: percent off
    const rs = n => '₹' + n.toLocaleString('en-IN');
    const code = $('#coupon'), msg = $('#coupon-msg'), soon = $('#pay-soon');
    let used = '';
    const due = () => FEE - Math.round(FEE * (COUPONS[used] || 0) / 100);
    const draw = () => {
      $('#pay-off').hidden = !used; $('#pay-code').textContent = used; $('#pay-less').textContent = '− ' + rs(FEE - due());
      $('#pay-total').textContent = rs(due()); $('#pay-go span').textContent = 'Pay ' + rs(due()); $('#pay-soon-amt').textContent = rs(due());
    };
    const say = (t, ok) => { msg.textContent = t; msg.className = 'cp-msg ' + (ok ? 'ok' : 'bad'); };
    const apply = () => {
      const c = code.value.trim().toUpperCase();
      if (!c) { say('Enter a coupon code.'); return; }
      if (!Object.hasOwn(COUPONS, c)) { used = ''; draw(); say('This coupon code is not valid.'); return; }
      used = c; code.value = c; draw(); say(`Coupon applied. You save ${rs(FEE - due())} (${COUPONS[c]}%).`, true);
    };
    const open = () => {
      const n = $('#appno'); if (!validate(n.closest('.field'))) return;
      $('#pay-details').hidden = false; $('#pay-ref').textContent = n.value.trim(); $('#pay-lookup').hidden = true;
    };
    $('#pay-lookup').addEventListener('click', open);
    $('#appno').addEventListener('input', e => { $('#pay-ref').textContent = e.target.value.trim(); });
    $('#appno').addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); open(); } });
    $('#coupon-go').addEventListener('click', apply);
    code.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); apply(); } });
    $('#coupon-x').addEventListener('click', () => { used = ''; code.value = ''; draw(); say('Coupon removed.', true); });
    let app = null; try { app = JSON.parse(sessionStorage.getItem('jb-application')); } catch (_) {}
    if (app && app.ref) {
      $('#appno').value = app.ref;
      [['#pay-name', app.name], ['#pay-course', app.course]].forEach(([k, v]) => { if (v) { $(k).textContent = v; $(k).parentElement.hidden = false; } });
      open();
    }
    draw();
    pay.addEventListener('submit', e => {
      e.preventDefault();
      if (!validate($('#appno').closest('.field'))) return;
      const to = pay.dataset.gateway;
      if (!to) { soon.hidden = false; soon.scrollIntoView({ behavior: 'smooth', block: 'center' }); return; }
      const u = new URL(to, location.href); u.searchParams.set('amount', due()); if (used) u.searchParams.set('coupon', used);
      location.href = u;
    });
  }

  /* ---------- Home: course fan ---------- */
  const fan = $('.fan');
  if (fan) {
    const cards = $$('.fcard', fan), n = cards.length, stage = $('.fan-stage', fan), go = $('#fan-go'), names = $$('.cindex a');
    let cur = 0, timer = 0, seen = false, held = false, over = false;
    const still = matchMedia('(prefers-reduced-motion:reduce)').matches;
    const place = () => {
      const w = stage.clientWidth, cw = cards[0].offsetWidth, side = w < 620 ? 1 : w < 1080 ? 2 : 3;
      // cards stand next to each other, a little smaller towards the edge, so every name stays readable
      const size = [1, .9, .8, .71, .62], half = cw / 2 + cw * size.slice(1, side + 1).reduce((a, b) => a + b, 0);
      const lap = Math.max((half - w / 2) / side, -14), pos = [0];
      for (let a = 1; a <= side + 1; a++) pos[a] = pos[a - 1] + cw * (size[a - 1] + size[a]) / 2 - lap;
      cards.forEach((c, i) => {
        let d = i - cur; if (d > n / 2) d -= n; if (d < -n / 2) d += n;
        const a = Math.abs(d), k = Math.min(a, side + 1), x = Math.sign(d) * pos[k], sc = size[k];
        c.style.transform = `translate(-50%,-50%) translateX(${x.toFixed(1)}px) scale(${sc.toFixed(3)})`;
        c.style.zIndex = 20 - a; c.classList.toggle('on', !d); c.classList.toggle('out', a > side);
        c.tabIndex = d ? -1 : 0; if (a > side) c.setAttribute('aria-hidden', 'true'); else c.removeAttribute('aria-hidden');
      });
      names.forEach(a => a.classList.toggle('on', +a.dataset.i === cur));
      go.href = cards[cur].href;
    };
    const to = i => { cur = (i + n) % n; place(); };
    const hold = () => { held = true; clearInterval(timer); };
    $('.prev', fan).addEventListener('click', () => { hold(); to(cur - 1); });
    $('.next', fan).addEventListener('click', () => { hold(); to(cur + 1); });
    fan.addEventListener('keydown', e => { const s = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (s) { e.preventDefault(); hold(); to(cur + s); } });
    let x0 = null, moved = false;
    stage.addEventListener('pointerdown', e => { x0 = e.clientX; moved = false; });
    addEventListener('pointermove', e => {
      if (x0 === null) return;
      const dx = e.clientX - x0;
      if (Math.abs(dx) > 55) { moved = true; hold(); to(cur - Math.sign(dx)); x0 = e.clientX; }
    });
    ['pointerup', 'pointercancel'].forEach(t => addEventListener(t, () => { x0 = null; }));
    stage.addEventListener('dragstart', e => e.preventDefault());
    cards.forEach((c, i) => c.addEventListener('click', e => { if (moved) { e.preventDefault(); moved = false; return; } if (i !== cur) { e.preventDefault(); hold(); to(i); } }));
    names.forEach(a => ['mouseenter', 'focus'].forEach(t => a.addEventListener(t, () => { hold(); to(+a.dataset.i); })));
    fan.addEventListener('mouseenter', () => { over = true; }); fan.addEventListener('mouseleave', () => { over = false; });
    fan.addEventListener('focusin', hold);
    if (!still && !matchMedia('(max-width:760px)').matches) {
      new IntersectionObserver(es => { seen = es[0].isIntersecting; }, { threshold: .4 }).observe(fan);
      timer = setInterval(() => { if (seen && !over && !held && !document.hidden) to(cur + 1); }, 3200);
    }
    new ResizeObserver(place).observe(stage);
    place(); fan.classList.add('ready');
  }

  /* ---------- Course finder ---------- */
  const finder = $('#finder');
  if (finder && window.JB_COURSES) initFinder();

  function initFinder() {
    const C = window.JB_COURSES;
    $('#ctable table, table#ctable')?.classList.add('m-stack');
    const grid = $('#ccards'), table = $('#ctable tbody'), count = $('#count'), chips = $('#chips'), empty = $('#empty');
    const q = $('#q'), sort = $('#sort');
    const compare = new Set();
    let view = 'grid';

    // preset from URL (?level=..., ?q=...)
    const params = new URLSearchParams(location.search);
    ['qual', 'level', 'area', 'inst', 'uni', 'dur', 'addon'].forEach(k => {
      const v = params.get(k); if (!v) return;
      $$(`input[name="${k}"]`).forEach(i => { if (i.value === v) i.checked = true; });
    });
    if (params.get('q')) q.value = params.get('q');

    const checked = name => $$(`input[name="${name}"]:checked`).map(i => i.value);
    const match = (c) => {
      const s = q.value.trim().toLowerCase();
      if (s && !(c.name + ' ' + c.keywords).toLowerCase().includes(s)) return false;
      for (const k of ['qual', 'level', 'area', 'inst', 'uni', 'dur', 'addon']) {
        const sel = checked(k);
        if (sel.length && !sel.some(v => (c.f[k] || []).includes(v))) return false;
      }
      return true;
    };

    function render() {
      let list = C.filter(match);
      const s = sort.value;
      if (s === 'name') list.sort((a, b) => a.name.localeCompare(b.name));
      if (s === 'duration') list.sort((a, b) => (a.durN || 99) - (b.durN || 99));
      count.textContent = `${list.length} course${list.length === 1 ? '' : 's'} found`;
      empty.style.display = list.length ? 'none' : 'block';
      grid.style.display = list.length && view === 'grid' ? '' : 'none';
      $('#ctable').style.display = list.length && view === 'table' ? '' : 'none';
      grid.innerHTML = list.map(c => `
        <article class="ccard"><a class="cc-img" href="${c.url}" tabindex="-1" aria-hidden="true"><img src="${c.img}" alt="" loading="lazy" width="800" height="450"></a>
          <div class="cc-top"><span class="cc-ico">${c.icon}</span><span class="lv">${c.level}</span><span class="cc-id">#${String(C.indexOf(c) + 1).padStart(2, '0')}</span></div>
          <h3><a href="${c.url}">${c.name}</a></h3>
          <div class="cc-meta">
            <div><span>Duration</span><b>${c.duration}</b></div>
            <div><span>Eligibility</span><b>${c.entry}</b></div>
            <div class="w"><span>Institution</span><b>${c.inst}</b></div>
          </div>
          <div class="acts">
            <a class="btn btn-ghost btn-sm" href="${c.url}">View Course</a>
            <a class="btn btn-primary btn-sm" href="${window.JB_APPLY}">Apply Now</a>
            <label class="cmp"><input type="checkbox" data-cmp="${c.slug}" ${compare.has(c.slug) ? 'checked' : ''}><span>Compare</span></label>
          </div>
        </article>`).join('');
      table.innerHTML = list.map(c => `<tr><td><b><a href="${c.url}">${c.name}</a></b></td><td data-label="Level">${c.level}</td><td data-label="Duration">${c.duration}</td><td data-label="Eligibility">${c.entry}</td><td data-label="Institution">${c.inst}</td></tr>`).join('');
      // chips
      const ch = [];
      $$('.fpills input:checked').forEach(i => ch.push(`<button class="chip" data-un="${i.name}|${i.value}">${i.value} ✕</button>`));
      if (q.value.trim()) ch.unshift(`<button class="chip" data-un="q|">“${q.value.trim().replace(/</g, '&lt;')}” ✕</button>`);
      if (ch.length) ch.push('<button class="chip clear" data-clear>Clear All</button>');
      chips.innerHTML = ch.join('');
      $$('.fpill').forEach(p => { const n = $$('input:checked', p).length; $('.fp-n', p).textContent = n || ''; p.classList.toggle('has', n > 0); });
    }

    finder.addEventListener('change', e => {
      if (e.target.matches('[data-cmp]')) {
        const id = e.target.dataset.cmp;
        if (e.target.checked) {
          if (compare.size >= 3) { e.target.checked = false; showToast('You can compare up to three courses.'); return; }
          compare.add(id);
        } else compare.delete(id);
        updCompare(); return;
      }
      render();
    });
    q.addEventListener('input', render);
    sort.addEventListener('change', render);
    chips.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      if (b.hasAttribute('data-clear')) clearAll();
      else {
        const [n, v] = b.dataset.un.split('|');
        if (n === 'q') q.value = '';
        else $$(`input[name="${n}"]`).forEach(i => { if (i.value === v) i.checked = false; });
      }
      render();
    });
    function clearAll() { q.value = ''; $$('.fpills input').forEach(i => i.checked = false); render(); }
    $$('[data-clear-all]').forEach(b => b.addEventListener('click', clearAll));
    $$('[data-view]').forEach(b => b.addEventListener('click', () => {
      view = b.dataset.view; $$('[data-view]').forEach(x => x.classList.toggle('on', x === b)); render();
    }));
    // filter pills (website-built popovers)
    const pills = $$('.fpill');
    const closePills = except => pills.forEach(p => p !== except && p.classList.remove('open'));
    pills.forEach(p => {
      $('.fp-btn', p).addEventListener('click', () => {
        const o = !p.classList.contains('open'); closePills(p); p.classList.toggle('open', o);
        if (o) { const r = $('.fp-btn', p).getBoundingClientRect(); p.classList.toggle('right', r.left + 300 > innerWidth); }
      });
      $('.fp-clear', p).addEventListener('click', () => { $$('input', p).forEach(i => i.checked = false); render(); });
    });
    document.addEventListener('click', e => { if (!e.target.closest('.fpill')) closePills(); });
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape') closePills();
      if (e.key === '/' && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) { e.preventDefault(); q.focus(); }
    });
    // pathway cards set the qualification filter
    $$('.path[data-qual]').forEach(b => b.addEventListener('click', () => {
      $$('input[name="qual"]').forEach(i => i.checked = i.value === b.dataset.qual);
      render(); $('#finder-sec').scrollIntoView({ behavior: 'smooth' });
    }));

    const bar = $('#compare-bar');
    function updCompare() {
      bar.classList.toggle('show', compare.size > 0);
      $('span', bar).textContent = `${compare.size} of 3 selected to compare`;
    }
    $('#do-compare').addEventListener('click', () => {
      const list = C.filter(c => compare.has(c.slug));
      if (list.length < 2) { showToast('Select at least two courses to compare.'); return; }
      const rows = [['Level', 'level'], ['Duration', 'duration'], ['Entry', 'entry'], ['Institution', 'inst']];
      $('#compare-out').innerHTML = `<div class="table-wrap"><table class="data"><thead><tr><th></th>${list.map(c => `<th>${c.name}</th>`).join('')}</tr></thead><tbody>${rows.map(r => `<tr><td><b>${r[0]}</b></td>${list.map(c => `<td>${c[r[1]]}</td>`).join('')}</tr>`).join('')}<tr><td></td>${list.map(c => `<td><a class="btn btn-ghost btn-sm" href="${c.url}">View Course</a></td>`).join('')}</tr></tbody></table></div>`;
      openModal('compare-modal');
    });
    $('#clear-compare').addEventListener('click', () => { compare.clear(); $$('[data-cmp]').forEach(i => i.checked = false); updCompare(); });
    render();
  }

  /* ---------- Add-on explorer ---------- */
  const xp = $('#explore');
  if (xp) {
    const tabs = $$('.xtabs .tab', xp), cards = $$('.xcard', xp), q = $('#xq'), none = $('.xempty', xp);
    let g = tabs[0].dataset.g;
    const draw = () => {
      const words = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      let n = 0;
      cards.forEach(c => {
        const ok = words.length ? words.every(w => c.dataset.s.includes(w)) : c.dataset.g === g;
        c.classList.toggle('hide', !ok); if (ok) n++;
      });
      tabs.forEach(t => t.classList.toggle('on', !words.length && t.dataset.g === g));
      none.hidden = n > 0;
    };
    tabs.forEach(t => t.addEventListener('click', () => { g = t.dataset.g; q.value = ''; draw(); }));
    q.addEventListener('input', draw);
    draw();
  }

  /* ---------- Course page: current section in the contents list ---------- */
  const tl = $('.toc-list');
  if (tl) {
    const links = $$('a', tl), heads = links.map(a => document.getElementById(a.hash.slice(1)));
    let cur = null, tick = false;
    const spy = () => {
      tick = false;
      let k = 0; heads.forEach((h, i) => { if (h && h.getBoundingClientRect().top < 170) k = i; });
      if (links[k] === cur) return;
      if (cur) cur.classList.remove('on');
      cur = links[k]; cur.classList.add('on');
      tl.scrollTop = cur.offsetTop - tl.offsetTop - tl.clientHeight / 2;
    };
    addEventListener('scroll', () => { if (!tick) { tick = true; requestAnimationFrame(spy); } }, { passive: true });
    spy();
  }

  /* ---------- Phones: foldable course sections, short lists, stacked tables ---------- */
  $$('main table.data').forEach(t => {
    const h = $$('thead th', t).map(x => x.textContent.trim());
    if (!h.length || t.closest('#ctable, #compare-modal')) return;
    t.classList.add('m-stack');
    $$('tbody tr', t).forEach(r => $$('td', r).forEach((d, i) => { if (h[i] && (i || h.length > 3)) d.dataset.label = h[i]; }));
  });
  const phone = matchMedia('(max-width:760px)');
  const secs = $$('.course-main > section:not(.cpair), .course-main > .cpair > article').filter(x => $(':scope > h2', x));
  if (secs.length) {
    const bar = document.createElement('div'), all = document.createElement('button');
    bar.className = 'm-all'; bar.innerHTML = '<span>' + secs.length + ' sections. Tap a heading to open it.</span>';
    all.type = 'button'; bar.append(all); $('.course-main').prepend(bar);
    const sync = () => {
      secs.forEach(x => {
        const h = $(':scope > h2', x);
        if (phone.matches) { h.setAttribute('role', 'button'); h.tabIndex = 0; h.setAttribute('aria-expanded', x.classList.contains('open')); }
        else ['role', 'tabindex', 'aria-expanded'].forEach(a => h.removeAttribute(a));
      });
      all.textContent = secs.every(x => x.classList.contains('open')) ? 'Close all' : 'Open all';
    };
    secs.forEach((x, i) => {
      x.classList.add('m-sec'); if (i < 2) x.classList.add('open');
      const h = $(':scope > h2', x), flip = () => { if (phone.matches) { x.classList.toggle('open'); sync(); } };
      h.addEventListener('click', flip);
      h.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); flip(); } });
    });
    all.addEventListener('click', () => { const open = !secs.every(x => x.classList.contains('open')); secs.forEach(x => x.classList.toggle('open', open)); sync(); });
    const show = hash => { const t = hash.length > 1 && document.getElementById(hash.slice(1)), x = t && t.closest('.m-sec'); if (x) { x.classList.add('open'); sync(); if (phone.matches) x.scrollIntoView({ behavior: 'instant' }); } };
    addEventListener('hashchange', () => show(location.hash));
    phone.addEventListener('change', sync);
    sync(); show(location.hash);
    if (location.hash) addEventListener('load', () => setTimeout(() => show(location.hash), 60));
  }
  const more = (box, label, cls, on) => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'm-more'; b.textContent = label;
    b.addEventListener('click', () => { box.classList.toggle(cls, on); b.hidden = true; evenAll(); });
    box.after(b); return b;
  };
  $$('main .kgrid').filter(g => g.children.length > 5 && !g.closest('.course-main')).forEach(g => {
    g.classList.add('m-short'); more(g, 'Show all ' + g.children.length, 'm-short', false);
  });
  /* long lists of placed students open with a button */
  $$('.pcard.many').forEach(c => {
    const ul = $('ul', c), n = ul.children.length, b = document.createElement('button');
    const cap = () => phone.matches ? 9 : c.closest('.course-main') ? 12 : 16;
    const draw = () => { const hide = n > cap(); b.hidden = !hide; c.classList.toggle('short', hide && !c._open); };
    b.type = 'button'; b.className = 'btn btn-ghost btn-sm p-all'; b.textContent = `Show all ${n} students`; b.setAttribute('aria-expanded', 'false'); ul.after(b);
    b.addEventListener('click', () => {
      c._open = !c._open; b.textContent = c._open ? 'Show fewer' : `Show all ${n} students`; b.setAttribute('aria-expanded', c._open); draw();
      if (!c._open) c.scrollIntoView({ block: 'nearest' });
    });
    phone.addEventListener('change', draw); draw();
  });
  /* cards in one grid show the same number of text lines; the rest opens with Read more */
  const groups = [];
  function even(cells) {
    const live = cells.filter(x => x.box.getClientRects().length);
    if (!live.length) return;
    live.forEach(x => { x.box.classList.remove('clamp'); x.h.style.minHeight = ''; });
    const lines = live.map(x => Math.round(x.box.scrollHeight / parseFloat(getComputedStyle(x.box.firstElementChild).lineHeight)));
    const k = Math.min(Math.max(Math.min(...lines), 3), phone.matches ? 4 : 6);
    live.forEach((x, i) => {
      x.b.hidden = lines[i] <= k; x.box.style.setProperty('--k', k);
      x.box.classList.toggle('clamp', lines[i] > k && !x.open);
    });
    const rows = new Map();
    live.forEach(x => { const t = Math.round(x.c.getBoundingClientRect().top); rows.set(t, [...(rows.get(t) || []), x]); });
    rows.forEach(r => { if (r.length < 2) return; const m = Math.max(...r.map(x => x.h.offsetHeight)); r.forEach(x => { x.h.style.minHeight = m + 'px'; }); });
  }
  function evenAll() { groups.forEach(even); }
  const ro = new ResizeObserver(es => es.forEach(e => {
    const w = Math.round(e.contentRect.width), g = e.target;
    if (w && g._w !== w) even(g._cells);
    g._w = w;
  }));
  const evenGrid = (g, list) => {
    const cells = list.map(([c, h, rest]) => {
      const box = document.createElement('div'), b = document.createElement('button'), x = { c, h, box, b, open: false };
      box.className = 'q-fold'; rest[0].before(box); box.append(...rest);
      b.type = 'button'; b.className = 'q-read'; b.hidden = true; b.textContent = 'Read more'; b.setAttribute('aria-expanded', 'false'); box.after(b);
      b.addEventListener('click', () => {
        x.open = !x.open; box.classList.toggle('clamp', !x.open); c.classList.toggle('m-full', x.open);
        b.textContent = x.open ? 'Read less' : 'Read more'; b.setAttribute('aria-expanded', x.open);
        if (phone.matches) c.scrollIntoView({ block: 'nearest' });
      });
      return x;
    });
    g._cells = cells; groups.push(cells); ro.observe(g);
  };
  if (document.fonts) document.fonts.ready.then(evenAll);
  /* phones: cards sit two in a row; long text folds and opens at full width */
  const fold = (els, item, min) => {
    if (!els.length || els.reduce((n, e) => n + e.textContent.trim().length, 0) < min) return;
    const box = document.createElement('div'), b = document.createElement('button');
    box.className = 'm-fold m-clamp'; els[0].before(box); box.append(...els);
    b.type = 'button'; b.className = 'm-read'; b.textContent = 'Read more'; b.setAttribute('aria-expanded', 'false'); box.after(b);
    b.addEventListener('click', () => {
      const open = box.classList.toggle('m-clamp') === false;
      if (item) item.classList.toggle('m-full', open);
      b.textContent = open ? 'Read less' : 'Read more'; b.setAttribute('aria-expanded', open);
      if (item && phone.matches) item.scrollIntoView({ block: 'nearest' });
    });
  };
  $$('main .kgrid, main .tgrid, main .grid, main .fill:not(.policy), main .ig-cards, main .paths, main .stepper, main .xgrid, main .related, main .cpair, main .inums').forEach(g => {
    if (g.closest('.course-main') && g.matches('.cpair')) return;
    g.classList.add('m-grid');
    const list = [];
    [...g.children].forEach(c => {
      if ($('form, table, details, input, .kgrid, .grid', c)) { c.classList.add('m-full', 'm-fix'); return; }
      if (!c.matches('.kcard, .tcard, .card, .card-dark, .inum, .cpair > article')) return;
      const h = $('h2, h3', c); if (!h) return;
      const rest = []; let n = h.nextElementSibling;
      while (n && n.matches('p')) { rest.push(n); n = n.nextElementSibling; }
      if (rest.length) list.push([c, h, rest]);
    });
    if (list.length > 1) evenGrid(g, list);
  });
  $$('main .ticks, main .apply-steps').forEach(g => {
    const n = [...g.children].map(x => x.textContent.trim().length);
    if (n.length > 1 && Math.max(...n) < 75) g.classList.add('m-grid');
  });
  /* long opening text on split bands: first paragraph, then the rest on request */
  $$('main .psplit > .stack').forEach(c => {
    const ps = $$(':scope > p', c).slice(1).filter((p, i, a) => !i || a[i - 1].nextElementSibling === p);
    fold(ps, null, 260);
  });
  const cards = $('#ccards');
  if (cards) {
    const b = more(cards, '', 'all', true);
    const upd = () => { const n = cards.children.length; b.textContent = 'Show all ' + n + ' courses'; b.hidden = n < 9 || cards.classList.contains('all'); };
    new MutationObserver(upd).observe(cards, { childList: true }); upd();
  }
})();
