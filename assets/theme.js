'use strict';
(() => {
  const key = 'zer0patch-theme';
  const root = document.documentElement;
  let mode = 'light';
  try {
    if (localStorage.getItem(key) === 'dark') mode = 'dark';
  } catch {}
  const apply = () => {
    const dark = mode === 'dark';
    root.dataset.theme = mode;
    const color = document.querySelector('meta[name="theme-color"]');
    if (color) color.content = dark ? '#121b34' : '#ffffff';
    const button = document.querySelector('.theme-toggle');
    if (!button) return;
    button.hidden = false;
    button.setAttribute('aria-pressed', String(dark));
    button.title = dark ? 'Switch to light mode' : 'Switch to dark mode';
  };
  apply();
  document.addEventListener('DOMContentLoaded', () => {
    apply();
    document.querySelector('.theme-toggle').addEventListener('click', () => {
      mode = mode === 'dark' ? 'light' : 'dark';
      try { localStorage.setItem(key, mode); } catch {}
      apply();
    });
  });
})();
