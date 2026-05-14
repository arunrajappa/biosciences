'use strict';

/* ============================================================
   Chem Lab Workbench
   ============================================================ */

const SVG_NS = 'http://www.w3.org/2000/svg';

// ── State ────────────────────────────────────────────────────
const state = {
  atoms:       [],   // [{id, element, elementData, x, y, usedBonds}]
  bonds:       [],   // [{id, from, to, order}]
  selectedId:  null,
  bondOrder:   1,
  drag:        null, // {atomId, originX, originY, svgStartX, svgStartY, moved}
  recognized:  [],   // [{atomIds: Set, molecule}]
  nextAtomId:  1,
  nextBondId:  1,
  history:     [],
};

// ── Precomputed molecule signatures ──────────────────────────
const MOL_SIGS = MOLECULES_DATA.map(mol => {
  const atoms = mol.structure.atoms;
  const bonds = mol.structure.bonds;
  const deg = {};
  atoms.forEach(a => deg[a.id] = 0);
  bonds.forEach(b => {
    deg[b.from] = (deg[b.from] || 0) + b.order;
    deg[b.to]   = (deg[b.to]   || 0) + b.order;
  });
  const sig = atoms.map(a => `${a.element}:${deg[a.id]}`).sort().join('|');
  return { sig, mol };
});

// ── DOM refs ─────────────────────────────────────────────────
let svg, bondsLayer, atomsLayer;

// ── Init ─────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  svg        = document.getElementById('workbench-svg');
  bondsLayer = document.getElementById('bonds-layer');
  atomsLayer = document.getElementById('atoms-layer');

  setupSvgEvents();
  buildElementTray();
  render();
  triggerRecognition();

  // If arriving from periodic table
  const pending = sessionStorage.getItem('addElement');
  if (pending) {
    sessionStorage.removeItem('addElement');
    addAtom(pending);
  }

  document.addEventListener('keydown', e => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'z') { e.preventDefault(); wbUndo(); }
    if (e.key === 'Escape') { state.selectedId = null; render(); updateAtomPanel(); }
    if (e.key === '1') wbSetBondOrder(1);
    if (e.key === '2') wbSetBondOrder(2);
    if (e.key === '3') wbSetBondOrder(3);
  });
});

// ── Element tray ─────────────────────────────────────────────
const METAL_CATS = new Set(['alkali_metal', 'alkaline_earth', 'transition_metal', 'post_transition', 'lanthanide', 'actinide']);

function buildElementTray() {
  const tray = document.getElementById('element-tray');
  tray.innerHTML = '';
  // Sort by atomic number but put common organic ones first
  const priority = ['H','C','N','O','S','P','F','Cl','Br','I'];
  const sorted = [...ELEMENTS_DATA].sort((a, b) => {
    const pa = priority.indexOf(a.symbol), pb = priority.indexOf(b.symbol);
    if (pa !== -1 && pb !== -1) return pa - pb;
    if (pa !== -1) return -1;
    if (pb !== -1) return 1;
    return a.atomic_number - b.atomic_number;
  });

  sorted.forEach(el => {
    const div = document.createElement('div');
    div.className = 'tray-atom';
    div.title = `${el.name} (Z=${el.atomic_number})\nMax bonds: ${el.max_bonds}\nClick to add`;
    div.style.backgroundColor = el.color_hex;
    div.style.color = labelColor(el.color_hex);
    div.dataset.category = el.category;
    div.innerHTML = `
      <span class="tray-atom-number">${el.atomic_number}</span>
      <span class="tray-atom-symbol">${el.symbol}</span>
      <span class="tray-atom-bonds">${el.max_bonds}⚬</span>
    `;
    div.addEventListener('click', () => addAtom(el.symbol));
    tray.appendChild(div);
  });
}

