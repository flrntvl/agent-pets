// Components of a pet's page (layouts/pet.html):
// - <pet-sprite>: the large preview, with its state buttons and size slider;
// - <pet-preview>: the "Preview in Orca" button and its modal, a mock agent IDE with the pet
//   floating in a corner, jumping on hover and running when dragged.
// Both share one state and one size, so their controls stay in sync.
// Without JavaScript, the preview plays idle in pure CSS and these controls stay hidden.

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

// States an agent can be in; the others (hover, dragged) are things the user does.
const AGENT_STATES = ['idle', 'running', 'waiting', 'review'];
const CELL_HEIGHT = 208;
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');

// Plays one row of a .sprite element, frame by frame, with Orca's timings.
class SpritePlayer {
  static all = new Set();

  constructor(sprite) {
    this.sprite = sprite;
    sprite.style.animation = 'none'; // frames are stepped here, not by the CSS animation
    SpritePlayer.all.add(this);
  }

  play(row) {
    if (row === this.row) return;
    this.row = row;
    this.sprite.style.setProperty('--row', ROWS[row][0]);
    this.restart();
  }

  setSize(px) {
    this.sprite.style.setProperty('--scale', px / CELL_HEIGHT);
  }

  restart() {
    this.stop();
    this.frame = 0;
    this.step();
  }

  stop() {
    clearTimeout(this.timer);
  }

  step() {
    this.sprite.style.backgroundPositionX = `calc(var(--w) * ${-this.frame})`;
    if (reducedMotion.matches) return; // first frame only
    const frames = ROWS[this.row][1];
    const delay = this.row === 'idle'
      ? IDLE_DELAYS[this.frame]
      : DELAYS[this.row][this.frame === frames - 1 ? 1 : 0];
    this.timer = setTimeout(() => {
      this.frame = (this.frame + 1) % frames;
      this.step();
    }, delay);
  }
}

reducedMotion.addEventListener('change', () => {
  for (const player of SpritePlayer.all) if (player.row) player.restart();
});

// Shared state of the page.
const shared = Object.assign(new EventTarget(), { state: 'idle', size: 180 });

function update(changes) {
  Object.assign(shared, changes);
  shared.dispatchEvent(new Event('change'));
}

// Wires the controls found in root to the shared state: state buttons (button[data-state]),
// their caption (.state-caption), the size slider and the size readouts ([data-size-output]).
// Only root's own: the page's controls hold the "Preview in Orca" modal, which has its own set.
function bindControls(root) {
  const own = (selector) => [...root.querySelectorAll(selector)]
    .filter((el) => el.closest('dialog') === root.closest('dialog'));
  const buttons = own('button[data-state]');
  const [caption] = own('.state-caption');
  const [range] = own('input[type="range"]');
  const outputs = own('[data-size-output]');

  for (const button of buttons) {
    button.addEventListener('click', () => update({ state: button.dataset.state }));
  }
  range?.addEventListener('input', () => update({ size: range.valueAsNumber }));

  const render = () => {
    for (const button of buttons) {
      const active = button.dataset.state === shared.state;
      button.setAttribute('aria-pressed', active);
      if (active && caption) caption.textContent = button.dataset.caption;
    }
    if (range) range.value = shared.size;
    for (const output of outputs) output.textContent = `${shared.size} px`;
  };
  shared.addEventListener('change', render);
  render();
}

class PetSprite extends HTMLElement {
  connectedCallback() {
    // Its own sprite: the "Preview in Orca" modal, inside its controls, has another.
    const player = new SpritePlayer(this.querySelector('.viewer-stage > .sprite'));
    bindControls(this);
    const render = () => {
      player.setSize(shared.size);
      player.play(shared.state);
    };
    shared.addEventListener('change', render);
    render();
  }
}

