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
let index;
function search() {
  const results = select('#results');
  results.replaceChildren();
  const term = query.value.trim().toLowerCase();
  if (!index || !term) return;
  const words = term.split(/\s+/);
  const ranked = [];
  for (const [url,title,body] of index) {
    const heading = title.toLowerCase();
    const text = heading+' '+body.toLowerCase();
    if (!words.every(word => text.includes(word))) continue;
    const score = (url.includes('/') ? 0 : 100) + (heading.includes(term) ? 10 : 0)
      + words.filter(word => heading.includes(word)).length;
    ranked.push({url,title,score});
  }
  for (const {url,title} of ranked.sort((a,b) => b.score-a.score)) {
    const a = document.createElement('a');
    a.href = new URL(url, siteRoot).href;
    a.textContent = title;
    results.append(a);
  }
  if (!ranked.length) results.textContent = 'No pages found. Try a shorter phrase or browse the archive.';
}
select('#open').onclick = () => {
  dialog.showModal();
  query.focus();
  if (index || select('#search-data')) return;
  const script = document.createElement('script');
  script.id = 'search-data';
  script.src = new URL('search.js', siteRoot).href;
  script.onload = () => { index = pages; search(); };
  script.onerror = () => { script.remove(); select('#results').textContent = 'Search unavailable. Reopen to retry.'; };
  document.head.append(script);
};
query.oninput = search;
if (select('#filter')) select('#filter').oninput = event => {
  const term = event.target.value.trim().toLowerCase();
  let total = 0;
  for (const section of select('#files').children) {
    let count = 0;
    for (const li of section.querySelectorAll('li')) {
      li.hidden = !li.textContent.toLowerCase().includes(term);
      if (!li.hidden) count++;
    }
    section.hidden = count === 0;
    section.open = !!term && count > 0;
    section.querySelector('summary span').textContent = '('+count+')';
    total += count;
  }
  select('#matches').textContent = term ? total+(total === 1 ? ' matching file' : ' matching files') : '';
};

const sample = select('#sample');
if (sample) {
  const rows = Array.from(document.querySelectorAll('#pilot tbody tr'));
  const updateComparison = () => {
    const visible = rows.filter(row => {
      row.hidden = sample.value !== 'all' && row.dataset.stage !== sample.value;
      return !row.hidden;
    });
    const differences = visible.filter(row => row.cells[6].querySelector('strong')).length;
    select('#comparison').textContent = 'The late control differs from the Python branch on '+differences+' of '+visible.length+' displayed inputs.';
  };
  sample.closest('.compare-tools').hidden = false;
  sample.addEventListener('change', updateComparison);
  updateComparison();
}
