const byId = id => document.getElementById(id);
const root = document.documentElement;
const panes = [...document.querySelectorAll('pre')];
const buttons = document.querySelectorAll('[data-sample]');
const custom = byId('custom');
const size = byId('size');
const set = (key, value) => root.style.setProperty('--' + key, value);

// One ch is the advance of a zero. Measure many cells so layout rounding
// doesn't lose a column when the viewport fits an exact number of cells.
const probeCells = 1000;
const rows = panes.map(pane => {
  const capacity = document.createElement('span');
  capacity.className = 'capacity';
  capacity.tabIndex = 0;
  const count = document.createElement('strong');
  const width = document.createTextNode('');
  capacity.append(count, width);
  pane.parentElement.querySelector('h2').append(capacity);
  const probe = document.createElement('span');
  probe.className = 'probe';
  probe.style.width = probeCells + 'ch';
  pane.after(probe);
  return {pane, capacity, count, width, probe};
});

function measure() {
  const viewport = root.clientWidth;
  for (const {pane, capacity, count, width, probe} of rows) {
    const advance = probe.getBoundingClientRect().width / probeCells;
    if (!advance) continue;
    const columns = Math.floor(viewport / advance);
    const local = Math.floor(pane.getBoundingClientRect().width / advance);
    count.textContent = columns + ' chars';
    width.textContent = ' at ' + viewport + ' px';
    capacity.dataset.detail = advance.toFixed(2) + ' px per character · ' + local + ' in this pane';
    capacity.setAttribute('aria-label', columns + ' characters across the window. ' + capacity.dataset.detail);
  }
}
const observer = new ResizeObserver(measure);
observer.observe(root);
for (const {pane, probe} of rows) {
  observer.observe(pane);
  observer.observe(probe);
}
document.fonts.ready.then(measure);

function show(sample) {
  for (const button of buttons) {
    button.setAttribute('aria-pressed', button.dataset.sample === sample);
  }
  custom.hidden = sample !== 'custom';
  for (const pane of panes) {
    if (custom.hidden) pane.replaceChildren(byId(sample).content.cloneNode(true));
    else pane.textContent = custom.value;
    pane.scrollLeft = 0;
  }
}
for (const button of buttons) {
  button.onclick = () => {
    show(button.dataset.sample);
    if (!custom.hidden) {
      custom.focus();
      custom.select();
    }
  };
}
custom.value = byId('code').content.textContent;
custom.oninput = () => show('custom');
show('code');

function resize() {
  set('size', size.value + 'px');
  document.querySelector('output').value = size.value + ' px';
}
size.value = Math.max(12, Math.min(19, Math.floor(panes[0].clientWidth / 20)));
size.oninput = resize;
resize();

function toggle(id, update) {
  const button = byId(id);
  button.onclick = () => {
    const pressed = button.getAttribute('aria-pressed') !== 'true';
    button.setAttribute('aria-pressed', pressed);
    update(pressed);
  };
}
toggle('bold', pressed => set('weight', pressed ? '700' : '400'));
toggle('italic', pressed => set('style', pressed ? 'italic' : 'normal'));
function decorate() {
  const lines = [];
  if (byId('underline').getAttribute('aria-pressed') === 'true') lines.push('underline');
  if (byId('strike').getAttribute('aria-pressed') === 'true') lines.push('line-through');
  set('decoration', lines.join(' ') || 'none');
}
toggle('underline', decorate);
toggle('strike', decorate);
byId('ligatures').onchange = e => {
  set('features', e.target.checked ? 'normal' : '"calt" 0, "liga" 0, "clig" 0');
};
