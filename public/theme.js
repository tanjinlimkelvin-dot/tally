// Appearance: Auto follows the phone; Light / Dark override it. Runs in <head> before the page paints,
// so a forced theme never flashes the other one first.
(() => {
  const KEY = 'appearance', LABEL = { auto: 'Auto', light: 'Light', dark: 'Dark' };
  const ICON = {
    auto: '<circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 0 16z" fill="currentColor" stroke="none"/>',
    light: '<circle cx="12" cy="12" r="4"/><path d="M12 2.8v2M12 19.2v2M5.5 5.5l1.4 1.4M17.1 17.1l1.4 1.4M2.8 12h2M19.2 12h2M5.5 18.5l1.4-1.4M17.1 6.9l1.4-1.4"/>',
    dark: '<path d="M19.5 14.6A7.8 7.8 0 0 1 9.4 4.5a7.8 7.8 0 1 0 10.1 10.1z"/>',
  };
  const root = document.documentElement, sys = matchMedia('(prefers-color-scheme: dark)');
  const read = () => { const m = localStorage.getItem(KEY); return m in LABEL ? m : 'auto'; };
  function apply() {
    const mode = read();
    if (mode === 'auto') delete root.dataset.theme; else root.dataset.theme = mode;
    const dark = mode === 'dark' || (mode === 'auto' && sys.matches);
    for (const m of document.querySelectorAll('meta[name="theme-color"]')) { m.removeAttribute('media'); m.content = dark ? '#000000' : '#f2f2f7'; }
    const pick = document.getElementById('theme');
    if (!pick) return;
    pick.querySelector('svg').innerHTML = ICON[mode];   // fixed in-file SVG paths, never user input
    pick.querySelector('select').value = mode;
    pick.title = `Appearance: ${LABEL[mode]}`;
  }
  apply();
  sys.addEventListener('change', apply);
  document.addEventListener('DOMContentLoaded', () => {
    apply();
    document.getElementById('theme')?.querySelector('select').addEventListener('change', e => {
      if (e.target.value === 'auto') localStorage.removeItem(KEY); else localStorage.setItem(KEY, e.target.value);
      apply();
    });
  });
})();
