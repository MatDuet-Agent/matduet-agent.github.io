(() => {
  'use strict';
  const materials = window.MATDUET_MATERIALS;
  const regions = document.querySelector('.scene-regions');
  const markers = document.querySelector('.scene-markers');
  const selector = document.querySelector('.material-selector');
  const title = document.querySelector('#material-name');
  const render = document.querySelector('#material-render');
  const graph = document.querySelector('#material-graph');
  const renderLink = document.querySelector('#render-link');
  const graphLink = document.querySelector('#graph-link');
  let requested = null;
  let selectionVersion = 0;
  const assets = new Map();

  function loadImage(src) {
    if (!assets.has(src)) {
      const image = new Image();
      const ready = new Promise((resolve, reject) => {
        image.onload = () => resolve(image);
        image.onerror = () => { assets.delete(src); reject(new Error('Image unavailable: ' + src)); };
      });
      image.src = src;
      assets.set(src, ready);
    }
    return assets.get(src);
  }

  async function selectMaterial(material) {
    if (requested === material.id) return;
    requested = material.id;
    const version = ++selectionVersion;
    document.querySelectorAll('[data-material]').forEach(element => {
      const active = element.dataset.material === material.id;
      element.classList.toggle('is-active', active);
      if (element.matches('button')) element.setAttribute('aria-pressed', String(active));
    });
    document.querySelector('#scene-selection').textContent = material.name;
    try {
      await Promise.all([loadImage(material.render), loadImage(material.graph)]);
    } catch {
      if (version !== selectionVersion) return;
      requested = null;
      document.querySelector('#scene-selection').textContent = material.name + ' — preview unavailable';
      return;
    }
    if (version !== selectionVersion) return;
    title.textContent = material.name;
    render.src = material.render;
    render.alt = 'Flat render of the ' + material.name + ' procedural material.';
    graph.src = material.graph;
    graph.alt = 'Blender shader graph for the ' + material.name + ' material.';
    renderLink.href = material.render;
    graphLink.href = material.graph;
    renderLink.setAttribute('aria-label', 'Open full-size flat render for ' + material.name);
    graphLink.setAttribute('aria-label', 'Open full-size shader graph for ' + material.name);
  }

  materials.forEach(material => {
    material.regions.forEach(points => {
      const polygon = document.createElementNS('http://www.w3.org/2000/svg', 'polygon');
      polygon.setAttribute('points', points);
      polygon.classList.add('scene-region');
      polygon.dataset.material = material.id;
      polygon.dataset.layer = material.layer || 0;
      polygon.addEventListener('pointerenter', event => { if (event.pointerType !== 'touch') selectMaterial(material); });
      polygon.addEventListener('click', () => selectMaterial(material));
      regions.append(polygon);
    });
    const marker = document.createElement('span');
    marker.className = 'scene-marker';
    marker.dataset.material = material.id;
    marker.style.left = material.anchor[0] / 20 + '%';
    marker.style.top = material.anchor[1] / 9 + '%';
    markers.append(marker);
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'material-button';
    button.dataset.material = material.id;
    button.textContent = material.name;
    button.setAttribute('aria-controls', 'material-detail');
    button.setAttribute('aria-pressed', 'false');
    button.addEventListener('click', () => selectMaterial(material));
    button.addEventListener('focus', () => selectMaterial(material));
    button.addEventListener('pointerenter', event => { if (event.pointerType !== 'touch') selectMaterial(material); });
    selector.append(button);
  });
  Array.from(regions.children).sort((a, b) => Number(a.dataset.layer) - Number(b.dataset.layer)).forEach(region => regions.append(region));
  selectMaterial(materials[0]);
})();
