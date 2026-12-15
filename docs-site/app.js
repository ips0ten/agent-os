(() => {
  'use strict';
  const root = document.documentElement;
  const byId = id => document.getElementById(id);
  const prefs = new URLSearchParams(location.search);
  // On project Pages only the generated site may have been published.
  const owner = location.hostname.match(/^([\w-]+)\.github\.io$/)?.[1];
  const repo = location.pathname.split('/')[1];
  if (owner && repo && repo !== 'docs-site' && !repo.endsWith('.html')) {
    document.querySelectorAll('a[href^="../"]').forEach(link => {
      const path = link.getAttribute('href').slice(3);
      const view = path.endsWith('/') ? 'tree' : 'blob';
      link.href = `https://github.com/${owner}/${repo}/${view}/main/${path}`;
    });
  }
  function preference(key, fallback) {
    if (prefs.has(key)) return prefs.get(key);
    try { return localStorage.getItem('aos-' + key) || fallback; }
    catch { return fallback; }
  }
  function apply(lang, theme) {
    root.lang = lang === 'en' ? 'en' : 'ar';
    root.dir = root.lang === 'en' ? 'ltr' : 'rtl';
    root.dataset.theme = theme === 'dark' ? 'dark' : 'light';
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
  apply(preference('lang', 'ar'), preference('theme', matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'));
  byId('language').onclick = () => apply(root.lang === 'ar' ? 'en' : 'ar', root.dataset.theme);
  byId('theme').onclick = () => apply(root.lang, root.dataset.theme === 'dark' ? 'light' : 'dark');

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
  byId('close').onclick = () => dialog.close();
  document.addEventListener('keydown', event => {
    if (event.key === '/' && !dialog.open && !event.target.matches('input,select,textarea')) {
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