function wbTrayFilter(cat, btn) {
  document.querySelectorAll('.tray-filter').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  document.querySelectorAll('.tray-atom').forEach(el => {
    if (cat === 'all') { el.classList.remove('hidden-filter'); return; }
    const ec = el.dataset.category;
    let show = false;
    if (cat === 'nonmetal') show = (ec === 'nonmetal' || ec === 'halogen');
    else if (cat === 'halogen') show = (ec === 'halogen');
    else if (cat === 'metal') show = METAL_CATS.has(ec) || ec === 'post_transition' || ec === 'metalloid';
    else if (cat === 'noble_gas') show = (ec === 'noble_gas');
    el.classList.toggle('hidden-filter', !show);
  });
}

// ── Atom management ──────────────────────────────────────────
function addAtom(symbol) {
  const elementData = ELEMENTS_DATA.find(e => e.symbol === symbol);
  if (!elementData) return;

  saveHistory();
  const rect = svg.getBoundingClientRect();
  // Scatter near center with some jitter
  const cx = rect.width / 2 + (Math.random() - 0.5) * 160;
  const cy = rect.height / 2 + (Math.random() - 0.5) * 120;
  state.atoms.push({ id: state.nextAtomId++, element: symbol, elementData, x: cx, y: cy, usedBonds: 0 });
  render();
  triggerRecognition();
  showToast(`Added ${elementData.name}`, 'info', 1200);
}

function removeAtom(atomId) {
  saveHistory();
  // Remove all bonds to this atom first
  const bondIds = state.bonds.filter(b => b.from === atomId || b.to === atomId).map(b => b.id);
  bondIds.forEach(bid => removeBondById(bid, false));
  state.atoms = state.atoms.filter(a => a.id !== atomId);
  if (state.selectedId === atomId) state.selectedId = null;
  render();
  triggerRecognition();
  updateAtomPanel();
}

function removeBondById(bondId, doHistory = true) {
  const bond = state.bonds.find(b => b.id === bondId);
  if (!bond) return;
  if (doHistory) saveHistory();
  const fromAtom = state.atoms.find(a => a.id === bond.from);
  const toAtom   = state.atoms.find(a => a.id === bond.to);
  if (fromAtom) fromAtom.usedBonds -= bond.order;
  if (toAtom)   toAtom.usedBonds   -= bond.order;
  state.bonds = state.bonds.filter(b => b.id !== bondId);
  render();
  triggerRecognition();
}

function tryBond(fromId, toId) {
  if (fromId === toId) return;
  const from = state.atoms.find(a => a.id === fromId);
  const to   = state.atoms.find(a => a.id === toId);
  if (!from || !to) return;

  // Already bonded?
  const existing = state.bonds.find(b =>
    (b.from === fromId && b.to === toId) ||
    (b.from === toId   && b.to === fromId)
  );
  if (existing) {
    showToast('Already bonded — right-click the bond to remove it first.', 'error');
    return;
  }

  const avFrom = from.elementData.max_bonds - from.usedBonds;
  const avTo   = to.elementData.max_bonds   - to.usedBonds;
  const need   = state.bondOrder;

  if (from.elementData.max_bonds === 0 || to.elementData.max_bonds === 0) {
    showToast(`Noble gases don't form bonds!`, 'error');
    return;
  }
  if (avFrom < need) {
    showToast(`${from.element} only has ${avFrom} bond slot${avFrom !== 1 ? 's' : ''} left.`, 'error');
    return;
  }
  if (avTo < need) {
    showToast(`${to.element} only has ${avTo} bond slot${avTo !== 1 ? 's' : ''} left.`, 'error');
    return;
  }

  saveHistory();
  state.bonds.push({ id: state.nextBondId++, from: fromId, to: toId, order: need });
  from.usedBonds += need;
  to.usedBonds   += need;
  state.selectedId = null;
  render();
  triggerRecognition();
}

