// Galleries of pet cards (_partials/pet-card.html), as vanilla Web Components:
// - <pet-shuffle> (home page): shows `data-count` cards picked at random on each visit;
// - <pet-gallery> (gallery page): search, kind select and sort order, kept in the URL
//   (?q=…&kind=…&sort=updated|name&order=asc|desc) so that a search can be shared.
// Without JavaScript, the home page shows the newest pets and the gallery lists them all.

// Lower case, without accents: "Fantôme" matches "fantome".
const normalize = (text) => text.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();

// Each sort order's natural direction: newest first for dates, A to Z for names.
const DEFAULT_ORDER = { newest: 'desc', updated: 'desc', name: 'asc' };

class PetShuffle extends HTMLElement {
  connectedCallback() {
    const grid = this.querySelector('.gallery');
    const cards = [...grid.querySelectorAll('.card')];
    const count = Number(this.dataset.count) || cards.length;
    // Fisher–Yates shuffle, then the first `count` cards are shown; hidden ones load no sprite.
    for (let i = cards.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [cards[i], cards[j]] = [cards[j], cards[i]];
    }
    cards.forEach((card, i) => {
      card.hidden = i >= count;
      grid.append(card);
    });
  }
}

class PetGallery extends HTMLElement {
  connectedCallback() {
    this.grid = this.querySelector('.gallery');
    this.pets = [...this.grid.querySelectorAll('.card')].map((card) => ({
      card,
      name: card.dataset.name,
      kind: card.dataset.kind,
      added: card.dataset.added || '',
      // Never changed since it was added: its last change is the day it was added.
      updated: card.dataset.updated || card.dataset.added || '',
      text: normalize(card.dataset.search),
    }));
    this.search = this.querySelector('[data-search]');
    this.sort = this.querySelector('[data-sort]');
    this.kindSelect = this.querySelector('select[data-kind]'); // the cards have a data-kind too
    this.orderButton = this.querySelector('[data-order]');
    this.results = this.querySelector('[data-results]');
    this.empty = this.querySelector('[data-empty]');
    this.collator = new Intl.Collator(document.documentElement.lang);

    // Start from the URL; an unknown kind or sort order falls back to the defaults.
    const params = new URLSearchParams(window.location.search);
    this.search.value = params.get('q') || '';
    const sort = params.get('sort');
    this.sort.value = ['updated', 'name'].includes(sort) ? sort : 'newest';
    const order = params.get('order');
    this.order = ['asc', 'desc'].includes(order) ? order : DEFAULT_ORDER[this.sort.value];
    const kind = params.get('kind') || '';
    this.kindSelect.value = [...this.kindSelect.options].some((option) => option.value === kind) ? kind : '';

    this.search.addEventListener('input', () => this.update());
    this.sort.addEventListener('change', () => {
      this.order = DEFAULT_ORDER[this.sort.value]; // a new sort order starts in its natural direction
      this.update();
    });
    this.orderButton.addEventListener('click', () => {
      this.order = this.order === 'asc' ? 'desc' : 'asc';
      this.update();
    });
    this.kindSelect.addEventListener('change', () => this.update());
    this.update();
  }

  update() {
    const words = normalize(this.search.value).split(/\s+/).filter(Boolean);
    const kind = this.kindSelect.value;

    // Every word must appear in the card's name, kind, summary or id.
    const shown = this.pets.filter((pet) =>
      (!kind || pet.kind === kind)
      && words.every((word) => pet.text.includes(word)));

    // Ascending comparisons, reversed for "desc". Dates are UTC times (YYYY-MM-DDTHH:MM:SSZ), so they sort as text;
    // pets added by the same commit stay in name order.
    const direction = this.order === 'desc' ? -1 : 1;
    const byName = (a, b) => this.collator.compare(a.name, b.name);
    const byDate = (date) => (a, b) => direction * a[date].localeCompare(b[date]) || byName(a, b);
    const compare = {
      newest: byDate('added'),
      updated: byDate('updated'),
      name: (a, b) => direction * byName(a, b),
    }[this.sort.value];
    const order = [...this.pets].sort(compare);
    this.updateOrderButton();
    for (const pet of order) {
      pet.card.hidden = !shown.includes(pet);
      this.grid.append(pet.card);
    }

    // Announced by screen readers only: sighted visitors see the cards change.
    const { one, other } = this.results.dataset;
    this.results.textContent = (shown.length === 1 ? one : other).replace('{n}', shown.length);
    this.empty.hidden = shown.length > 0;
    this.saveToURL();
  }

  updateOrderButton() {
    const { newestFirst, oldestFirst, aZ, zA } = this.orderButton.dataset;
    const desc = this.order === 'desc';
    const label = this.sort.value === 'name' ? (desc ? zA : aZ) : (desc ? newestFirst : oldestFirst);
    this.orderButton.setAttribute('aria-label', label);
    this.orderButton.title = label;
    this.orderButton.classList.toggle('is-up', !desc); // arrow up for ascending, down for descending
  }

  saveToURL() {
    const params = new URLSearchParams();
    if (this.search.value.trim()) params.set('q', this.search.value.trim());
    if (this.kindSelect.value) params.set('kind', this.kindSelect.value);
    if (this.sort.value !== 'newest') params.set('sort', this.sort.value);
    if (this.order !== DEFAULT_ORDER[this.sort.value]) params.set('order', this.order);
    const query = params.toString();
    history.replaceState(null, '', query ? `?${query}` : window.location.pathname);
  }
}

customElements.define('pet-shuffle', PetShuffle);
customElements.define('pet-gallery', PetGallery);
