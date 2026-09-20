(() => {
  'use strict';
  const root = document.querySelector('#comparison-rows');
  if (!root) return;
  const featured = root.dataset.mode === 'featured';
  const search = document.querySelector('#comparison-search');
  const status = document.querySelector('#comparison-status');
  const dialog = document.querySelector('#video-graph-dialog');
  const visible = new Set();
  const manuallyPaused = new WeakSet();
  let data;
  let initialAnchorPending = location.hash === '#video-comparisons';
  function revealInitialAnchor() {
    const materials = document.querySelector('#video-gallery-rows');
    if (!initialAnchorPending || !data || (materials && !materials.childElementCount)) return;
    initialAnchorPending = false;
    if (location.hash === '#video-comparisons') document.querySelector('#video-comparisons').scrollIntoView({ behavior: 'instant' });
  }
  document.addEventListener('matduet:gallery-ready', revealInitialAnchor);
  const node = (tag, cls = '', text = '') => {
    const element = document.createElement(tag);
    element.className = cls;
    element.textContent = text;
    return element;
  };
  function link(text, href, cls = '') {
    const anchor = node('a', cls, text);
    anchor.href = href;
    anchor.target = '_blank';
    anchor.rel = 'noopener';
    return anchor;
  }
  function shouldPlay(video) {
    return video.isConnected && visible.has(video) && !manuallyPaused.has(video) &&
      !document.hidden && !dialog.open;
  }
  function sync(video) {
    video.autoplay = shouldPlay(video);
    if (!video.autoplay) { video.pause(); return; }
    if (!video.getAttribute('src')) video.src = video.dataset.src;
    if (!video.paused) return;
    video.play().then(() => { if (!shouldPlay(video)) video.pause(); }).catch(() => {
      // A browser may block autoplay or cancel a play request during scrolling.
    });
  }
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.isIntersecting && entry.intersectionRatio >= .1) visible.add(entry.target);
      else visible.delete(entry.target);
      if (entry.isIntersecting && !entry.target.poster) entry.target.poster = entry.target.dataset.poster;
      sync(entry.target);
    }
  }, { threshold: .1 });
  function syncVisible() { visible.forEach(sync); }
  document.addEventListener('visibilitychange', syncVisible);
  new MutationObserver(syncVisible).observe(dialog, { attributes: true, attributeFilter: ['open'] });

  function rowCard(row) {
    const article = node('article', 'vg-row');
    article.id = 'comparison-' + row.id;
    const head = node('div', 'vg-row-head'), title = node(featured ? 'h3' : 'h2', '', row.title);
    title.id = 'comparison-title-' + row.id;
    article.setAttribute('aria-labelledby', title.id);
    head.append(title);
    article.append(head);
    const panels = node('div', 'cg-panels'), input = node('div', 'cg-input');
    input.append(node('p', 'vg-caption', row.input.kind === 'image' ? 'Input image' : 'Text prompt'));
    if (row.input.kind === 'image') {
      const anchor = link('', row.input.image), image = node('img', 'cg-input-image');
      image.src = row.input.image;
      image.alt = 'Input image for ' + row.title;
      image.loading = 'lazy';
      image.decoding = 'async';
      anchor.append(image);
      input.append(anchor);
    } else input.append(node('blockquote', 'cg-prompt', row.input.prompt));
    const graph = node('details', 'cg-graph');
    graph.append(node('summary', '', 'Shader graph & .blend'));
    const graphLink = link('', row.graph, 'vg-graph-link');
    graphLink.setAttribute('aria-label', 'Inspect comparison shader graph for ' + row.title);
    const graphImage = node('img', 'vg-media');
    graphImage.src = row.graph;
    graphImage.alt = 'Shader graph for ' + row.title;
    graphImage.loading = 'lazy';
    graphImage.decoding = 'async';
    graphLink.append(graphImage, node('span', 'vg-graph-hint', 'Click to inspect ↗'));
    graphLink.addEventListener('click', event => {
      event.preventDefault();
      document.dispatchEvent(new CustomEvent('matduet:open-graph', { detail: row }));
    });
    const download = link('↓ Download .blend', row.blend, 'vg-download');
    download.removeAttribute('target');
    download.download = row.title.replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, '').toLowerCase() + '.blend';
    download.setAttribute('aria-label', 'Download comparison Blender material: ' + row.title);
    graph.append(graphLink, download);
    input.append(graph);
    const comparison = node('div', 'cg-comparison'), labels = node('div', 'cg-labels');
    labels.append(node('span', '', 'Generated video · VideoNeuMat'), node('span', '', 'MatDuet render'));
    const video = node('video', 'cg-video');
    video.dataset.src = row.video;
    video.dataset.poster = row.poster;
    video.preload = 'none';
    video.controls = false;
    video.muted = video.defaultMuted = video.loop = video.playsInline = true;
    video.tabIndex = 0;
    video.setAttribute('role', 'button');
    video.setAttribute('aria-label', 'Pause or resume comparison: ' + row.title);
    video.title = 'Click or press Space to pause or resume';
    video.append(link('Open comparison video', row.video));
    const toggle = () => {
      if (video.paused) manuallyPaused.delete(video);
      else manuallyPaused.add(video);
      sync(video);
    };
    video.addEventListener('click', toggle);
    video.addEventListener('keydown', event => {
      if (event.key === ' ' || event.key === 'Enter') { event.preventDefault(); toggle(); }
    });
    video.addEventListener('play', () => { if (!shouldPlay(video)) video.pause(); });
    const footer = node('div', 'cg-footer');
    footer.append(node('span', '', 'Moving light → moving viewpoint'));
    const enlarge = node('button', 'cg-enlarge', 'Enlarge');
    enlarge.type = 'button';
    enlarge.setAttribute('aria-label', 'Enlarge comparison: ' + row.title);
    enlarge.addEventListener('click', () => {
      if (video.requestFullscreen) video.requestFullscreen().catch(() => window.open(row.video, '_blank', 'noopener'));
      else window.open(row.video, '_blank', 'noopener');
    });
    footer.append(enlarge);
    comparison.append(labels, video, footer);
    panels.append(input, comparison);
    article.append(panels);
    observer.observe(video);
    return article;
  }
  function render() {
    for (const video of root.querySelectorAll('video')) { video.autoplay = false; video.pause(); }
    observer.disconnect();
    visible.clear();
    root.replaceChildren();
    const query = search ? search.value.trim().toLowerCase() : '';
    const matches = data.items.filter(row => !query || [row.title, row.input.prompt || ''].join(' ').toLowerCase().includes(query));
    for (const row of matches) root.append(rowCard(row));
    status.textContent = matches.length ? '' : 'No comparisons match your search.';
  }
  async function load() {
    try {
      const urls = ['comparison-gallery.json?v=20260920-webp'];
      if (featured) urls.push('gallery-highlights.json?v=20260920-pages');
      const responses = await Promise.all(urls.map(url => fetch(url)));
      if (responses.some(response => !response.ok)) throw new Error('Comparison gallery unavailable');
      const [manifest, highlights] = await Promise.all(responses.map(response => response.json()));
      data = manifest;
      if (featured) {
        const byId = new Map(data.items.map(row => [row.id, row]));
        data.items = highlights.comparisons.map(id => byId.get(id));
      }
      if (search) search.disabled = false;
      render();
      revealInitialAnchor();
    } catch {
      status.replaceChildren(node('span', '', 'The comparisons could not be loaded. '));
      const retry = node('button', 'vg-play', 'Try again');
      retry.addEventListener('click', load);
      status.append(retry);
    }
  }
  if (search) search.addEventListener('input', () => { if (data) render(); });
  load();
})();