// ── Auto-hydrogen ─────────────────────────────────────────────
function wbAutoHydrogen() {
  const hData = ELEMENTS_DATA.find(e => e.symbol === 'H');
  if (!hData) return;
  saveHistory();
  let added = 0;
  const nonHatoms = state.atoms.filter(a => a.element !== 'H');
  nonHatoms.forEach(atom => {
    const avail = atom.elementData.max_bonds - atom.usedBonds;
    for (let i = 0; i < avail; i++) {
      const rect = svg.getBoundingClientRect();
      const angle = (Math.PI * 2 / Math.max(avail, 1)) * i + Math.random() * 0.3;
      const r = 60;
      const hx = atom.x + Math.cos(angle) * r;
      const hy = atom.y + Math.sin(angle) * r;
      const hId = state.nextAtomId++;
      state.atoms.push({ id: hId, element: 'H', elementData: hData, x: hx, y: hy, usedBonds: 0 });
      state.bonds.push({ id: state.nextBondId++, from: atom.id, to: hId, order: 1 });
      atom.usedBonds += 1;
      added++;
    }
  });
  render();
  triggerRecognition();
  if (added) showToast(`Added ${added} hydrogen atom${added !== 1 ? 's' : ''}`, 'success');
  else showToast('All atoms are already saturated', 'info');
}

// ── Toolbar actions ───────────────────────────────────────────
function wbSetBondOrder(n) {
  state.bondOrder = n;
  document.querySelectorAll('.bond-btn').forEach(b => b.classList.remove('active'));
  document.getElementById(`bond-${n}`).classList.add('active');
  const labels = { 1: 'Single', 2: 'Double', 3: 'Triple' };
  setHint(`${labels[n]} bond selected. Click an atom, then click another to bond them.`);
}

function wbClear() {
  if (state.atoms.length === 0) return;
  saveHistory();
  state.atoms = [];
  state.bonds = [];
  state.selectedId = null;
  state.recognized = [];
  render();
  updateAtomPanel();
  updateMoleculePanel();
}

function wbUndo() {
  if (state.history.length === 0) { showToast('Nothing to undo', 'info', 1000); return; }
  const snap = state.history.pop();
  state.atoms      = snap.atoms;
  state.bonds      = snap.bonds;
  state.nextAtomId = snap.nextAtomId;
  state.nextBondId = snap.nextBondId;
  state.selectedId = null;
  render();
  triggerRecognition();
  updateAtomPanel();
}

// ── History ───────────────────────────────────────────────────
function saveHistory() {
  state.history.push({
    atoms:       JSON.parse(JSON.stringify(state.atoms)),
    bonds:       JSON.parse(JSON.stringify(state.bonds)),
    nextAtomId:  state.nextAtomId,
    nextBondId:  state.nextBondId,
  });
  if (state.history.length > 30) state.history.shift();
}

// ── Molecule recognition ──────────────────────────────────────
function findComponents() {
  const visited = new Set();
  const components = [];
  for (const atom of state.atoms) {
    if (visited.has(atom.id)) continue;
    const comp = new Set();
    const queue = [atom.id];
    while (queue.length) {
      const id = queue.shift();
      if (visited.has(id)) continue;
      visited.add(id); comp.add(id);
      state.bonds.forEach(b => {
        if (b.from === id && !visited.has(b.to))   queue.push(b.to);
        if (b.to   === id && !visited.has(b.from)) queue.push(b.from);
      });
    }
    components.push(comp);
  }
  return components;
}

function componentSignature(atomIds) {
  const atoms = state.atoms.filter(a => atomIds.has(a.id));
  const bonds = state.bonds.filter(b => atomIds.has(b.from) && atomIds.has(b.to));
  const deg = {};
  atoms.forEach(a => deg[a.id] = 0);
  bonds.forEach(b => {
    deg[b.from] = (deg[b.from] || 0) + b.order;
    deg[b.to]   = (deg[b.to]   || 0) + b.order;
  });
  return atoms.map(a => `${a.element}:${deg[a.id]}`).sort().join('|');
}

