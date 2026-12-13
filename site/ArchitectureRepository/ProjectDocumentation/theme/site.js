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
