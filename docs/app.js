(() => {
  'use strict';
  const root = document.documentElement;
  const byId = id => document.getElementById(id);
  const prefs = new URLSearchParams(location.search);
  if (location.protocol === 'file:') {
    const repository = /^https:\/\/github\.com\/ips0ten\/agent-os\/(?:blob|tree)\/main\//;
    for (const link of document.links) {
      if (repository.test(link.href)) link.href = link.href.replace(repository, '../');
    }
  }
  const replay = byId('replay');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  function onView(element, callback) {
    const observer = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      observer.disconnect();
      callback();
    });
    observer.observe(element);
  }
  if (replay) {
    const scenarios = [...document.querySelectorAll('[data-owner]')];
    const lines = [...document.querySelectorAll('.terminal li span')];
    const proof = byId('proof');
    let active = scenarios[0], frame;
    function play(button) {
      cancelAnimationFrame(frame);
      active = button;
      scenarios.forEach(el => el.setAttribute('aria-pressed', String(el === active)));
      const {owner, query, ms, ref, run} = active.dataset;
      const steps = [owner, `${query} · ${ms} ms`, ref, run];
      proof.textContent = '';
      proof.classList.add('pending');
      const start = performance.now();
      function type(now) {
        let cursor = reduced.matches ? Infinity : Math.floor((now - start) / 24);
        lines.forEach((line, i) => {
          line.textContent = steps[i].slice(0, Math.max(0, cursor));
          cursor -= steps[i].length + 6;
        });
        if (cursor < 0) frame = requestAnimationFrame(type);
        else {
          proof.textContent = `✓ Agent OS Receipt · ${owner} · 1 lookup · 1 reference · ${run} OK`;
          proof.classList.remove('pending');
        }
      }
      type(start);
    }
    scenarios.forEach(el => el.onclick = () => play(el));
    replay.onclick = () => play(active);
    onView(byId('receipt'), () => play(active));
    onView(document.querySelector('dl'), () => {
      const counters = [...document.querySelectorAll('[data-value]')].map(el => {
        const digits = el.dataset.value.split('.')[1]?.length || 0;
        return [el, +el.dataset.value, new Intl.NumberFormat('en', {minimumFractionDigits:digits, maximumFractionDigits:digits})];
      });
      const start = performance.now();
      function count(now) {
        const t = reduced.matches ? 1 : Math.min(1, (now-start)/750);
        counters.forEach(([el,value,format]) => el.textContent = format.format(value*(1-(1-t)**3)));
        if (t < 1) requestAnimationFrame(count);
      }
      requestAnimationFrame(count);
    });
  }
  const layers = [...document.querySelectorAll('.layers button')];
  for (const layer of layers) {
    const activate = () => layers.forEach(node => {
      node.setAttribute('aria-pressed', String(layer === node));
      byId(node.getAttribute('aria-controls')).hidden = layer !== node;
    });
    layer.onfocus = layer.onclick = layer.onmouseenter = activate;
  }
  function progress() {
    const length = root.scrollHeight - innerHeight;
    byId('progress').style.transform = `scaleX(${length > 0 ? scrollY / length : 0})`;
  }
  addEventListener('scroll', progress, {passive:true});
  new ResizeObserver(progress).observe(document.body);
  document.addEventListener('pointermove', event => {
    const panel = event.target.closest('.glass');
    if (!panel || reduced.matches || event.pointerType !== 'mouse') return;
    const bounds = panel.getBoundingClientRect();
    panel.style.setProperty('--x', `${event.clientX - bounds.left}px`);
    panel.style.setProperty('--y', `${event.clientY - bounds.top}px`);
  });
  function preference(key, fallback) {
    if (prefs.has(key)) return prefs.get(key);
    try { return localStorage.getItem('aos-' + key) || fallback; }
    catch { return fallback; }
  }
  function apply(lang, theme) {
    root.lang = lang === 'en' ? 'en' : 'ar';
    root.dir = root.lang === 'en' ? 'ltr' : 'rtl';
    root.dataset.theme = theme === 'dark' ? 'dark' : 'light';
    document.querySelectorAll('#domain option').forEach(option => {
      option.textContent = option.dataset[root.lang];
    });
    byId('language').textContent = root.lang === 'en' ? 'عربي' : 'EN';
    byId('theme').setAttribute('aria-pressed', String(theme === 'dark'));
    try {
      localStorage.setItem('aos-lang', root.lang);
      localStorage.setItem('aos-theme', root.dataset.theme);
    } catch { /* URL parameters also work with storage disabled. */ }
    // file: storage may be isolated by document rather than by origin.
    document.querySelectorAll('a[href]').forEach(link => {
      const path = link.getAttribute('href');
      if (!/^(index|0[1-7])\.html(?:[?#]|$)/.test(path)) return;
      const url = new URL(path, location.href);
      url.searchParams.set('lang', root.lang);
      url.searchParams.set('theme', root.dataset.theme);
      link.setAttribute('href', path.split(/[?#]/)[0] + url.search + url.hash);
    });
  }
  function saveViewUrl() {
    const url = new URL(location.href);
    url.searchParams.set('lang', root.lang);
    url.searchParams.set('theme', root.dataset.theme);
    try { history.replaceState(history.state, '', url); }
    catch { /* Some file: or restricted contexts cannot replace the URL. */ }
  }
  apply(preference('lang', 'ar'), preference('theme', 'dark'));
  function showChapter() {
    const current = document.querySelector('aside [aria-current]');
    if (!current || current.parentElement.scrollWidth <= current.parentElement.clientWidth) return;
    const nav = current.parentElement;
    const bounds = current.getBoundingClientRect();
    nav.scrollBy({left: bounds.left - nav.getBoundingClientRect().left - (nav.clientWidth-bounds.width)/2});
  }
  document.fonts.ready.then(showChapter);
  byId('language').onclick = () => {
    apply(root.lang === 'ar' ? 'en' : 'ar', root.dataset.theme);
    saveViewUrl();
    showChapter();
    if (/^#(ar|en)-/.test(location.hash)) location.hash = 'main';
  };
  byId('theme').onclick = () => {
    apply(root.lang, root.dataset.theme === 'dark' ? 'light' : 'dark');
    saveViewUrl();
  };

  const normalize = s => s.toLowerCase().normalize('NFKD').replace(/\p{M}|ـ/gu, '').replace(/[-_]/g, ' ');
  const matcher = value => {
    const words = normalize(value).trim().split(/\s+/);
    return text => words.every(word => text.includes(word));
  };
  const dialog = document.querySelector('dialog');
  const input = byId('query');
  const results = byId('results');
  const index = records.map(row => [...row, normalize(row[2] + ' ' + row[3]), normalize(row[2])]);
  function search() {
    const query = normalize(input.value.trim());
    const matches = matcher(query);
    const rank = row => row[5] === query ? 0 : matches(row[5]) ? 1 : 2;
    const rows = index.filter(([lang, path, , , text]) =>
      (!lang || lang === root.lang) && (query ? matches(text) : !path.includes('#')));
    if (query) rows.sort((a, b) => rank(a) - rank(b));
    results.replaceChildren();
    for (const [lang, path, title, body] of rows) {
      const link = document.createElement('a');
      const url = new URL(path, location.href);
      url.searchParams.set('lang', root.lang);
      url.searchParams.set('theme', root.dataset.theme);
      link.href = url;
      link.textContent = title;
      link.dir = 'auto';
      if (lang && body.trim()) {
        const excerpt = document.createElement('span');
        const offset = Math.max(0, normalize(body).indexOf(normalize(input.value.trim())) - 24);
        excerpt.textContent = (offset ? '…' : '') + body.slice(offset, offset + 125);
        link.append(excerpt);
      }
      link.onclick = () => { dialog.close(); reset(); };
      results.append(link);
    }
    if (!results.childElementCount) results.textContent = root.lang === 'ar' ? 'لا نتائج. جرّب كلمة أخرى.' : 'No matches. Try another word.';
  }
  input.oninput = search;
  input.onkeydown = event => {
    if (event.key === 'Enter') results.querySelector('a')?.click();
    if (event.key === 'Escape') { event.preventDefault(); dialog.close(); }
  };
  byId('find').onclick = () => { search(); dialog.showModal(); input.select(); };
  dialog.addEventListener('keydown', event => {
    if (!['ArrowUp','ArrowDown'].includes(event.key)) return;
    event.preventDefault();
    const options = [input, ...results.querySelectorAll('a')];
    const next = options.indexOf(document.activeElement) + (event.key === 'ArrowUp' ? -1 : 1);
    options[(next + options.length) % options.length].focus();
  });
  byId('close').onclick = () => dialog.close();
  document.addEventListener('keydown', event => {
    const slash = event.key === '/' && !event.target.matches('input,select,textarea');
    const command = (event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k';
    if ((slash || command) && !dialog.open) {
      event.preventDefault();
      byId('find').click();
    }
  });

  const field = byId('filter');
  const domain = byId('domain');
  const skills = [...document.querySelectorAll('[data-domain]')].map(el => [el, normalize(el.textContent + ' ' + el.dataset.domain)]);
  function filter() {
    const match = matcher(field.value);
    let count = 0;
    for (const [el, text] of skills) {
      el.hidden = !match(text) || (domain.value !== '' && domain.value !== el.dataset.domain);
      if (!el.hidden) count++;
    }
    byId('empty').hidden = count !== 0;
    byId('count').textContent = `${count} / ${skills.length}`;
  }
  function reset() {
    if (!field) return;
    field.value = domain.value = '';
    filter();
  }
  if (field) {
    field.oninput = domain.onchange = filter;
    byId('clear').onclick = reset;
    filter();
  }
})();
