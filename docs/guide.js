const menu = document.querySelector('aside details');
const languages = document.querySelector('header details');
const compact = matchMedia('(max-width:850px)');
const links = [...document.querySelectorAll('nav a')];
const headings = links.map(a => document.getElementById(a.hash.slice(1)));
let current;
function indicateSection() {
  const index = window.scrollY + innerHeight >= document.documentElement.scrollHeight - 2
    ? links.length - 1 : Math.max(0, headings.findLastIndex(h => h.getBoundingClientRect().top <= 150));
  if (current === links[index]) return;
  current?.removeAttribute('aria-current');
  current = links[index];
  current.setAttribute('aria-current', 'location');
  for (const a of languages.querySelectorAll('a')) a.hash = current.hash;
}
function resize() {
  menu.open = !compact.matches;
  indicateSection();
}
resize();
compact.addEventListener('change', resize);
addEventListener('scroll', indicateSection, {passive:true});
addEventListener('load', indicateSection);
document.addEventListener('click', event => {
  if (!languages.contains(event.target)) languages.open = false;
  if (compact.matches && !menu.querySelector('summary').contains(event.target)) menu.open = false;
});
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return;
  for (const panel of [languages, menu]) {
    if (panel.open && (panel === languages || compact.matches)) {
      panel.open = false;
      panel.querySelector('summary').focus();
    }
  }
});
const labels = document.body.dataset;
for (const pre of document.querySelectorAll('pre')) {
  const button = document.createElement('button');
  button.className = 'copy';
  button.textContent = labels.copy;
  button.setAttribute('aria-live', 'polite');
  pre.before(button);
  button.onclick = async () => {
    try {
      await navigator.clipboard.writeText(pre.textContent);
      button.textContent = labels.copied;
    } catch {
      getSelection().selectAllChildren(pre);
      button.textContent = labels.fallback;
    }
    setTimeout(() => button.textContent = labels.copy, 2000);
  };
}
if (location.hash === '#arabic') location.replace('ar.html');
