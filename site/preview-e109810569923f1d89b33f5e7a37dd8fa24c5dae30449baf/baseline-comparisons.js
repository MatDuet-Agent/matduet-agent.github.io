(() => {
  'use strict';
  const root = document.querySelector('#baseline-rows');
  if (!root) return;
  const search = document.querySelector('#baseline-search');
  const filters = document.querySelector('#baseline-datasets');
  const status = document.querySelector('#baseline-status');
  const autoplayButton = document.querySelector('#baseline-autoplay');
  const dialog = document.querySelector('#baseline-dialog');
  const dialogVideo = document.querySelector('#baseline-dialog-video');
  const dialogViewport = document.querySelector('#baseline-dialog-viewport');
  const dialogSize = document.querySelector('#baseline-dialog-size');
  const dialogSpeed = document.querySelector('#baseline-dialog-speed');
  const datasets = ['MatSynth', 'Blender', 'Substance', 'Real', 'VideoNeuMat'];
  const sections = { main: 'Main paper', appendix: 'Appendix' };
  const visible = new Set();
  let intent = new WeakMap();
  let autoplay = !matchMedia('(prefers-reduced-motion: reduce)').matches;
  let activeDataset = '';
  let data;
  let dialogOrigin;
  let previousOverflow = '';
  let resumeDialog = false;

  const node = (tag, className = '', text = '') => {
    const element = document.createElement(tag);
    element.className = className;
    element.textContent = text;
    return element;
  };
  function button(text, className, action) {
    const element = node('button', className, text);
    element.type = 'button';
    element.addEventListener('click', action);
    return element;
  }
  function shouldPlay(video) {
    return video.isConnected && visible.has(video) && !document.hidden &&
      !document.querySelector('dialog[open]') && (intent.get(video) ?? autoplay);
  }
  function sync(video) {
    video.autoplay = shouldPlay(video);
    if (!video.autoplay) { video.pause(); return; }
    if (!video.getAttribute('src')) video.src = video.dataset.src;
    if (video.paused) {
      video.play().then(() => { if (!shouldPlay(video)) video.pause(); }).catch(() => {
        // Autoplay may be blocked or a pending request interrupted by scrolling.
      });
    }
  }
  function syncVisible() { visible.forEach(sync); }
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.isIntersecting && entry.intersectionRatio >= .1) visible.add(entry.target);
      else visible.delete(entry.target);
      if (entry.isIntersecting && !entry.target.poster) entry.target.poster = entry.target.dataset.poster;
      sync(entry.target);
    }
  }, { threshold: .1 });
  for (const modal of document.querySelectorAll('dialog')) {
    new MutationObserver(syncVisible).observe(modal, { attributes: true, attributeFilter: ['open'] });
  }
  document.addEventListener('visibilitychange', () => {
    syncVisible();
    if (!dialog.open) return;
    if (document.hidden) {
      resumeDialog = !dialogVideo.paused;
      dialogVideo.pause();
    } else if (resumeDialog) {
      dialogVideo.play().catch(() => { /* Native controls allow retry after a blocked play. */ });
      resumeDialog = false;
    }
  });

  function openDialog(row, video) {
    dialogOrigin = video;
    const time = video.currentTime;
    const wasPlaying = !video.paused;
    dialogVideo.pause();
    document.querySelector('#baseline-dialog-title').textContent = row.tag + ' · ' + row.title;
    document.querySelector('#baseline-dialog-caption').textContent = row.dataset + ' · ' + row.reference_label + '. Reference / GT → Material Apprentice → VLMaterial (MCMC) → BlenderAlchemy → VIGA → MatDuet.';
    const download = document.querySelector('#baseline-download');
    download.href = row.video;
    download.download = row.id + '-baseline-comparison.mp4';
    dialogVideo.poster = row.poster;
    dialogVideo.preload = 'auto';
    dialogVideo.src = row.video;
    dialogVideo.muted = true;
    dialogSize.value = 'fit';
    dialogViewport.dataset.size = 'fit';
    dialogSpeed.value = '1';
    dialogVideo.playbackRate = 1;
    dialogVideo.onloadedmetadata = () => {
      if (!dialog.open) return;
      dialogVideo.currentTime = Math.min(time, dialogVideo.duration - .01);
      if (wasPlaying) dialogVideo.play().catch(() => { /* Native controls remain available. */ });
    };
    previousOverflow = document.documentElement.style.overflow;
    document.documentElement.style.overflow = 'hidden';
    dialog.showModal();
    dialogViewport.scrollLeft = 0;
    syncVisible();
  }
  document.querySelector('#baseline-dialog-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('close', () => {
    if (dialogOrigin?.isConnected && dialogOrigin.readyState >= 1) {
      dialogOrigin.currentTime = dialogVideo.currentTime;
      intent.set(dialogOrigin, !dialogVideo.paused);
    }
    dialogVideo.pause();
    dialogVideo.onloadedmetadata = null;
    dialogVideo.preload = 'none';
    dialogVideo.removeAttribute('src');
    dialogVideo.load();
    document.documentElement.style.overflow = previousOverflow;
    resumeDialog = false;
    syncVisible();
  });
  dialogSize.addEventListener('change', () => { dialogViewport.dataset.size = dialogSize.value; });
  dialogSpeed.addEventListener('change', () => { dialogVideo.playbackRate = Number(dialogSpeed.value); });
  document.querySelector('#baseline-fullscreen').addEventListener('click', () => {
    if (dialogVideo.requestFullscreen) {
      dialogVideo.requestFullscreen().catch(() => window.open(dialogVideo.src, '_blank', 'noopener'));
    } else if (dialogVideo.webkitEnterFullscreen) dialogVideo.webkitEnterFullscreen();
    else window.open(dialogVideo.src, '_blank', 'noopener');
  });

  function rowCard(row) {
    const article = node('article', 'bc-row');
    article.id = 'baseline-' + row.id;
    const head = node('div', 'bc-row-head');
    const title = node('div', 'bc-row-title');
    const heading = node('h4', '', row.title);
    heading.id = 'baseline-heading-' + row.id;
    title.append(node('span', 'bc-tag', row.tag), heading);
    article.setAttribute('aria-labelledby', heading.id);
    const meta = node('div', 'bc-row-meta');
    meta.append(node('span', '', sections[row.section]), node('span', 'bc-reference', row.reference_label));
    head.append(title, meta);
    const viewport = node('div', 'bc-media-viewport');
    const video = node('video', 'bc-video');
    video.dataset.src = row.video;
    video.dataset.poster = row.poster;
    video.preload = 'none';
    video.muted = video.defaultMuted = video.loop = video.playsInline = true;
    video.width = 3128;
    video.height = 672;
    video.tabIndex = 0;
    video.setAttribute('aria-label', row.title + ': reference and all five methods. Click or press Space to pause or play.');
    video.title = 'Click or press Space to pause or play';
    const toggle = () => { intent.set(video, video.paused); sync(video); };
    video.addEventListener('click', toggle);
    video.addEventListener('keydown', event => {
      if (event.key === ' ' || event.key === 'Enter') { event.preventDefault(); toggle(); }
    });
    video.addEventListener('play', () => { if (!shouldPlay(video)) video.pause(); });
    video.addEventListener('error', () => {
      if (!video.getAttribute('src') || article.querySelector('.bc-media-error')) return;
      const error = node('p', 'bc-media-error', 'This video could not be played. ');
      const link = node('a', '', 'Open the MP4 directly');
      link.href = row.video;
      error.append(link);
      viewport.after(error);
    });
    viewport.append(video);
    const footer = node('div', 'bc-row-foot');
    const hint = node('span', '', 'Moving light → moving camera');
    hint.append(node('span', 'bc-swipe-hint', 'Swipe across to see every method.'));
    const enlarge = button('Enlarge ↗', 'bc-button', () => openDialog(row, video));
    enlarge.setAttribute('aria-label', 'Enlarge ' + row.tag + ': ' + row.title);
    footer.append(hint, enlarge);
    article.append(head, viewport, footer);
    observer.observe(video);
    return article;
  }
  function render() {
    for (const video of root.querySelectorAll('video')) {
      video.autoplay = false;
      video.pause();
      video.removeAttribute('src');
      video.load();
    }
    observer.disconnect();
    visible.clear();
    root.replaceChildren();
    const query = search.value.trim().toLowerCase();
    const matches = data.items.filter(row => {
      return (!activeDataset || row.dataset === activeDataset) &&
        [row.tag, row.title, row.dataset, row.reference_label].join(' ').toLowerCase().includes(query);
    });
    const groups = datasets.map(dataset => ({ title: dataset + ' Dataset', rows: matches.filter(row => row.dataset === dataset) }));
    for (const group of groups) {
      if (!group.rows.length) continue;
      const section = node('section', 'bc-group');
      section.append(node('h3', 'bc-group-title', group.title));
      for (const row of group.rows.sort((a, b) => a.tag.localeCompare(b.tag, undefined, { numeric: true }))) section.append(rowCard(row));
      root.append(section);
    }
    status.replaceChildren();
    if (!matches.length) {
      status.append(node('span', '', 'No comparisons match these filters. '));
      status.append(button('Reset filters', 'bc-button', () => {
        search.value = '';
        activeDataset = '';
        updateFilters();
        render();
      }));
    }
  }
  function updateFilters() {
    for (const control of filters.querySelectorAll('button')) control.setAttribute('aria-pressed', String(control.dataset.dataset === activeDataset));
  }
  function updateAutoplay() {
    autoplayButton.setAttribute('aria-pressed', String(autoplay));
    autoplayButton.textContent = autoplay ? 'Auto-play on' : 'Auto-play off';
  }
  autoplayButton.addEventListener('click', () => {
    autoplay = !autoplay;
    intent = new WeakMap();
    updateAutoplay();
    syncVisible();
  });
  search.addEventListener('input', () => { if (data) render(); });

  // Upper galleries mount asynchronously; wait before resolving a bottom anchor.
  let anchorPending = location.hash.startsWith('#baseline-');
  const upperRoots = ['#video-gallery-rows', '#comparison-rows'].map(selector => document.querySelector(selector)).filter(Boolean);
  function revealAnchor() {
    if (!anchorPending || !data || upperRoots.some(element => !element.childElementCount)) return;
    const target = document.getElementById(location.hash.slice(1));
    if (!target || !location.hash.startsWith('#baseline-')) return;
    anchorPending = false;
    requestAnimationFrame(() => target.scrollIntoView({ behavior: 'instant', block: 'start' }));
  }
  const layoutObserver = new MutationObserver(revealAnchor);
  upperRoots.forEach(element => layoutObserver.observe(element, { childList: true }));
  window.addEventListener('hashchange', () => {
    anchorPending = location.hash.startsWith('#baseline-');
    revealAnchor();
  });
  async function load() {
    try {
      const response = await fetch('preview-e109810569923f1d89b33f5e7a37dd8fa24c5dae30449baf/baseline-comparisons.json?v=20261112-30fps-crf24');
      if (!response.ok) throw new Error('Baseline comparison manifest unavailable');
      data = await response.json();
      filters.replaceChildren();
      for (const dataset of ['', ...datasets]) {
        const control = button(dataset || 'All datasets', 'vg-dataset-button', () => {
          activeDataset = dataset;
          updateFilters();
          render();
        });
        control.dataset.dataset = dataset;
        filters.append(control);
      }
      search.disabled = autoplayButton.disabled = false;
      updateFilters();
      updateAutoplay();
      render();
      revealAnchor();
    } catch {
      status.replaceChildren(node('span', '', 'The baseline comparisons could not be loaded. '), button('Try again', 'bc-button', load));
    }
  }
  load();
})();
