// The guide's table of contents (layouts/guide.html): <guide-toc> marks the link of the section being read
// (aria-current), which the stylesheet shows on wide screens, where the table stays in view beside the text.
// Without JavaScript, the table works the same, without the mark.

// A section is the one being read once its heading has gone above this line, in px from the top of the window.
const READING_LINE = 120;

class GuideToc extends HTMLElement {
  connectedCallback() {
    this.entries = [...this.querySelectorAll('a[href^="#"]')]
      .map((link) => ({ link, heading: document.getElementById(decodeURIComponent(link.hash.slice(1))) }))
      .filter((entry) => entry.heading);
    let queued = false;
    const onScroll = () => {
      if (queued) return;
      queued = true;
      requestAnimationFrame(() => { queued = false; this.update(); });
    };
    addEventListener('scroll', onScroll, { passive: true });
    addEventListener('resize', onScroll);
    this.update();
  }

  update() {
    // The last section whose heading is above the reading line; at the very bottom of the page, the last one,
    // whose heading may never get that high.
    const atBottom = innerHeight + scrollY >= document.documentElement.scrollHeight - 2;
    let current = null;
    for (const entry of this.entries) {
      if (entry.heading.getBoundingClientRect().top <= READING_LINE) current = entry;
    }
    if (atBottom && current) current = this.entries[this.entries.length - 1];
    for (const entry of this.entries) {
      if (entry === current) entry.link.setAttribute('aria-current', 'true');
      else entry.link.removeAttribute('aria-current');
    }
  }
}

customElements.define('guide-toc', GuideToc);
