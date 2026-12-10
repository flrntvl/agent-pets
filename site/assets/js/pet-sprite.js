// <pet-sprite>: the large preview on a pet's page (layouts/pet.html).
// Wraps one .sprite and plays the chosen state with Orca's real frame timings,
// driven by its state buttons ([data-state]) and its size slider (input[type=range]).
// Without JavaScript, the sprite keeps playing idle in pure CSS and the controls stay hidden.

// Sheet rows: index and frame count.
const ROWS = {
  idle: [0, 6],
  'running-right': [1, 8],
  'running-left': [2, 8],
  jumping: [4, 5],
  waiting: [6, 6],
  running: [7, 6],
  review: [8, 6],
};

// Orca's frame delays in ms: idle has its own per frame; the other rows use one delay
// per frame and a longer one on the last frame.
const IDLE_DELAYS = [1680, 660, 660, 840, 840, 1920];
const DELAYS = {
  running: [120, 220],
  waiting: [150, 260],
  review: [150, 280],
  jumping: [140, 280],
  'running-right': [120, 220],
  'running-left': [120, 220],
};

const CELL_HEIGHT = 208;
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');

function delay(state, frame, frames) {
  if (state === 'idle') return IDLE_DELAYS[frame];
  const [each, last] = DELAYS[state];
  return frame === frames - 1 ? last : each;
}

class PetSprite extends HTMLElement {
  connectedCallback() {
    this.sprite = this.querySelector('.sprite');
    this.buttons = [...this.querySelectorAll('[data-state]')];
    this.caption = this.querySelector('.state-caption');
    this.range = this.querySelector('input[type="range"]');
    this.output = this.querySelector('output');

    // From here on, frames are stepped by setTimeout, not by the CSS animation.
    this.sprite.style.animation = 'none';

    for (const button of this.buttons) {
      button.addEventListener('click', () => this.setState(button.dataset.state));
    }
    this.range?.addEventListener('input', () => this.setSize(this.range.valueAsNumber));
    this.onMotionChange = () => this.play();
    reducedMotion.addEventListener('change', this.onMotionChange);

    this.setSize(this.range ? this.range.valueAsNumber : 180);
    this.setState('idle');
  }

  disconnectedCallback() {
    clearTimeout(this.timer);
    reducedMotion.removeEventListener('change', this.onMotionChange);
  }

  setState(state) {
    if (!ROWS[state]) return;
    this.state = state;
    for (const button of this.buttons) {
      const active = button.dataset.state === state;
      button.setAttribute('aria-pressed', active);
      if (active && this.caption) this.caption.textContent = button.dataset.caption;
    }
    this.sprite.style.setProperty('--row', ROWS[state][0]);
    this.play();
  }

  setSize(px) {
    this.sprite.style.setProperty('--scale', px / CELL_HEIGHT);
    if (this.output) this.output.value = `${px} px`;
  }

  play() {
    clearTimeout(this.timer);
    this.frame = 0;
    this.step();
  }

  step() {
    this.sprite.style.backgroundPositionX = `calc(var(--w) * ${-this.frame})`;
    if (reducedMotion.matches) return; // show the first frame only
    const frames = ROWS[this.state][1];
    this.timer = setTimeout(() => {
      this.frame = (this.frame + 1) % frames;
      this.step();
    }, delay(this.state, this.frame, frames));
  }
}

customElements.define('pet-sprite', PetSprite);
