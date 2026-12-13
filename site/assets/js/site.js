// Site-wide behaviour: the light/dark theme toggle, remembering the language picked with the switch,
// and the menu button of small screens.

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

// Language: remember the visitor's pick, so the site root (/, layouts/alias.html) sends them back to it
// instead of following the browser's language.
for (const link of document.querySelectorAll('[data-lang-switch]')) {
  link.addEventListener('click', () => {
    try {
      localStorage.setItem('pets-lang', link.dataset.langSwitch);
    } catch {
      // Storage unavailable: the root page falls back to the browser's language.
    }
  });
}

// Menu of small screens: the button folds and unfolds the links (the CSS hides them under 860px).
// It closes when a link is picked (most go to a section of the same page) and with Escape.
const header = document.querySelector('.site-header');
const menuButton = header?.querySelector('[data-menu-toggle]');

const setMenu = (open) => {
  header.classList.toggle('is-open', open);
  menuButton.setAttribute('aria-expanded', String(open));
  menuButton.setAttribute('aria-label', open ? menuButton.dataset.labelClose : menuButton.dataset.labelOpen);
};

if (menuButton) {
  menuButton.addEventListener('click', () => setMenu(!header.classList.contains('is-open')));
  for (const link of header.querySelectorAll('.site-nav a')) {
    link.addEventListener('click', () => setMenu(false));
  }
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && header.classList.contains('is-open')) {
      setMenu(false);
      menuButton.focus();
    }
  });
}

// Code blocks with a "Copy" button (<copy-code>: the Markdown pages' blocks, layouts/_markup/render-codeblock.html,
// and the Codex paths of a pet's page). Labels come from its data-copy and data-copied attributes. Without
// JavaScript, or where the clipboard can't be written (an insecure page), there is no button.
class CopyCode extends HTMLElement {
  connectedCallback() {
    const pre = this.querySelector('pre');
    if (!pre || !navigator.clipboard?.writeText || this.querySelector('.copy-button')) return;
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'copy-button';
    button.textContent = this.dataset.copy;
    // Said by screen readers once copied: the button's new label alone may not be.
    const status = document.createElement('span');
    status.className = 'visually-hidden';
    status.setAttribute('role', 'status');
    let timer;
    button.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(pre.textContent.replace(/\n$/, ''));
      } catch {
        return; // permission refused: nothing copied, nothing said
      }
      button.textContent = status.textContent = this.dataset.copied;
      clearTimeout(timer);
      timer = setTimeout(() => { button.textContent = this.dataset.copy; status.textContent = ''; }, 2000);
    });
    this.append(button, status);
  }
}
customElements.define('copy-code', CopyCode);
