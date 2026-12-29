const byId = id => document.getElementById(id);
const root = document.documentElement;
const panes = [...document.querySelectorAll('pre')];
const buttons = document.querySelectorAll('[data-sample]');
const custom = byId('custom');
const size = byId('size');
const set = (key, value) => root.style.setProperty('--' + key, value);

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

function toggle(id, property, on, off) {
  const button = byId(id);
  button.onclick = () => {
    const pressed = button.getAttribute('aria-pressed') !== 'true';
    button.setAttribute('aria-pressed', pressed);
    set(property, pressed ? on : off);
  };
}
toggle('bold', 'weight', '700', '400');
toggle('italic', 'style', 'italic', 'normal');
byId('ligatures').onchange = e => {
  set('features', e.target.checked ? 'normal' : '"calt" 0, "liga" 0, "clig" 0');
};