function triggerRecognition() {
  const components = findComponents();
  const prevCount  = state.recognized.length;
  state.recognized = [];

  for (const comp of components) {
    const sig = componentSignature(comp);
    for (const { sig: mSig, mol } of MOL_SIGS) {
      if (sig === mSig) {
        state.recognized.push({ atomIds: comp, molecule: mol });
        break;
      }
    }
  }

  updateMoleculePanel();
  render(); // re-render to show glow on recognized atoms

  // Show celebration for newly recognized molecules
  if (state.recognized.length > prevCount) {
    const newest = state.recognized[state.recognized.length - 1];
    showCelebration(newest.molecule);
  }
}

// ── SVG events ────────────────────────────────────────────────
function setupSvgEvents() {
  svg.addEventListener('mousedown', onMouseDown);
  svg.addEventListener('mousemove', onMouseMove);
  svg.addEventListener('mouseup',   onMouseUp);
  svg.addEventListener('contextmenu', onContextMenu);
  svg.addEventListener('mouseleave', () => {
    if (state.drag) { state.drag = null; }
  });
}

function svgPoint(e) {
  const rect = svg.getBoundingClientRect();
  return { x: e.clientX - rect.left, y: e.clientY - rect.top };
}

function atomAt(x, y) {
  for (let i = state.atoms.length - 1; i >= 0; i--) {
    const a = state.atoms[i];
    const r = atomRadius(a.element);
    const dx = x - a.x, dy = y - a.y;
    if (dx*dx + dy*dy <= r*r) return a;
  }
  return null;
}

function bondAt(x, y) {
  for (const bond of state.bonds) {
    const from = state.atoms.find(a => a.id === bond.from);
    const to   = state.atoms.find(a => a.id === bond.to);
    if (!from || !to) continue;
    const dist = pointToSegmentDist(x, y, from.x, from.y, to.x, to.y);
    if (dist < 8) return bond;
  }
  return null;
}

function pointToSegmentDist(px, py, ax, ay, bx, by) {
  const dx = bx - ax, dy = by - ay;
  const len2 = dx*dx + dy*dy;
  if (len2 === 0) return Math.hypot(px - ax, py - ay);
  let t = ((px - ax)*dx + (py - ay)*dy) / len2;
  t = Math.max(0, Math.min(1, t));
  return Math.hypot(px - (ax + t*dx), py - (ay + t*dy));
}

function onMouseDown(e) {
  if (e.button !== 0) return;
  const pt   = svgPoint(e);
  const atom = atomAt(pt.x, pt.y);
  if (atom) {
    state.drag = { atomId: atom.id, svgStartX: pt.x, svgStartY: pt.y, moved: false };
  }
}

function onMouseMove(e) {
  if (!state.drag) return;
  const pt  = svgPoint(e);
  const dx  = pt.x - state.drag.svgStartX;
  const dy  = pt.y - state.drag.svgStartY;
  if (!state.drag.moved && dx*dx + dy*dy > 16) state.drag.moved = true;
  if (state.drag.moved) {
    const atom = state.atoms.find(a => a.id === state.drag.atomId);
    if (atom) {
      atom.x = pt.x;
      atom.y = pt.y;
      render();
    }
  }
}

function onMouseUp(e) {
  if (e.button !== 0) return;
  const pt   = svgPoint(e);
  const drag = state.drag;
  state.drag = null;

  if (!drag) return;

  if (!drag.moved) {
    // It was a click, not a drag — handle selection / bonding
    const atom = state.atoms.find(a => a.id === drag.atomId);
    if (!atom) return;

    if (state.selectedId === null) {
      // Select this atom
      state.selectedId = atom.id;
      updateAtomPanel(atom);
      setHint(`${atom.element} selected (${atom.elementData.max_bonds - atom.usedBonds} bonds free). Click another atom to bond.`);
    } else if (state.selectedId === atom.id) {
      // Deselect
      state.selectedId = null;
      updateAtomPanel();
      setHint('Deselected. Click an atom to select it.');
    } else {
      // Bond them
      tryBond(state.selectedId, atom.id);
      updateAtomPanel();
    }
    render();
  }
}