class PetPreview extends HTMLElement {
  connectedCallback() {
    this.dialog = this.querySelector('dialog');
    this.ide = this.querySelector('.ide');
    this.area = this.querySelector('.ide-body'); // where the pet can be dragged
    this.pet = this.querySelector('.ide-pet');
    this.player = new SpritePlayer(this.pet.querySelector('.sprite'));
    this.hovered = false;
    this.drag = null;

    this.querySelector('[data-open]').addEventListener('click', () => this.open());
    this.querySelector('[data-close]').addEventListener('click', () => this.dialog.close());
    // A click on the backdrop lands on the dialog itself: close.
    this.dialog.addEventListener('click', (event) => {
      if (event.target === this.dialog) this.dialog.close();
    });
    this.dialog.addEventListener('close', () => this.player.stop());

    this.pet.addEventListener('pointerenter', () => { this.hovered = true; this.render(); });
    this.pet.addEventListener('pointerleave', () => { this.hovered = false; this.render(); });
    this.pet.addEventListener('pointerdown', (event) => this.startDrag(event));
    this.pet.addEventListener('pointermove', (event) => this.moveDrag(event));
    this.pet.addEventListener('pointerup', () => this.endDrag());
    this.pet.addEventListener('pointercancel', () => this.endDrag());

    bindControls(this.dialog);
    shared.addEventListener('change', () => this.render());
    window.addEventListener('resize', () => { if (this.dialog.open) this.keepInside(); });
  }

  open() {
    // Back to the bottom-right corner, where Orca shows it.
    this.pet.style.left = this.pet.style.top = this.pet.style.right = this.pet.style.bottom = '';
    this.dialog.showModal();
    this.player.row = null; // restart the animation, stopped on close
    this.render();
  }

  render() {
    if (!this.dialog.open) return;
    // The fake IDE (status dot, terminal) follows the agent's state; hover and drag leave it idle.
    const agentState = AGENT_STATES.includes(shared.state) ? shared.state : 'idle';
    this.ide.dataset.state = agentState;
    for (const el of this.ide.querySelectorAll('[data-for]')) el.hidden = el.dataset.for !== agentState;

    this.player.setSize(shared.size);
    this.player.play(this.drag?.row || (this.hovered ? 'jumping' : shared.state));
    this.keepInside();
  }

  // Moves the pet to (left, top), in viewport coordinates, without leaving the IDE's body.
  place(left, top) {
    const ide = this.ide.getBoundingClientRect();
    const area = this.area.getBoundingClientRect();
    const pet = this.pet.getBoundingClientRect();
    const clamp = (value, min, max) => Math.min(Math.max(value, min), Math.max(min, max));
    // Anchored by its top-left corner only: with right and bottom set too, its box would stretch.
    this.pet.style.right = this.pet.style.bottom = 'auto';
    this.pet.style.left = `${clamp(left, area.left, area.right - pet.width) - ide.left}px`;
    this.pet.style.top = `${clamp(top, area.top, area.bottom - pet.height) - ide.top}px`;
  }

  // After a resize (size slider, smaller window), brings the pet back inside if it sticks out.
  keepInside() {
    const area = this.area.getBoundingClientRect();
    const pet = this.pet.getBoundingClientRect();
    if (pet.left < area.left || pet.top < area.top || pet.right > area.right || pet.bottom > area.bottom) {
      this.place(pet.left, pet.top);
    }
  }

  startDrag(event) {
    event.preventDefault();
    this.pet.setPointerCapture(event.pointerId);
    const pet = this.pet.getBoundingClientRect();
    this.drag = { offsetX: event.clientX - pet.left, offsetY: event.clientY - pet.top, x: event.clientX, row: null };
  }

  moveDrag(event) {
    if (!this.drag) return;
    this.place(event.clientX - this.drag.offsetX, event.clientY - this.drag.offsetY);

    // Orca plays running-right or running-left depending on the drag direction.
    if (event.clientX !== this.drag.x) {
      this.drag.row = event.clientX > this.drag.x ? 'running-right' : 'running-left';
      this.drag.x = event.clientX;
      this.render();
    }
  }

  endDrag() {
    if (!this.drag) return;
    this.drag = null;
    this.render();
  }
}

customElements.define('pet-sprite', PetSprite);
customElements.define('pet-preview', PetPreview);
