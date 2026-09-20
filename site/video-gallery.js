(() => {
  'use strict';
  const root = document.querySelector('#video-gallery-rows');
  const filters = document.querySelector('#video-datasets');
  const search = document.querySelector('#video-search');
  const status = document.querySelector('#video-gallery-status');
  const dialog = document.querySelector('#video-graph-dialog');
  const graphImage = document.querySelector('#video-graph-image');
  const viewport = document.querySelector('#video-graph-viewport');
  const zoom = document.querySelector('#video-graph-zoom');
  let data;
  let activeGroup = 'videoneumat';
  let limits = {};
  const visibleVideos = new Set();
  const manuallyPaused = new WeakSet();
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.isIntersecting && entry.intersectionRatio >= 0.1) visibleVideos.add(entry.target);
      else visibleVideos.delete(entry.target);
      syncVideo(entry.target);
    }
  }, { threshold: 0.1 });

  function shouldPlay(video) {
    return video.isConnected && visibleVideos.has(video) && !manuallyPaused.has(video) &&
      !document.hidden && !dialog.open;
  }
  function syncVideo(video) {
    video.autoplay = shouldPlay(video);
    if (!video.autoplay) { video.pause(); return; }
    if (!video.getAttribute('src')) video.src = video.dataset.src;
    if (!video.paused) return;
    video.play().then(() => {
      if (!shouldPlay(video)) video.pause();
    }).catch(() => {
      // Browsers may block autoplay or interrupt a pending play on scroll.
      // Keep the poster available; entering the viewport or tapping retries.
    });
  }
  function resumeVisibleVideos() {
    for (const video of visibleVideos) syncVideo(video);
  }

  function node(tag, className, text) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (text) element.textContent = text;
    return element;
  }
  function link(text, href, className) {
    const element = node('a', className, text);
    element.href = href;
    element.target = '_blank';
    element.rel = 'noopener';
    return element;
  }
  function image(src, alt) {
    const element = node('img', 'vg-media');
    element.src = src;
    element.alt = alt;
    element.loading = 'lazy';
    element.decoding = 'async';
    return element;
  }
  function pauseVideos() {
    for (const video of root.querySelectorAll('video')) { video.autoplay = false; video.pause(); }
  }
  function setZoom() {
    graphImage.style.width = Math.max(200, (viewport.clientWidth - 32) * Number(zoom.value)) + 'px';
  }
  function openGraph(row) {
    pauseVideos();
    document.querySelector('#video-graph-title').textContent = row.title;
    document.querySelector('#video-graph-original').href = row.graph;
    graphImage.src = row.graph;
    graphImage.alt = 'Shader graph for ' + row.title;
    zoom.value = '1';
    dialog.showModal();
    setZoom();
    viewport.scrollTo(0, 0);
  }
  document.addEventListener('matduet:open-graph', event => openGraph(event.detail));
  zoom.addEventListener('input', setZoom);
  document.querySelector('#video-graph-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  dialog.addEventListener('close', resumeVisibleVideos);
  window.addEventListener('resize', () => { if (dialog.open) setZoom(); });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) pauseVideos();
    else resumeVisibleVideos();
  });

  function rowCard(row) {
    const article = node('article', 'vg-row');
    article.id = 'material-' + row.id;
    const heading = node('div', 'vg-row-head');
    const title = node('h4', '', row.title);
    title.id = 'title-' + row.id;
    article.setAttribute('aria-labelledby', title.id);
    heading.append(title);
    if (row.edit) heading.append(node('span', 'vg-edited', 'Material editing'));
    article.append(heading);
    const panels = node('div', 'vg-panels');
    const input = node('figure', 'vg-panel');
    input.append(node('figcaption', 'vg-caption', row.input.kind === 'image' ? 'Input image' : 'Text prompt'));
    if (row.input.kind === 'image') {
      const anchor = link('', row.input.image, 'vg-image-link');
      anchor.setAttribute('aria-label', 'Open input image for ' + row.title);
      anchor.append(image(row.input.image, 'Input image for ' + row.title));
      input.append(anchor);
    } else {
      const prompt = node('div', 'vg-prompt');
      prompt.tabIndex = 0;
      prompt.setAttribute('role', 'region');
      prompt.setAttribute('aria-label', 'Text prompt for ' + row.title);
      if (row.input.prompt.length > 220) prompt.classList.add('vg-prompt-long');
      prompt.append(node('blockquote', '', row.input.prompt));
      input.append(prompt);
    }
    if (row.edit) input.append(node('p', 'vg-edit-note', row.edit));
    const rendered = node('figure', 'vg-panel');
    const videoUrl = row.video + '?v=512-crf24';
    const videoCaption = node('figcaption', 'vg-caption', 'MatDuet render');
    videoCaption.append(link('Open video ↗', videoUrl));
    rendered.append(videoCaption);
    const video = node('video', 'vg-media');
    video.dataset.src = videoUrl;
    video.poster = row.poster + '?v=512-q85';
    video.preload = 'none';
    video.controls = false;
    video.muted = true;
    video.defaultMuted = true;
    video.loop = true;
    video.playsInline = true;
    video.tabIndex = 0;
    video.setAttribute('role', 'button');
    video.setAttribute('aria-label', 'Pause or resume animation: ' + row.title);
    video.title = 'Click or press Space to pause or resume';
    video.append(link('Download video', videoUrl));
    const togglePlayback = () => {
      if (video.paused) manuallyPaused.delete(video);
      else manuallyPaused.add(video);
      syncVideo(video);
    };
    video.addEventListener('click', togglePlayback);
    video.addEventListener('keydown', event => {
      if (event.key === ' ' || event.key === 'Enter') {
        event.preventDefault();
        togglePlayback();
      }
    });
    video.addEventListener('play', () => { if (!shouldPlay(video)) video.pause(); });
    observer.observe(video);
    rendered.append(video, node('p', 'vg-video-footer', 'Moving light → moving viewpoint'));
    const graph = node('figure', 'vg-panel vg-graph-panel');
    const caption = node('figcaption', 'vg-caption', 'Shader graph');
    caption.append(link('Open SVG ↗', row.graph));
    const graphLink = link('', row.graph, 'vg-graph-link');
    graphLink.setAttribute('aria-label', 'Inspect shader graph for ' + row.title);
    graphLink.append(image(row.graph, 'Shader graph for ' + row.title), node('span', 'vg-graph-hint', 'Click to inspect ↗'));
    graphLink.addEventListener('click', event => { event.preventDefault(); openGraph(row); });
    const footer = node('div', 'vg-graph-footer');
    const download = link('↓ Download .blend', row.blend, 'vg-download');
    download.removeAttribute('target');
    download.download = row.title.replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, '').toLowerCase() + '.blend';
    download.setAttribute('aria-label', 'Download Blender material: ' + row.title);
    footer.append(download);
    graph.append(caption, graphLink, footer);
    panels.append(input, rendered, graph);
    article.append(panels);
    return article;
  }
  function render() {
    pauseVideos();
    observer.disconnect();
    visibleVideos.clear();
    root.replaceChildren();
    const query = search.value.trim().toLowerCase();
    for (const group of data.groups) {
      if (activeGroup && activeGroup !== group.id) continue;
      const rows = data.items.filter(row => row.group === group.id &&
        (!query || [row.title, row.input.prompt || '', row.edit || ''].join(' ').toLowerCase().includes(query)));
      if (!rows.length) continue;
      const section = node('section', 'vg-dataset');
      const title = node('h3', 'vg-dataset-title', group.label);
      title.id = 'dataset-' + group.id;
      section.setAttribute('aria-labelledby', title.id);
      section.append(title);
      let limit = limits[group.id] || 6;
      for (const row of rows.slice(0, limit)) section.append(rowCard(row));
      if (rows.length > limit) {
        const more = node('button', 'vg-more', 'Show more');
        more.type = 'button';
        more.setAttribute('aria-label', 'Show more ' + group.label + ' materials');
        more.addEventListener('click', () => {
          const next = rows.slice(limit, limit + 6).map(rowCard);
          for (const article of next) section.insertBefore(article, more);
          limit += 6;
          limits[group.id] = limit;
          if (limit >= rows.length) more.remove();
          const heading = next[0].querySelector('h4');
          heading.tabIndex = -1;
          heading.focus({ preventScroll: true });
        });
        section.append(more);
      }
      root.append(section);
    }
    for (const button of filters.children) button.setAttribute('aria-pressed', String(button.dataset.group === activeGroup));
    status.textContent = root.childElementCount ? '' : 'No materials match your search.';
  }
  async function load() {
    try {
      const response = await fetch('video-gallery.json?v=20260920-webp');
      if (!response.ok) throw new Error('Gallery unavailable');
      data = await response.json();
      for (const group of [{ id: '', label: 'All datasets' }, ...data.groups]) {
        const button = node('button', 'vg-dataset-button', group.label);
        button.type = 'button';
        button.dataset.group = group.id;
        button.setAttribute('aria-controls', 'video-gallery-rows');
        button.addEventListener('click', () => { activeGroup = group.id; render(); });
        filters.append(button);
      }
      search.disabled = false;
      search.addEventListener('input', () => { limits = {}; render(); });
      render();
      document.dispatchEvent(new Event('matduet:gallery-ready'));
    } catch {
      status.replaceChildren(node('span', '', 'The gallery could not be loaded. '));
      const retry = node('button', 'vg-play', 'Try again');
      retry.type = 'button';
      retry.addEventListener('click', () => { filters.replaceChildren(); status.textContent = 'Loading materials…'; load(); });
      status.append(retry);
    }
  }
  load();
})();