function onContextMenu(e) {
  e.preventDefault();
  const pt   = svgPoint(e);
  const atom = atomAt(pt.x, pt.y);
  if (atom) { removeAtom(atom.id); return; }
  const bond = bondAt(pt.x, pt.y);
  if (bond) { removeBondById(bond.id); return; }
}

// ── Rendering ─────────────────────────────────────────────────
function atomRadius(symbol) { return symbol === 'H' ? 13 : 21; }

function labelColor(hex) {
  const r = parseInt(hex.slice(1,3), 16) || 0;
  const g = parseInt(hex.slice(3,5), 16) || 0;
  const b = parseInt(hex.slice(5,7), 16) || 0;
  return (0.299*r + 0.587*g + 0.114*b) / 255 > 0.55 ? '#111' : '#fff';
}

function render() {
  renderBonds();
  renderAtoms();
}

function recognizedAtomSet() {
  const s = new Set();
  state.recognized.forEach(r => r.atomIds.forEach(id => s.add(id)));
  return s;
}

function renderAtoms() {
  atomsLayer.innerHTML = '';
  const recSet = recognizedAtomSet();

  for (const atom of state.atoms) {
    const r          = atomRadius(atom.element);
    const isSelected = atom.id === state.selectedId;
    const isRec      = recSet.has(atom.id);
    const isFull     = atom.usedBonds >= atom.elementData.max_bonds && atom.elementData.max_bonds > 0;
    const avail      = atom.elementData.max_bonds - atom.usedBonds;

    const g = makeSVG('g');
    g.dataset.atomId = atom.id;
    g.style.cursor = 'grab';

    // Glow ring for recognized molecule
    if (isRec) {
      const glow = makeSVG('circle');
      setAttrs(glow, { cx: atom.x, cy: atom.y, r: r + 9, fill: 'none',
        stroke: '#3fb950', 'stroke-width': 2.5, opacity: 0.7,
        filter: 'url(#glow-green)' });
      glow.style.animation = 'pulse-glow 1.6s ease-in-out infinite';
      g.appendChild(glow);
    }

    // Selection ring
    if (isSelected) {
      const ring = makeSVG('circle');
      setAttrs(ring, { cx: atom.x, cy: atom.y, r: r + 6, fill: 'none',
        stroke: '#f0b429', 'stroke-width': 2.5, 'stroke-dasharray': '5 3',
        filter: 'url(#glow-gold)' });
      g.appendChild(ring);
    }

    // Main circle
    const circle = makeSVG('circle');
    const strokeColor = isSelected ? '#f0b429' : isFull ? '#e05757' : 'rgba(255,255,255,0.25)';
    setAttrs(circle, {
      cx: atom.x, cy: atom.y, r,
      fill: atom.elementData.color_hex,
      stroke: strokeColor, 'stroke-width': isSelected ? 2.5 : 1.5,
    });
    g.appendChild(circle);

    // Symbol label
    const lbl = makeSVG('text');
    setAttrs(lbl, {
      x: atom.x, y: atom.y,
      'text-anchor': 'middle', 'dominant-baseline': 'central',
      'font-size': r < 17 ? 10 : 12,
      'font-weight': 'bold', 'font-family': 'JetBrains Mono, monospace',
      fill: labelColor(atom.elementData.color_hex),
      'pointer-events': 'none',
    });
    lbl.textContent = atom.element;
    g.appendChild(lbl);

    // Available-bonds badge (only if not noble gas and has remaining bonds)
    if (atom.elementData.max_bonds > 0 && avail >= 0) {
      const bx = atom.x + r - 3, by = atom.y - r + 3;
      const badgeCircle = makeSVG('circle');
      const badgeColor  = avail === 0 ? '#e05757' : '#6e57e0';
      setAttrs(badgeCircle, { cx: bx, cy: by, r: 8, fill: '#0d1117', stroke: badgeColor, 'stroke-width': 1.5 });
      g.appendChild(badgeCircle);
      const badgeText = makeSVG('text');
      setAttrs(badgeText, {
        x: bx, y: by, 'text-anchor': 'middle', 'dominant-baseline': 'central',
        'font-size': 8, 'font-weight': 'bold', fill: badgeColor,
        'pointer-events': 'none',
      });
      badgeText.textContent = avail;
      g.appendChild(badgeText);
    }

    atomsLayer.appendChild(g);
  }

  // Inject pulse animation if needed
  if (!document.getElementById('glow-style')) {
    const style = document.createElement('style');
    style.id = 'glow-style';
    style.textContent = `
      @keyframes pulse-glow {
        0%, 100% { opacity: 0.4; r: 30; }
        50%       { opacity: 1;   r: 34; }
      }
    `;
    document.head.appendChild(style);
  }
}

