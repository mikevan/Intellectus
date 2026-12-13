const siteRoot = new URL('../', document.currentScript.src);
const select = selector => document.querySelector(selector);
const root = document.documentElement;
try {
  root.dataset.mode = localStorage.getItem('intellectus-mode') || 'light';
} catch {}
select('#mode').onclick = () => {
  root.dataset.mode = root.dataset.mode === 'dark' ? 'light' : 'dark';
  try { localStorage.setItem('intellectus-mode', root.dataset.mode); } catch {}
};
const narrow = matchMedia('(max-width:850px)');
const sidebar = select('aside details');
if (sidebar) {
  sidebar.open = !narrow.matches;
  narrow.addEventListener('change', () => { sidebar.open = !narrow.matches; });
}
const dialog = select('dialog');
const query = select('#query');
function search() {
  const results = select('#results');
  results.replaceChildren();
  const term = query.value.trim().toLowerCase();
  if (!term) return;
  const matches = pages.filter(([,title,body]) => (title+' '+body).toLowerCase().includes(term));
  matches.sort((a,b) => Number(b[1].toLowerCase().includes(term))-Number(a[1].toLowerCase().includes(term)));
  for (const [url,title] of matches) {
    const a = document.createElement('a');
    a.href = new URL(url, siteRoot).href;
    a.textContent = title;
    results.append(a);
  }
  if (!matches.length) results.textContent = 'No pages found. Try a shorter phrase or browse the archive.';
}
select('#open').onclick = () => { dialog.showModal(); query.focus(); };
query.oninput = search;
if (select('#filter')) select('#filter').oninput = event => {
  const term = event.target.value.toLowerCase();
  for (const li of select('#files').children) li.hidden = !li.textContent.toLowerCase().includes(term);
};
const cases = [
  [259,196,select('#outcome')?.textContent],
  [182,96,'The driver stops before the crossing. The pedestrian passes through the lane while the car stays still.'],
  [410,211,'The pedestrian waits on the curb. The driver clears the crossing before the pedestrian enters.']
];
for (const button of document.querySelectorAll('[data-case]')) button.onclick = () => {
  const index = Number(button.dataset.case);
  const [x,y,description] = cases[index];
  for (const b of document.querySelectorAll('[data-case]')) b.setAttribute('aria-pressed', b===button);
  select('#car').setAttribute('transform','translate('+x+' 152)');
  select('#walker').setAttribute('transform','translate(328 '+y+')');
  select('#risk').style.display = index ? 'none' : '';
  select('#outcome').textContent = description;
};
