// Use the same step as the tab cursor, including when a loop is selected or restored.
(() => {
  const sheet = document.querySelector('.practice');
  const guide = document.getElementById('fingerings');
  const open = document.getElementById('show-shapes');
  const cards = new Map(Array.from(guide.querySelectorAll('[data-shape]'), card => [card.dataset.shape, card]));
  const {bars} = JSON.parse(document.getElementById('score-data').textContent);
  let current;

  function show(bar, step = 0) {
    const key = bars[bar][step].shape;
    if (current === key) return;
    cards.get(current)?.removeAttribute('aria-current');
    current = key;
    const card = cards.get(key);
    card.setAttribute('aria-current', 'true');
    const name = card.querySelector('h3').textContent;
    const variant = card.querySelector('small').textContent;
    const diagram = card.querySelector('svg').cloneNode(true);
    diagram.setAttribute('viewBox', '14 15 136 165');
    document.getElementById('diagram').replaceChildren(diagram);
    document.getElementById('shape-name').textContent = name;
    document.getElementById('variant').textContent = variant;
    document.getElementById('frets').textContent = card.querySelector('code').textContent;
    open.setAttribute('aria-label', [name, variant, card.querySelector('.sr').textContent,
      'Show all chord fingerings'].filter(Boolean).join('. '));
  }

  show(sheet.querySelector('.at-start').dataset.bar);
  new MutationObserver(changes => {
    for (const {target} of changes) {
      if (target.matches('.step.on')) show(target.closest('.bar').dataset.bar, target.dataset.step);
      if (target.matches('.bar.at-start')) show(target.dataset.bar);
    }
  }).observe(sheet, {subtree: true, attributes: true, attributeFilter: ['class']});

  open.addEventListener('click', () => {
    const play = document.getElementById('go');
    if (play.classList.contains('playing')) play.click();
    guide.showModal();
    guide.scrollTop = 0;
    const card = cards.get(current);
    if (card.getBoundingClientRect().bottom > guide.getBoundingClientRect().bottom) {
      card.scrollIntoView({block: 'center'});
    }
  });
  guide.addEventListener('click', event => {
    if (event.target.closest('a')) guide.close();
  });
})();
