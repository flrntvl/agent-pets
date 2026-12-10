// Light/dark theme.
// head.html sets <html data-theme> before first paint: the visitor's saved choice, else the system setting.
// This script wires the header button, saves the visitor's choice in localStorage ("pets-theme"),
// and keeps following the system setting (e.g. macOS switching to dark at sunset) until the visitor picks one.
const KEY = 'pets-theme';
const root = document.documentElement;
const buttons = document.querySelectorAll('[data-theme-toggle]');
const systemDark = window.matchMedia('(prefers-color-scheme: dark)');

const savedTheme = () => {
  try {
    const theme = localStorage.getItem(KEY);
    return theme === 'dark' || theme === 'light' ? theme : null;
  } catch {
    // Storage can be unavailable (private mode, blocked cookies): the choice just isn't remembered.
    return null;
  }
};

const sync = () => {
  for (const button of buttons) {
    button.setAttribute('aria-pressed', String(root.dataset.theme === 'dark'));
  }
};

for (const button of buttons) {
  button.addEventListener('click', () => {
    const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
    root.dataset.theme = next;
    try {
      localStorage.setItem(KEY, next);
    } catch {
      // See savedTheme().
    }
    sync();
  });
}

systemDark.addEventListener('change', (event) => {
  if (savedTheme()) return;
  root.dataset.theme = event.matches ? 'dark' : 'light';
  sync();
});

sync();