function renderBonds() {
  bondsLayer.innerHTML = '';

  for (const bond of state.bonds) {
    const from = state.atoms.find(a => a.id === bond.from);
    const to   = state.atoms.find(a => a.id === bond.to);
    if (!from || !to) continue;

    const dx  = to.x - from.x, dy = to.y - from.y;
    const len = Math.hypot(dx, dy);
    if (len === 0) continue;
    const ux = dx/len, uy = dy/len;
    const px = -uy,    py =  ux; // perpendicular

    const r1 = atomRadius(from.element);
    const r2 = atomRadius(to.element);
    const x1 = from.x + ux * r1, y1 = from.y + uy * r1;
    const x2 = to.x   - ux * r2, y2 = to.y   - uy * r2;

    const g = makeSVG('g');
    g.dataset.bondId = bond.id;
    g.style.cursor = 'pointer';

    const strokeColor = '#c8d3dc';
    const sw = 2.5;

    if (bond.order === 1) {
      g.appendChild(makeLine(x1, y1, x2, y2, strokeColor, sw));
    } else if (bond.order === 2) {
      const off = 4;
      g.appendChild(makeLine(x1+px*off, y1+py*off, x2+px*off, y2+py*off, strokeColor, sw));
      g.appendChild(makeLine(x1-px*off, y1-py*off, x2-px*off, y2-py*off, strokeColor, sw));
    } else {
      const off = 5;
      g.appendChild(makeLine(x1, y1, x2, y2, strokeColor, sw));
      g.appendChild(makeLine(x1+px*off, y1+py*off, x2+px*off, y2+py*off, strokeColor, sw));
      g.appendChild(makeLine(x1-px*off, y1-py*off, x2-px*off, y2-py*off, strokeColor, sw));
    }

    // Wide invisible hit area for right-click
    const hit = makeLine(x1, y1, x2, y2, 'transparent', 14);
    hit.setAttribute('pointer-events', 'stroke');
    g.appendChild(hit);

    bondsLayer.appendChild(g);
  }
}

// ── SVG helpers ───────────────────────────────────────────────
function makeSVG(tag) { return document.createElementNS(SVG_NS, tag); }
function setAttrs(el, attrs) { Object.entries(attrs).forEach(([k, v]) => el.setAttribute(k, v)); }
function makeLine(x1, y1, x2, y2, stroke, width) {
  const l = makeSVG('line');
  setAttrs(l, { x1, y1, x2, y2, stroke, 'stroke-width': width, 'stroke-linecap': 'round' });
  return l;
}

