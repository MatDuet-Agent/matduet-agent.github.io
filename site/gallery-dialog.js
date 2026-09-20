(() => {
  'use strict';
  const dialog = document.querySelector('#video-graph-dialog');
  const graphImage = document.querySelector('#video-graph-image');
  const viewport = document.querySelector('#video-graph-viewport');
  const zoom = document.querySelector('#video-graph-zoom');
  function setZoom() {
    graphImage.style.width = Math.max(200, (viewport.clientWidth - 32) * Number(zoom.value)) + 'px';
  }
  document.addEventListener('matduet:open-graph', event => {
    const row = event.detail;
    for (const video of document.querySelectorAll('.video-gallery video')) {
      video.autoplay = false;
      video.pause();
    }
    document.querySelector('#video-graph-title').textContent = row.title;
    document.querySelector('#video-graph-original').href = row.graph;
    graphImage.src = row.graph;
    graphImage.alt = 'Shader graph for ' + row.title;
    zoom.value = '1';
    dialog.showModal();
    setZoom();
    viewport.scrollTo(0, 0);
  });
  zoom.addEventListener('input', setZoom);
  document.querySelector('#video-graph-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  window.addEventListener('resize', () => { if (dialog.open) setZoom(); });
})();
