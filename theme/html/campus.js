// SPDX-License-Identifier: GPL-3.0-or-later
document.addEventListener('DOMContentLoaded', () => {
  const deck = document.querySelector('.campus-deck');
  const slides = [...deck.querySelectorAll(':scope > section')];
  if (!slides.length) return;
  slides.forEach((slide, index) => { if (!slide.id) slide.id = 'slide-' + (index + 1); });
  const footer = document.createElement('footer');
  footer.className = 'campus-foot';
  footer.innerHTML = '<div class="sub"></div><div class="chapter"></div><nav aria-label="放映控制"><span class="page" aria-live="polite"></span></nav>';
  deck.append(footer);
  const bar = footer.querySelector('nav');
  function button(label, run) {
    const el = document.createElement('button');
    el.type = 'button'; el.title = label; el.ariaLabel = label;
    el.addEventListener('click', run); bar.append(el);
    return el;
  }
  // Artwork spans the whole group. Each transparent button keeps its own
  // click and keyboard target (two halves for a page, four zones for a frame).
  function drawControls(buttons, width, paths, gap = 0) {
    const group = document.createElement('span');
    group.className = 'campus-symbol';
    group.style.width = `calc(${width} * var(--nav-pt))`;
    group.style.marginInlineStart = `calc(${gap} * var(--nav-pt))`;
    group.innerHTML = `<svg viewBox="0 0 ${width} 7" aria-hidden="true" fill="none"
      stroke="currentColor" stroke-width=".4">${paths}</svg>`;
    buttons[0].before(group);
    for (const button of buttons) {
      group.append(button);
    }
  }
  const arrows = '<path fill="currentColor" stroke="none" opacity=".7" d="M4 2 2 3.5 4 5z M16 2 18 3.5 16 5z"/>';
  function fromHash() { return slides.findIndex(s => '#' + s.id === location.hash); }
  const visited = [Math.max(0, fromHash())];
  let cursor = 0;
  const current = () => visited[cursor];
  function show(index) {
    if (index < 0 || index >= slides.length || index === current()) return;
    visited.splice(++cursor, Infinity, index);
    render();
  }
  let lastQuery = '';
  function search() {
    const term = window.prompt('查找幻灯片中的文字', lastQuery)?.trim();
    if (!term) return;
    lastQuery = term;
    for (let n = 1; n <= slides.length; n++) {
      const i = (current() + n) % slides.length;
      const copy = slides[i].cloneNode(true);
      copy.querySelectorAll('script,style').forEach(el => el.remove());
      if (copy.textContent.toLowerCase().includes(term.toLowerCase())) { show(i); return; }
    }
    window.alert('没有找到匹配的幻灯片');
  }
  const prev = button('上一页', () => show(current()-1));
  const next = button('下一页', () => show(current()+1));
  drawControls([prev, next], 20, arrows + '<rect x="7.875" y="2" width="4.25" height="3"/>');
  // Adjacent sections with the same data-frame are stages of one frame.
  const frameKey = i => slides[i].dataset.frame || slides[i].id;
  function frameEdge(direction) {
    let i = current();
    while (slides[i+direction] && frameKey(i+direction) === frameKey(i)) i += direction;
    return i;
  }
  const prevFrame = button('上一帧的最后阶段', () => show(frameEdge(-1)-1));
  const frameStart = button('本帧第一阶段', () => show(frameEdge(-1)));
  const frameEnd = button('本帧最后阶段', () => show(frameEdge(1)));
  const nextFrame = button('下一帧的第一阶段', () => show(frameEdge(1)+1));
  drawControls([prevFrame, frameStart, frameEnd, nextFrame], 20, arrows +
    '<path d="M7 3.1h3.4v2.4H7z M7.8 3.1v-.8h3.4v2.4h-.8 M8.6 2.3v-.8H12v2.4h-.8"/>');
  const back = button('后退', () => { if (cursor) { cursor--; render(); } });
  const find = button('搜索', search);
  const forward = button('前进', () => { if (cursor+1 < visited.length) { cursor++; render(); } });
  // Match Beamer's 7/6/7pt history targets. Explicit paths keep the visible
  // spacing consistent across browsers with different symbol fonts.
  const backPath = 'M4 5.5a2 2 0 1 0 -2 -2 M3.2 2.9 2 3.9 .8 2.9';
  drawControls([back], 7, `<path stroke-linecap="round" d="${backPath}"/>`, 3.5);
  drawControls([find], 6, '<circle cx="2.5" cy="3" r="1.2"/><path stroke-width=".6" d="M3.4 3.9 5 5.5"/>');
  drawControls([forward], 7, `<path transform="translate(7) scale(-1 1)" stroke-linecap="round" d="${backPath}"/>`);
  // Shadow roots isolate slide IDs and authored styles from the live deck.
  let thumbnailStyles;
  function preview(slide) {
    if (!thumbnailStyles) {
      thumbnailStyles = [...document.querySelectorAll('style')].map(style => {
        const sheet = new CSSStyleSheet();
        sheet.replaceSync(style.textContent);
        return sheet;
      });
    }
    const host = document.createElement('span');
    host.inert = true;
    const shadow = host.attachShadow({mode:'open'});
    shadow.adoptedStyleSheets = thumbnailStyles;
    const wrapper = deck.cloneNode(false);
    wrapper.style.width = '100%';
    wrapper.style.textAlign = 'start';
    const copy = slide.cloneNode(true);
    copy.hidden = false;
    copy.querySelectorAll('script,iframe,object,embed,audio').forEach(el => el.remove());
    copy.querySelectorAll('video').forEach(video => {
      video.autoplay = false;
      video.controls = false;
      video.muted = true;
      video.preload = video.poster ? 'none' : 'metadata';
    });
    const canvases = slide.querySelectorAll('canvas');
    copy.querySelectorAll('canvas').forEach((canvas, i) => {
      if (canvas.width && canvas.height) canvas.getContext('2d')?.drawImage(canvases[i], 0, 0);
    });
    wrapper.append(copy);
    shadow.append(wrapper);
    return host;
  }
  const openOverview = campusOverview(slides, current, show, preview);
  const overview = button('幻灯片总览', openOverview);
  drawControls([overview], 9, '<path d="M1 1.25h2.8V3H1z M5 1.25h2.8V3H5z M1 4h2.8v1.75H1z M5 4h2.8v1.75H5z"/>', 4.7);
  if (document.fullscreenEnabled) {
    const full = button('全屏', () => document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen());
    drawControls([full], 9, '<path d="M1.5 2.9V1.5h1.7 M5.8 1.5h1.7v1.4 M7.5 4.1v1.4H5.8 M3.2 5.5H1.5V4.1"/>', 1.7);
  }
  const name = document.createElement('span');
  name.className = 'name'; name.textContent = document.title; bar.append(name);
  function render() {
    const index = current(), active = slides[index];
    slides.forEach(s => { s.hidden = s !== active; });
    footer.querySelector('.chapter').textContent = active.dataset.section || '';
    footer.querySelector('.sub').textContent = active.dataset.subsection || '';
    footer.querySelector('.page').textContent = (index+1) + '/' + slides.length;
    prev.disabled = index === 0; next.disabled = index === slides.length-1;
    prevFrame.disabled = frameEdge(-1) === 0; nextFrame.disabled = frameEdge(1) === slides.length-1;
    back.disabled = cursor === 0; forward.disabled = cursor === visited.length-1;
    deck.dispatchEvent(new CustomEvent('campus:slidechange', { detail: { slide: active, index } }));
  }
  deck.addEventListener('click', event => {
    const link = event.target.closest('a[href^="#"]');
    const index = link ? slides.findIndex(s => '#'+s.id === link.hash) : -1;
    if (index >= 0) { event.preventDefault(); show(index); }
  });
  document.addEventListener('keydown', event => {
    if (event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey ||
        event.target.closest('input,textarea,select,[contenteditable],video,audio')) return;
    if (event.key === ' ' && event.target.closest('button,a')) return;
    if (event.key.toLowerCase() === 'g') { event.preventDefault(); openOverview(); return; }
    const step = {ArrowLeft:-1, PageUp:-1, ArrowRight:1, PageDown:1, ' ':1}[event.key];
    if (step) { event.preventDefault(); show(current()+step); }
  });
  window.addEventListener('hashchange', () => show(fromHash()));
  render();
});