// ── UI panels ─────────────────────────────────────────────────
function updateAtomPanel(atom) {
  const panel = document.getElementById('atom-info-panel');
  if (!atom) {
    panel.innerHTML = `
      <div class="sidebar-empty">
        <span class="sidebar-empty-icon">⚛️</span>
        <p>Click an atom on the workbench to see its details</p>
      </div>`;
    return;
  }
  const avail  = atom.elementData.max_bonds - atom.usedBonds;
  const bondsClass = avail === 0 ? 'bonds-full' : 'bonds-available';
  const lc = labelColor(atom.elementData.color_hex);
  panel.innerHTML = `
    <div class="atom-detail-card">
      <div class="atom-detail-symbol" style="background:${atom.elementData.color_hex}; color:${lc};">
        ${atom.element}
      </div>
      <div class="atom-detail-row"><span class="atom-detail-label">Element</span><span class="atom-detail-value">${atom.elementData.name}</span></div>
      <div class="atom-detail-row"><span class="atom-detail-label">Atomic #</span><span class="atom-detail-value">${atom.elementData.atomic_number}</span></div>
      <div class="atom-detail-row"><span class="atom-detail-label">Weight</span><span class="atom-detail-value">${atom.elementData.atomic_weight}</span></div>
      <div class="atom-detail-row"><span class="atom-detail-label">Valence e⁻</span><span class="atom-detail-value">${atom.elementData.valence_electrons}</span></div>
      <div class="atom-detail-row"><span class="atom-detail-label">Max bonds</span><span class="atom-detail-value">${atom.elementData.max_bonds}</span></div>
      <div class="atom-detail-row"><span class="atom-detail-label">Available</span><span class="atom-detail-value ${bondsClass}">${avail}</span></div>
      ${atom.elementData.electronegativity ? `<div class="atom-detail-row"><span class="atom-detail-label">Electronegativity</span><span class="atom-detail-value">${atom.elementData.electronegativity}</span></div>` : ''}
      <div class="atom-detail-desc">${atom.elementData.description}</div>
    </div>`;
}

function updateMoleculePanel() {
  const list = document.getElementById('molecule-list');
  if (state.recognized.length === 0) {
    list.innerHTML = `
      <div class="sidebar-empty">
        <span class="sidebar-empty-icon">✨</span>
        <p>Build a complete molecule to see it identified here</p>
      </div>`;
    return;
  }
  list.innerHTML = state.recognized.map(r => `
    <div class="molecule-card">
      <div class="mol-card-formula">${r.molecule.formula}</div>
      <div class="mol-card-name">${r.molecule.name}</div>
      <div class="mol-card-desc">${r.molecule.description}</div>
    </div>
  `).join('');
}

// ── Celebration ───────────────────────────────────────────────
function showCelebration(mol) {
  const overlay = document.getElementById('wb-celebration');
  document.getElementById('cel-formula').textContent = mol.formula;
  document.getElementById('cel-name').textContent    = mol.name;
  document.getElementById('cel-msg').textContent     = mol.celebration;
  document.getElementById('cel-fact').textContent    = mol.fun_fact || '';
  overlay.classList.remove('hidden');
  clearTimeout(showCelebration._t);
  showCelebration._t = setTimeout(() => overlay.classList.add('hidden'), 5000);
  overlay.onclick = () => { overlay.classList.add('hidden'); };
}

// ── Toast ─────────────────────────────────────────────────────
function showToast(msg, type = 'info', duration = 2500) {
  const toast = document.getElementById('wb-toast');
  toast.textContent = msg;
  toast.className = `wb-toast ${type}`;
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => toast.classList.add('hidden'), duration);
}

function setHint(msg) {
  const el = document.getElementById('toolbar-hint');
  if (el) el.textContent = msg;
}

// ── Global exports (called by HTML onclick) ───────────────────
window.wbUndo         = wbUndo;
window.wbClear        = wbClear;
window.wbAutoHydrogen = wbAutoHydrogen;
window.wbSetBondOrder = wbSetBondOrder;
window.wbTrayFilter   = wbTrayFilter;
