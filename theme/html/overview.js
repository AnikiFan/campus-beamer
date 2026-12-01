// SPDX-License-Identifier: GPL-3.0-or-later
// Both HTML players use the same picker and keep their own navigation history.
function campusOverview(slides, current, go, preview) {
  const dialog = document.createElement('dialog');
  dialog.className = 'campus-overview';
  dialog.setAttribute('aria-label', '幻灯片总览');
  dialog.innerHTML = '<header><strong>幻灯片总览</strong><button type="button">返回放映</button></header><div class="overview-grid"></div>';
  const grid = dialog.querySelector('.overview-grid');
  dialog.querySelector('header button').onclick = () => dialog.close();
  document.body.append(dialog);

  function open() {
    if (dialog.open) return;
    if (!grid.childElementCount) {
      slides.forEach((slide, index) => {
        const tile = document.createElement('button');
        tile.type = 'button';
        tile.setAttribute('aria-label', '第 ' + (index + 1) + ' 页');
        tile.append(preview(slide), String(index + 1));
        tile.onclick = () => { dialog.close(); go(index); };
        grid.append(tile);
      });
    }
    grid.querySelector('[aria-current]')?.removeAttribute('aria-current');
    const selected = grid.children[current()];
    selected.setAttribute('aria-current', 'page');
    dialog.showModal();
    selected.focus({preventScroll:true});
    selected.scrollIntoView({block:'nearest'});
  }

  dialog.addEventListener('keydown', event => {
    if (!dialog.open) return;
    // Keep navigation within the picker. Tab retains the native dialog focus cycle.
    event.stopPropagation();
    if (event.key === 'Escape') {
      event.preventDefault();
      dialog.close();
      return;
    }
    const index = [...grid.children].indexOf(document.activeElement);
    if (index < 0) return;
    const columns = getComputedStyle(grid).gridTemplateColumns.split(' ').length;
    const step = {ArrowRight:1, ArrowLeft:-1, ArrowDown:columns, ArrowUp:-columns}[event.key];
    if (step) {
      event.preventDefault();
      grid.children[Math.max(0, Math.min(slides.length - 1, index + step))].focus();
    }
  });
  return open;
}
