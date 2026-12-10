'use strict';

/* ======================================================================= Konstanten */
const SOURCES = {
  steam:   { label: 'Steam',      color: '#66c0f4' },
  epic:    { label: 'Epic Games', color: '#d9dbe1' },
  gog:     { label: 'GOG',        color: '#b57cf0' },
  ubisoft: { label: 'Ubisoft',    color: '#3d8bff' },
  ea:      { label: 'EA',         color: '#ff4747' },
  battlenet: { label: 'Battle.net', color: '#148eff' },
  rockstar: { label: 'Rockstar',   color: '#fcaf17' },
  riot:    { label: 'Riot',       color: '#eb0029' },
  amazon:  { label: 'Amazon',     color: '#ff9900' },
  xbox:    { label: 'Xbox',       color: '#2ecc40' },
  manual:  { label: 'Eigene',     color: '#f5a524' },
};

const ICONS = {
  steam: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><circle cx="15.5" cy="9.5" r="2.5"/><path d="m3.5 14 5 2.1a2.6 2.6 0 0 0 4.8-1.3l2.2-2.8"/><circle cx="10.8" cy="15.3" r="1.2"/></svg>',
  bulb: '<svg viewBox="0 0 24 24"><path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.6 10.8c.7.6 1.1 1.3 1.1 2.2h5c0-.9.4-1.6 1.1-2.2A6 6 0 0 0 12 3z"/></svg>',
  palette: '<svg viewBox="0 0 24 24"><path d="M12 3a9 9 0 1 0 0 18c1.2 0 1.8-.9 1.4-2-.5-1.2.3-2.5 1.6-2.5H17a4 4 0 0 0 4-4C21 7 17 3 12 3z"/><circle cx="7.5" cy="11" r="1.2"/><circle cx="10" cy="7" r="1.2"/><circle cx="14.5" cy="7" r="1.2"/></svg>',
  plug: '<svg viewBox="0 0 24 24"><path d="M9 3v4M15 3v4"/><path d="M6.5 7h11v3.5a5.5 5.5 0 0 1-11 0z"/><path d="M12 16v5"/></svg>',
  fan: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="1.8"/><path d="M12 10.2c-.4-3 .3-6.2 3-6.7 2.3-.4 3.5 2.1 2 4-1.2 1.6-3 2.3-5 2.7"/><path d="M13.6 12.9c2.8 1.2 5.2 3.4 4.3 6-.8 2.2-3.5 2-4.5-.2-.8-1.8-.6-3.8 0-5.8"/><path d="M10.4 13c-2.4 1.8-5.6 2.8-7.3.7-1.5-1.8.1-4.1 2.5-3.8 2 .2 3.5 1.5 4.8 3.1"/></svg>',
  thermo: '<svg viewBox="0 0 24 24"><path d="M10 4.5a2 2 0 0 1 4 0v9.3a4 4 0 1 1-4 0z"/><path d="M12 10v6"/></svg>',
  gauge: '<svg viewBox="0 0 24 24"><path d="M4 16a8 8 0 1 1 16 0"/><path d="m12 16 4-5"/><circle cx="12" cy="16" r="1.3"/></svg>',
  moon: '<svg viewBox="0 0 24 24"><path d="M19.5 14.5A8 8 0 0 1 9.5 4.5a8 8 0 1 0 10 10z"/></svg>',
  bolt: '<svg viewBox="0 0 24 24"><path d="M13 3 5 13.5h6L10 21l8-10.5h-6z"/></svg>',
  sort: '<svg viewBox="0 0 24 24"><path d="M4 7h11M4 12h7M4 17h4"/><path d="M18 5v14m0 0-3-3m3 3 3-3"/></svg>',
  layers: '<svg viewBox="0 0 24 24"><path d="m12 3.5 8.5 4.5-8.5 4.5L3.5 8z"/><path d="m3.5 12 8.5 4.5 8.5-4.5"/><path d="m3.5 16 8.5 4.5 8.5-4.5" opacity=".55"/></svg>',
  folder2: '<svg viewBox="0 0 24 24"><path d="M3.5 7.5a2 2 0 0 1 2-2h4l2 2.2h7a2 2 0 0 1 2 2v7.8a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/><path d="M12 11v5M9.5 13.5h5"/></svg>',
  check: '<svg viewBox="0 0 24 24"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>',
  list: '<svg viewBox="0 0 24 24"><path d="M8.5 6.5h11M8.5 12h11M8.5 17.5h11"/><circle cx="4.8" cy="6.5" r="1"/><circle cx="4.8" cy="12" r="1"/><circle cx="4.8" cy="17.5" r="1"/></svg>',
  dice: '<svg viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="16" rx="3.5"/><circle cx="8.8" cy="8.8" r="1.1" fill="currentColor"/><circle cx="15.2" cy="15.2" r="1.1" fill="currentColor"/><circle cx="15.2" cy="8.8" r="1.1" fill="currentColor"/><circle cx="8.8" cy="15.2" r="1.1" fill="currentColor"/><circle cx="12" cy="12" r="1.1" fill="currentColor"/></svg>',
  home: '<svg viewBox="0 0 24 24"><path d="M4 10.5 12 4l8 6.5V19a1.5 1.5 0 0 1-1.5 1.5h-4v-6h-5v6h-4A1.5 1.5 0 0 1 4 19z"/></svg>',
  keyboard: '<svg viewBox="0 0 24 24"><rect x="3" y="6" width="18" height="12" rx="2"/><path d="M7 10h.01M11 10h.01M15 10h.01M7 14h10"/></svg>',
  grid: '<svg viewBox="0 0 24 24"><rect x="4" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.5"/></svg>',
  star: '<svg viewBox="0 0 24 24"><path d="m12 3.8 2.5 5.1 5.6.8-4 4 .9 5.6-5-2.7-5 2.7.9-5.6-4-4 5.6-.8z"/></svg>',
  clock: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.2"/><path d="M12 7.5V12l3 2"/></svg>',
  eyeOff: '<svg viewBox="0 0 24 24"><path d="M3 3l18 18M10.6 6.2A9.6 9.6 0 0 1 12 6c5 0 8.5 4.5 9.5 6-.5.8-1.6 2.2-3.1 3.5M6.6 7.6C4.6 9 3.2 10.9 2.5 12c1 1.5 4.5 6 9.5 6 1.5 0 2.9-.4 4.1-1"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/></svg>',
  eye: '<svg viewBox="0 0 24 24"><path d="M2.5 12C3.5 10.5 7 6 12 6s8.5 4.5 9.5 6c-1 1.5-4.5 6-9.5 6s-8.5-4.5-9.5-6z"/><circle cx="12" cy="12" r="3"/></svg>',
  plus: '<svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg>',
  refresh: '<svg viewBox="0 0 24 24"><path d="M20 12a8 8 0 1 1-2.4-5.7M20 4v4.5h-4.5"/></svg>',
  play: '<svg viewBox="0 0 24 24"><path d="M7 4.8v14.4a1 1 0 0 0 1.5.9l11.3-7.2a1 1 0 0 0 0-1.8L8.5 3.9A1 1 0 0 0 7 4.8z"/></svg>',
  folder: '<svg viewBox="0 0 24 24"><path d="M3.5 7.5a2 2 0 0 1 2-2h4l2 2.2h7a2 2 0 0 1 2 2v7.8a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/></svg>',
  image: '<svg viewBox="0 0 24 24"><rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><circle cx="9" cy="10" r="1.8"/><path d="m20.5 16-5-5-9 8.5"/></svg>',
  undo: '<svg viewBox="0 0 24 24"><path d="M9 14 4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/></svg>',
  edit: '<svg viewBox="0 0 24 24"><path d="M4 20h4L19 9a2.8 2.8 0 0 0-4-4L4 16z"/><path d="m13.5 6.5 4 4"/></svg>',
  trash: '<svg viewBox="0 0 24 24"><path d="M4.5 7h15M10 11v6M14 11v6M6 7l1 12a2 2 0 0 0 2 1.8h6a2 2 0 0 0 2-1.8l1-12M9 7V4.8h6V7"/></svg>',
  more: '<svg viewBox="0 0 24 24"><circle cx="5.5" cy="12" r="1.3"/><circle cx="12" cy="12" r="1.3"/><circle cx="18.5" cy="12" r="1.3"/></svg>',
  close: '<svg viewBox="0 0 24 24"><path d="m6.5 6.5 11 11M17.5 6.5l-11 11"/></svg>',
  search: '<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
  gamepad: '<svg viewBox="0 0 24 24"><path d="M7 8h10a4.5 4.5 0 0 1 4.4 5.4l-.7 3.4a2.4 2.4 0 0 1-4.1 1.1L14.2 16H9.8l-2.4 1.9a2.4 2.4 0 0 1-4.1-1.1l-.7-3.4A4.5 4.5 0 0 1 7 8z"/><path d="M8 11v3M6.5 12.5h3M15.5 12h.01M17.5 13.5h.01"/></svg>',
  cpu: '<svg viewBox="0 0 24 24"><rect x="6.5" y="6.5" width="11" height="11" rx="2"/><rect x="9.5" y="9.5" width="5" height="5" rx=".8"/><path d="M9.5 3.5v3M14.5 3.5v3M9.5 17.5v3M14.5 17.5v3M3.5 9.5h3M3.5 14.5h3M17.5 9.5h3M17.5 14.5h3"/></svg>',
  heart: '<svg viewBox="0 0 24 24"><path d="M12 20s-7.5-4.6-7.5-10.2A4.3 4.3 0 0 1 12 7.4a4.3 4.3 0 0 1 7.5 2.4C19.5 15.4 12 20 12 20z"/></svg>',
  star2: '<svg viewBox="0 0 24 24"><path d="m12 3.8 2.5 5.1 5.6.8-4 4 .9 5.6-5-2.7-5 2.7.9-5.6-4-4 5.6-.8z"/></svg>',
  code: '<svg viewBox="0 0 24 24"><path d="m8.5 8-4 4 4 4M15.5 8l4 4-4 4M13.5 5.5l-3 13"/></svg>',
  globe: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.5 2.5 3.5 5.5 3.5 8.5s-1 6-3.5 8.5c-2.5-2.5-3.5-5.5-3.5-8.5s1-6 3.5-8.5z"/></svg>',
  download: '<svg viewBox="0 0 24 24"><path d="M12 4v11M7.5 10.5 12 15l4.5-4.5M5 19.5h14"/></svg>',
  gift: '<svg viewBox="0 0 24 24"><rect x="3.5" y="8" width="17" height="4" rx="1"/><path d="M5 12v7.5a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V12M12 8v12.5M12 8C10.5 5 7 4.5 7 6.5S10 8 12 8zm0 0c1.5-3 5-3.5 5-1.5S14 8 12 8z"/></svg>',
  gear: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M12 2.8v2.4M12 18.8v2.4M4.2 7.5l2.1 1.2M17.7 15.3l2.1 1.2M4.2 16.5l2.1-1.2M17.7 8.7l2.1-1.2"/><circle cx="12" cy="12" r="6.6"/></svg>',
  tag: '<svg viewBox="0 0 24 24"><path d="M3.5 12.6V4.8a1.3 1.3 0 0 1 1.3-1.3h7.8l8 8a1.8 1.8 0 0 1 0 2.6l-6.6 6.6a1.8 1.8 0 0 1-2.6 0z"/><circle cx="8.3" cy="8.3" r="1.5"/></svg>',
  external: '<svg viewBox="0 0 24 24"><path d="M14 4.5h5.5V10M19.5 4.5 11 13M18 14v4a1.5 1.5 0 0 1-1.5 1.5h-11A1.5 1.5 0 0 1 4 18V7a1.5 1.5 0 0 1 1.5-1.5h4"/></svg>',
  trophy: '<svg viewBox="0 0 24 24"><path d="M8 4.5h8v5a4 4 0 0 1-8 0z"/><path d="M8 6.5H5.5a2.5 2.5 0 0 0 2.6 3.4M16 6.5h2.5a2.5 2.5 0 0 1-2.6 3.4M12 13.5V17M8.5 20h7M9.5 17h5v3h-5z"/></svg>',
  hourglass: '<svg viewBox="0 0 24 24"><path d="M7 3.5h10M7 20.5h10M8 3.5v3.2a4 4 0 0 0 1.6 3.2L12 12l2.4-2.1A4 4 0 0 0 16 6.7V3.5M8 20.5v-3.2a4 4 0 0 1 1.6-3.2L12 12l2.4 2.1a4 4 0 0 1 1.6 3.2v3.2"/></svg>',
  lock: '<svg viewBox="0 0 24 24"><rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/></svg>',
  alert: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M12 8v4.5M12 16h.01"/></svg>',
};

const icon = (name) => `<span data-icon="${name}">${ICONS[name] || ''}</span>`;
const $ = (sel, root = document) => root.querySelector(sel);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const norm = (s) => String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]/g, '');
const byName = (a, b) => a.name.localeCompare(b.name, 'de', { sensitivity: 'base', numeric: true });

function goView(view) {
  if (state.view === view) return;
  state.view = view;
  $('#content').scrollTo({ top: 0, behavior: 'instant' });
  viewTransition();
  render();
  animateNext = false;
}

function hydrateIcons(root = document) {
  root.querySelectorAll('[data-icon]').forEach((el) => {
    if (!el.firstChild) el.innerHTML = ICONS[el.dataset.icon] || '';
  });
}

function timeAgo(ts) {
  if (!ts) return 'Noch nie gespielt';
  const s = Date.now() / 1000 - ts;
  if (s < 60) return 'Gerade eben';
  if (s < 3600) return `Vor ${Math.floor(s / 60)} Min.`;
  if (s < 86400) return `Vor ${Math.floor(s / 3600)} Std.`;
  const d = Math.floor(s / 86400);
  if (d === 1) return 'Gestern';
  if (d < 30) return `Vor ${d} Tagen`;
  return new Date(ts * 1000).toLocaleDateString('de-DE', { day: 'numeric', month: 'short', year: 'numeric' });
}

/* ======================================================================= Animationen */
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
let animateNext = true;  // nur bei Ansichts-/Filterwechsel animieren, nicht bei Hintergrund-Updates

function fillGrid(container, children) {
  container.classList.remove('anim-in');
  children.forEach((c, i) => c.style.setProperty('--i', Math.min(i, 18)));
  container.replaceChildren(...children);
  if (animateNext && !reduceMotion) { void container.offsetWidth; container.classList.add('anim-in'); }
}

function viewTransition() {
  animateNext = true;
  if (reduceMotion) return;
  $('#content').animate([{ opacity: 0, transform: 'translateY(8px)' }, { opacity: 1, transform: 'none' }],
    { duration: 320, easing: 'cubic-bezier(.2,.8,.2,1)' });
}

function hideAnimated(el, done) {
  if (el.hidden) return;
  if (reduceMotion) { el.hidden = true; done && done(); return; }
  el.classList.add('closing');
  clearTimeout(el._hideTimer);
  el._hideTimer = setTimeout(() => { el.hidden = true; el.classList.remove('closing'); done && done(); }, 190);
}

function showEl(el) {
  clearTimeout(el._hideTimer);  // falls es gerade noch ausblendet
  el.classList.remove('closing');
  el.hidden = false;
}

function pop(el) {
  el.classList.remove('pop'); void el.offsetWidth; el.classList.add('pop');
}

/* ======================================================================= Kleine Einstellungen im Browser-Speicher */
function loadPref(k, d) { try { const v = localStorage.getItem('lumen.' + k); return v === null ? d : JSON.parse(v); } catch { return d; } }
function savePref(k, v) { try { localStorage.setItem('lumen.' + k, JSON.stringify(v)); } catch { /* egal */ } }
const fmtHours = (min) => !min ? '' : min < 60 ? `${min} Min.` : `${(min / 60).toFixed(min < 600 ? 1 : 0).replace('.', ',')} Std.`;
const fmtSize = (b) => !b ? '' : b >= 1e9 ? `${(b / 1e9).toFixed(1).replace('.', ',')} GB` : `${Math.round(b / 1e6)} MB`;

/* ======================================================================= Backend-Brücke */
let backend = null;
let booted = false;
const api = (name, ...args) => (backend ? backend[name](...args) : Mock[name](...args));

/* ======================================================================= Zustand */
const state = { games: [], view: 'home', query: '', sort: loadPref('libSort', 'name'), detail: null,
  shop: { mode: 'top', query: '', data: null, loading: false, error: null, loaded: false }, settings: null };
const wish = { keys: new Set(), items: [], loaded: false, checking: false };
let collections = [];
const findGame = (id) => state.games.find((g) => g.id === id);
const replaceGame = (g) => {
  if (!g) return;
  const i = state.games.findIndex((x) => x.id === g.id);
  if (i >= 0) state.games[i] = g; else state.games.push(g);
};

/* ======================================================================= Artwork */
function tileFor(name, extra = '') {
  let h = 0;
  for (const c of name) h = (h * 31 + c.charCodeAt(0)) >>> 0;
  const hue = h % 360;
  const el = document.createElement('div');
  el.className = 'tile ' + extra;
  el.style.setProperty('--h', hue);
  el.style.setProperty('--h2', (hue + 50) % 360);
  const initial = (name.match(/[A-Za-z0-9ÄÖÜäöü]/) || ['?'])[0].toUpperCase();
  el.innerHTML = `<span class="initial">${esc(initial)}</span><span class="name">${esc(name)}</span>`;
  return el;
}

/** Lädt die erste erreichbare URL aus der Liste; ohne Treffer bleibt die Kachel sichtbar. */
function loadArt(img, urls, onFail) {
  let i = 0;
  const next = () => {
    if (i >= urls.length) { img.remove(); onFail && onFail(); return; }
    img.src = urls[i++];
  };
  img.onerror = next;
  img.onload = () => {
    if (img.naturalWidth < 40) return next(); // leere Platzhalterbilder überspringen
    img.classList.add('loaded');
  };
  next();
}

function artBox(g, urls, cls) {
  const box = document.createElement('div');
  box.className = cls;
  box.appendChild(tileFor(g.name));
  if (urls.length) {
    const img = document.createElement('img');
    img.alt = '';
    img.decoding = 'async';
    img.loading = 'lazy';
    box.appendChild(img);
    loadArt(img, urls);
  }
  return box;
}

/* ======================================================================= Filter */
function visibleGames() {
  let list = state.games.filter((g) => (state.view === 'hidden' ? g.hidden : !g.hidden));
  if (state.view === 'favorites') list = list.filter((g) => g.favorite);
  if (state.view === 'recent') list = list.filter((g) => g.lastPlayed);
  if (state.view === 'backlog') list = list.filter((g) => !g.lastPlayed && !g.playtime && g.installed !== false);
  if (state.view === 'installed') list = list.filter((g) => g.installed !== false);
  if (state.view === 'notinstalled') list = list.filter((g) => g.installed === false);
  if (state.view.startsWith('col:')) list = list.filter((g) => (g.collections || []).includes(state.view.slice(4)));
  if (SOURCES[state.view]) list = list.filter((g) => g.source === state.view);
  const q = norm(state.query);
  if (q) list = list.filter((g) => norm(g.name).includes(q) || norm(SOURCES[g.source]?.label).startsWith(q));
  const sort = state.view === 'recent' ? 'recent' : state.sort;
  const inst = (g) => (g.installed === false ? 1 : 0);
  const cmp = {
    recent: (a, b) => (b.lastPlayed || 0) - (a.lastPlayed || 0) || byName(a, b),
    playtime: (a, b) => (b.playtime || 0) - (a.playtime || 0) || byName(a, b),
    size: (a, b) => (b.size || 0) - (a.size || 0) || byName(a, b),
    added: (a, b) => (b.added || 0) - (a.added || 0) || byName(a, b),
  }[sort] || byName;
  return list.sort((a, b) => inst(a) - inst(b) || cmp(a, b)); // Installierte zuerst
}

/* ======================================================================= Rendering */
const VIEW_TITLES = { all: 'Alle Spiele', favorites: 'Favoriten', recent: 'Zuletzt gespielt', backlog: 'Noch nicht gespielt', hidden: 'Ausgeblendet' };

function renderNav() {
  const vis = state.games.filter((g) => !g.hidden);
  const item = (id, label, lead, n) => `
    <button class="nav-item ${state.view === id ? 'on' : ''}" data-view="${id}" title="${esc(label)}">
      ${lead}<span class="label">${esc(label)}</span><span class="n">${n}</span>
    </button>`;
  const libViews = ['all', 'installed', 'notinstalled', 'favorites', 'recent', 'backlog', 'hidden', ...Object.keys(SOURCES)];
  const libItem = item('all', 'Bibliothek', icon('grid'), vis.filter((g) => g.installed !== false).length || vis.length).replace('nav-item ', `nav-item ${libViews.includes(state.view) ? 'on' : ''} `);
  const hits = wish.items.filter((w) => w.hit).length;
  let html = `<div class="nav-group">
    ${item('home', 'Start', icon('home'), '')}
    ${libItem}
    ${item('shop', 'Preisvergleich', icon('tag'), '')}
    ${item('wishlist', 'Wunschliste', icon('heart'), hits ? `<span class="hit-badge">${hits}</span>` : (wish.keys.size || ''))}
  </div>`;
  html += `<div class="nav-group"><div class="nav-label nav-label-row">Sammlungen<button class="mini-add" data-new-col title="Neue Sammlung">${icon('plus')}</button></div>
    ${collections.map((c) => item('col:' + c.id, c.name, icon('folder'), c.count)).join('')}
  </div>`;
  const plugItems = (plug.data?.installed || []).filter((p) => p.enabled && p.loaded)
    .map((p) => item('plugin:' + p.id, p.name, icon(p.icon || 'plug'), plug.running.length && p.id === 'fancontrol' ? '<span class="live-dot" title="Spiel läuft"></span>' : '')).join('');
  html += `<div class="nav-group"><div class="nav-label nav-label-row">Erweiterungen<button class="mini-add ${state.view === 'plugins' ? 'on' : ''}" data-view="plugins" title="Plugins verwalten">${icon('gear')}</button></div>
    ${plugItems || item('plugins', 'Plugins', icon('plug'), '<span class="new-badge">Neu</span>')}</div>`;
  $('#nav').innerHTML = html;
  movePill();
}

function renderLibFilters(col) {
  const box = $('#lib-filters');
  if (col || state.query) { box.hidden = true; return; }
  box.hidden = false;
  const vis = state.games.filter((g) => !g.hidden);
  const chip = (id, label, n, lead = '') => n || id === 'all' ? `<button class="lf ${state.view === id ? 'on' : ''}" data-view="${id}">${lead}${esc(label)}<span>${n}</span></button>` : '';
  const stores = Object.entries(SOURCES).map(([id, s]) => [id, s, vis.filter((g) => g.source === id).length]).filter(([, , n]) => n > 0);
  const hidden = state.games.filter((g) => g.hidden).length;
  box.innerHTML = `<div class="lf-group">
      ${chip('all', 'Alle', vis.length)}${vis.some((g) => g.installed === false) ? chip('installed', 'Installiert', vis.filter((g) => g.installed !== false).length) + chip('notinstalled', 'Nicht installiert', vis.filter((g) => g.installed === false).length, icon('download')) : ''}${chip('favorites', 'Favoriten', vis.filter((g) => g.favorite).length)}
      ${chip('recent', 'Zuletzt gespielt', vis.filter((g) => g.lastPlayed).length)}${chip('backlog', 'Noch nicht gespielt', vis.filter((g) => !g.lastPlayed && !g.playtime).length)}
    </div>
    ${stores.length > 1 ? `<span class="lf-sep"></span><div class="lf-group">${stores.map(([id, s, n]) => chip(id, s.label, n, `<i class="dot" style="--c:${s.color}"></i>`)).join('')}</div>` : ''}
    ${hidden ? `<span class="lf-sep"></span>${chip('hidden', 'Ausgeblendet', hidden, icon('eyeOff'))}` : ''}`;
}

function movePill() {
  const pill = $('#nav-pill');
  const on = $('.nav-item.on');
  if (!on) { pill.style.opacity = 0; return; }
  const box = $('#nav-scroll');
  const top = on.getBoundingClientRect().top - box.getBoundingClientRect().top + box.scrollTop;
  pill.style.opacity = 1;
  pill.style.height = on.offsetHeight + 'px';
  pill.style.transform = `translateY(${top}px)`;
}

function cardEl(g) {
  const src = SOURCES[g.source] || SOURCES.manual;
  const el = document.createElement('button');
  el.className = 'card' + (g.installed === false ? ' uninstalled' : '');
  el.dataset.id = g.id;
  const art = artBox(g, g.cover, 'art');
  if (g.favorite) art.insertAdjacentHTML('beforeend', `<span class="fav-mark">${icon('star')}</span>`);
  if (g.installed === false) art.insertAdjacentHTML('beforeend', `<span class="ni-badge">${icon('download')}Nicht installiert</span>`);
  art.insertAdjacentHTML('beforeend', g.installed === false
    ? `<span class="fab" data-play="${esc(g.id)}" title="Installieren">${icon('download')}</span>`
    : `<span class="fab" data-play="${esc(g.id)}" title="Spielen">${icon('play')}</span>`);
  el.appendChild(art);
  if (g.appid) el.dataset.app = g.appid;
  const pt = fmtHours(g.playtime);
  if (g.appid && perfCache[g.appid]) art.insertAdjacentHTML('beforeend', perfPill(perfCache[g.appid]));
  el.insertAdjacentHTML('beforeend', `<div class="meta"><span class="t">${esc(g.name)}</span><span class="s" style="--c:${src.color}">${esc(src.label)}${pt ? `<span class="pt">${pt}</span>` : ''}</span></div>`);
  return el;
}

function rowEl(g) {
  const src = SOURCES[g.source] || SOURCES.manual;
  const el = document.createElement('button');
  el.className = 'lrow' + (g.installed === false ? ' uninstalled' : '');
  el.dataset.id = g.id;
  if (g.appid) el.dataset.app = g.appid;
  const thumb = document.createElement('div');
  thumb.className = 'lthumb';
  thumb.appendChild(tileFor(g.name));
  const urls = g.cover.length ? g.cover : g.hero;
  if (urls.length) { const i = document.createElement('img'); i.alt = ''; i.loading = 'lazy'; thumb.appendChild(i); loadArt(i, urls); }
  el.appendChild(thumb);
  el.insertAdjacentHTML('beforeend', `
    <span class="lname">${g.favorite ? `<span class="lfav">${icon('star')}</span>` : ''}${esc(g.name)}</span>
    <span class="lsrc" style="--c:${src.color}">${esc(src.label)}</span>
    <span class="lcol">${g.playtime ? fmtHours(g.playtime) : '–'}</span>
    <span class="lcol">${g.lastPlayed ? esc(timeAgo(g.lastPlayed)) : '–'}</span>
    <span class="lcol">${g.size ? fmtSize(g.size) : '–'}</span>
    <span class="lperf">${g.appid && perfCache[g.appid] ? perfPill(perfCache[g.appid]) : ''}</span>
    <span class="lplay" data-play="${esc(g.id)}" title="${g.installed === false ? 'Installieren' : 'Spielen'}">${icon(g.installed === false ? 'download' : 'play')}</span>`);
  return el;
}

function wideEl(g) {
  const el = document.createElement('button');
  el.className = 'wide';
  el.dataset.id = g.id;
  el.appendChild(tileFor(g.name));
  const urls = g.hero.length ? g.hero : g.cover;
  if (urls.length) {
    const img = document.createElement('img');
    img.alt = '';
    el.appendChild(img);
    loadArt(img, urls);
  }
  el.insertAdjacentHTML('beforeend', `
    <div class="wide-info"><b>${esc(g.name)}</b><span>${esc(timeAgo(g.lastPlayed))}</span></div>
    <span class="fab" data-play="${esc(g.id)}" title="Spielen">${icon('play')}</span>`);
  return el;
}

const VIEWS_SECTIONS = ['home', 'library', 'shop', 'wishlist', 'plugins'];

function render() {
  renderNav();
  const isPlug = state.view === 'plugins' || state.view.startsWith('plugin:');
  const section = state.view === 'home' ? 'home' : state.view === 'shop' ? 'shop' : state.view === 'wishlist' ? 'wishlist' : isPlug ? 'plugins' : 'library';
  VIEWS_SECTIONS.forEach((id) => { $('#' + id).hidden = id !== section; });
  $('.topbar .search').style.visibility = ['shop', 'wishlist', 'plugins'].includes(section) ? 'hidden' : '';
  if (!isPlug) stopPluginPoll();
  if (section === 'plugins') { renderPlugins(); return; }
  if (section === 'home') { renderHome(); return; }
  if (section === 'shop') { renderShop(); return; }
  if (section === 'wishlist') { renderWishlist(); return; }
  const list = visibleGames();

  const col = state.view.startsWith('col:') ? collections.find((c) => 'col:' + c.id === state.view) : null;
  if (state.view.startsWith('col:') && !col) { state.view = 'all'; return render(); }
  $('#grid-title').textContent = state.query ? `Ergebnisse für „${state.query}“` : col ? col.name : 'Bibliothek';
  $('#col-tools').hidden = !col || !!state.query;
  renderLibFilters(col);
  const total = list.reduce((a, g) => a + (g.playtime || 0), 0);
  $('#grid-count').textContent = list.length ? `${list.length} ${list.length === 1 ? 'Spiel' : 'Spiele'}${total >= 60 ? ` · ${fmtHours(total)} gespielt` : ''}` : '';
  $('#lib-sort').closest('.select').hidden = state.view === 'recent';
  $('#lib-sort').value = state.sort;
  const layout = loadPref('layout', 'grid');
  $('#grid').classList.toggle('as-list', layout === 'list');
  document.querySelectorAll('#view-seg [data-layout]').forEach((b) => b.classList.toggle('on', b.dataset.layout === layout));
  $('.size-ctl').hidden = layout === 'list';
  fillGrid($('#grid'), list.map(layout === 'list' ? rowEl : cardEl));
  if (layout === 'list' && list.length) {
    const sortOn = (k) => (state.sort === k ? 'on' : '');
    $('#grid').insertAdjacentHTML('afterbegin', `<div class="lhead"><span></span>
      <button data-hsort="name" class="${sortOn('name')}">Name</button><span>Store</span>
      <button data-hsort="playtime" class="${sortOn('playtime')}">Spielzeit</button>
      <button data-hsort="recent" class="${sortOn('recent')}">Zuletzt</button>
      <button data-hsort="size" class="hide-sm ${sortOn('size')}">Größe</button><span class="hide-sm">PC</span><span></span></div>`);
  }
  observePerf($('#grid'));

  const empty = $('#empty');
  empty.hidden = list.length > 0;
  empty.querySelector('.btn-primary')?.remove();
  if (!list.length) {
    if (state.query) {
      $('#empty-title').textContent = 'Nicht in deiner Bibliothek';
      $('#empty-text').textContent = `„${state.query}“ hast du noch nicht. Soll Lumen es im Preisvergleich suchen?`;
      const btn = document.createElement('button');
      btn.className = 'btn-primary';
      btn.textContent = `„${state.query}“ im Preisvergleich suchen`;
      btn.onclick = () => { const q = state.query; $('#search').value = ''; state.query = ''; goShop(q); };
      empty.appendChild(btn);
    }
    else if (!state.games.length) { $('#empty-title').textContent = 'Noch keine Spiele gefunden'; $('#empty-text').textContent = 'Lumen sucht automatisch nach Steam-, Epic-, GOG- und Ubisoft-Spielen. Über „Spiel hinzufügen“ kannst du jede beliebige .exe ergänzen.'; }
    else if (col) { $('#empty-title').textContent = 'Die Sammlung ist noch leer'; $('#empty-text').textContent = 'Rechtsklick auf ein Spiel → „Zu Sammlung“ – oder im ⋯-Menü der Detailansicht.'; }
    else if (state.view === 'favorites') { $('#empty-title').textContent = 'Noch keine Favoriten'; $('#empty-text').textContent = 'Öffne ein Spiel und tippe auf den Stern, damit es hier landet.'; }
    else { $('#empty-title').textContent = 'Hier ist noch nichts'; $('#empty-text').textContent = 'Starte ein Spiel, dann taucht es hier auf.'; }
  }
}

/* ======================================================================= Startseite */
function barsHtml(rows, max) {
  return rows.map(([label, value, color, sub]) => `
    <div class="bar-row"><span class="bl">${esc(label)}</span>
      <span class="bt"><span class="bf" style="--w:${Math.max(2, (value / max) * 100).toFixed(1)}%;--c:${color || 'var(--accent)'}"></span></span>
      <span class="bv">${esc(sub)}</span></div>`).join('');
}

function renderStats(vis) {
  const total = vis.reduce((a, g) => a + (g.playtime || 0), 0);
  $('#home-stats-block').hidden = total < 60;
  if (total < 60) return;
  const byStore = {};
  vis.forEach((g) => { byStore[g.source] = (byStore[g.source] || 0) + (g.playtime || 0); });
  const stores = Object.entries(byStore).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]);
  $('#stats-stores').innerHTML = barsHtml(stores.map(([k, v]) => [(SOURCES[k] || SOURCES.manual).label, v, (SOURCES[k] || SOURCES.manual).color, fmtHours(v)]), stores[0][1]);
  const top = vis.filter((g) => g.playtime).sort((a, b) => b.playtime - a.playtime).slice(0, 5);
  $('#stats-top').innerHTML = barsHtml(top.map((g) => [g.name, g.playtime, null, fmtHours(g.playtime)]), top[0].playtime);
  const played = vis.filter((g) => g.playtime || g.lastPlayed).length;
  const size = vis.reduce((a, g) => a + (g.size || 0), 0);
  const fav = top[0];
  $('#stats-lib').innerHTML = `
    <div><b>${Math.round((played / Math.max(1, vis.length)) * 100)} %</b><span>der Spiele angespielt</span></div>
    <div><b>${vis.length - played}</b><span>noch nie gestartet</span></div>
    <div><b>${size ? fmtSize(size) : '–'}</b><span>auf der Platte</span></div>
    <div><b>${fav ? esc(fav.name) : '–'}</b><span>dein Lieblingsspiel</span></div>`;
  $('#stats-sub').textContent = `${fmtHours(total)} insgesamt · ≈ ${Math.round(total / 60 / 24)} Tage`;
}

function greeting() {
  const h = new Date().getHours();
  return h < 5 ? 'Gute Nacht' : h < 11 ? 'Guten Morgen' : h < 18 ? 'Guten Tag' : 'Guten Abend';
}

function renderHome() {
  const vis = state.games.filter((g) => !g.hidden);
  const total = vis.reduce((a, g) => a + (g.playtime || 0), 0);
  const hits = wish.items.filter((w) => w.hit).length;
  $('#home-greet').textContent = greeting();
  const installed = vis.filter((g) => g.installed !== false);
  const notInst = vis.filter((g) => g.installed === false);
  const recentOne = installed.filter((g) => g.lastPlayed).sort((a, b) => b.lastPlayed - a.lastPlayed)[0];
  const freeNow = (shop.free?.results || []).filter((r) => (r.free || {}).status === 'now' && !ownedSet().has(norm(r.title)));
  $('#home-title').textContent = recentOne ? `Weiter mit ${recentOne.name}?` : freeNow.length ? `${freeNow.length} ${freeNow.length === 1 ? 'Spiel' : 'Spiele'} gerade gratis` : 'Was spielst du heute?';
  $('#home-stats').innerHTML = `
    <div class="stat"><b>${installed.length}</b><span>${notInst.length ? `installiert · ${vis.length} gesamt` : 'Spiele'}</span></div>
    <div class="stat"><b>${total ? fmtHours(total) : '–'}</b><span>Spielzeit gesamt</span></div>
    <div class="stat ${freeNow.length ? 'hit' : ''}"><b>${freeNow.length}</b><span>Gerade gratis</span></div>
    <div class="stat ${hits ? 'hit' : ''}"><b>${hits}</b><span>Wunschpreise erreicht</span></div>`;
  renderHomeConnect();

  const recent = installed.filter((g) => g.lastPlayed).sort((a, b) => b.lastPlayed - a.lastPlayed).slice(0, 4);
  $('#home-continue').hidden = !recent.length;
  if (recent.length) fillGrid($('#continue-row'), recent.map(wideEl));

  const deals = wish.items.filter((w) => w.hit || (w.best && w.best.cut > 0)).sort((a, b) => (b.hit - a.hit) || (b.best?.cut || 0) - (a.best?.cut || 0)).slice(0, 4);
  $('#home-wish').hidden = !deals.length;
  if (deals.length) fillGrid($('#home-wish-row'), deals.map((w) => {
    const card = dealCard({ key: w.key, title: w.title, images: w.images, best: w.best, rating: null, shops: [w.best?.shop].filter(Boolean), kinds: w.kinds }, false);
    if (w.hit) card.querySelector('.deal-img').insertAdjacentHTML('beforeend', '<span class="free-badge">Wunschpreis erreicht</span>');
    card.dataset.wishkey = w.key;
    return card;
  }));

  const ownedPick = notInst.slice().sort((a, b) => (b.playtime || 0) - (a.playtime || 0) || byName(a, b)).slice(0, 6);
  $('#home-owned').hidden = !ownedPick.length;
  if (ownedPick.length) { $('#home-owned-sub').textContent = `${notInst.length} gekauft, nicht installiert`; fillGrid($('#home-owned-row'), ownedPick.map(cardEl)); }

  const top = vis.filter((g) => g.playtime > 0).sort((a, b) => b.playtime - a.playtime).slice(0, 6);
  $('#home-top').hidden = top.length < 2;
  if (top.length >= 2) { fillGrid($('#home-top-row'), top.map(cardEl)); observePerf($('#home-top-row')); }

  renderStats(vis);

  const free = shop.free?.results || [];
  $('#home-free').hidden = !free.length;
  if (free.length) fillGrid($('#home-free-row'), free.slice().sort((a, b) => ((a.free || {}).status === 'now' ? 0 : 1) - ((b.free || {}).status === 'now' ? 0 : 1)).slice(0, 8).map((r) => dealCard(r, ownedSet().has(norm(r.title)))));
  else if (!shop.freeRequested) {
    shop.freeRequested = true;
    api('deals_free').then((res) => { if (res && res.ok) { shop.free = res; if (state.view === 'home') { animateNext = false; renderHome(); } } }).catch(() => {});
  }
}

let ownedInfo = null;
function renderHomeConnect() {
  const box = $('#home-connect');
  if (!ownedInfo) { api('owned_status').then((r) => { ownedInfo = r || {}; if (state.view === 'home') renderHomeConnect(); }).catch(() => {}); box.hidden = true; return; }
  box.hidden = !!ownedInfo.profile || (ownedInfo.count || 0) > 0 || loadPref('hideConnect', false);
}

async function connectSteam(profile, key, statusEl) {
  if (statusEl) statusEl.innerHTML = '<span class="spinner sm"></span>Lade deine Spiele …';
  const r = await api('owned_connect', profile, key).catch((e) => ({ ok: false, error: String(e) }));
  ownedInfo = r;
  if (!r.ok) {
    if (statusEl) statusEl.innerHTML = `<span class="bad">${esc(r.error || 'Fehler')}</span>`;
    else toast(r.error || 'Fehler', 'alert', true);
    return r;
  }
  const n = r.count || 0;
  const via = { api: 'über deinen API-Schlüssel', profil: 'über dein Profil', client: 'aus deinem Steam-Client' }[r.steam?.via] || '';
  const msg = `${r.steam?.name ? esc(r.steam.name) + ': ' : ''}${r.steam?.count ?? 0} Steam-Spiele ${via}${n ? ` – ${n} nicht installiert` : ''}`;
  if (statusEl) statusEl.innerHTML = `<span class="ok">${msg}</span>`;
  toast(msg.replace(/<[^>]+>/g, ''), 'steam');
  await load();
  return r;
}

function renderAccounts() {
  const st = ownedInfo || {};
  $('#acc-profile').value = st.profile || '';
  $('#acc-key').value = '';
  $('#acc-key').placeholder = st.hasKey ? '•••••••• (gespeichert – leer lassen zum Behalten)' : 'Schlüssel einfügen';
  const s = st.steam || {};
  const via = { api: 'über deinen API-Schlüssel', profil: 'über dein Profil', client: 'aus dem Steam-Client auf diesem PC' }[s.via] || '';
  $('#acc-status').innerHTML = s.ok ? `<span class="ok">${esc(s.name || 'Steam')}: ${s.count} Spiele ${via}</span>`
    : s.error ? `<span class="bad">${esc(s.error)}</span>` : '';
  $('#acc-epic').textContent = st.epic?.count ? `Epic Games: ${st.epic.count} Spiele aus dem Epic-Launcher erkannt.` : '';
}

function renderSkeleton() {
  $('#grid').innerHTML = Array.from({ length: 14 }, () => '<div class="card skeleton"><div class="art"></div><div class="meta"><span class="t"></span></div></div>').join('');
}

/* ======================================================================= Detailansicht */
function openDetail(g) {
  if (!state.detail) state.returnFocus = document.activeElement;
  const same = state.detail === g.id && !$('#detail').hidden;
  state.detail = g.id;
  if (!same) state.dInfo = { ach: null, hltb: null };
  const d = $('#detail');
  const src = SOURCES[g.source] || SOURCES.manual;

  const bg = $('.detail-bg');
  bg.innerHTML = '<img id="d-hero" alt="">';
  const hero = $('#d-hero');
  bg.classList.toggle('blur', !g.hero.length || g.custom);
  bg.prepend(tileFor(g.name));
  if (g.hero.length || g.cover.length) loadArt(hero, g.hero.length ? g.hero : g.cover);

  $('#d-cover').replaceChildren(artBox(g, g.cover, 'detail-cover-inner'));

  const badge = $('#d-source');
  badge.textContent = src.label;
  badge.style.setProperty('--c', src.color);
  $('#d-title').textContent = g.name;
  updateDetailMeta(g);
  const extra = $('#d-extra');
  const side = $('#d-side');
  extra.innerHTML = '';
  side.innerHTML = '';
  loadDetailInfo(g);
  if (g.appid) {
    side.insertAdjacentHTML('beforeend', '<div class="perf-panel loading compact" id="d-perf"><div class="spinner"></div>Prüfe Leistung auf deinem PC …</div>');
    api('perf_detail', g.appid).then((r) => {
      if (state.detail !== g.id) return;
      const ratings = [r.rating, r.metacritic ? { pct: r.metacritic, source: 'Metacritic', count: 0 } : null].filter(Boolean);
      extra.insertAdjacentHTML('afterbegin', `<div class="d-about">${r.description ? `<p class="detail-desc">${esc(r.description)}</p>` : ''}<div class="ratings">${ratingsBlock(ratings)}</div>${galleryHtml(r.screenshots)}</div>`);
      const slot = $('#d-perf');
      if (slot) { if (r.perf) slot.outerHTML = `<div id="d-perf">${perfPanel(r.perf, r.system)}</div>`; else slot.remove(); }
      hydrateIcons(extra); hydrateIcons(side);
      bindGallery(extra, r.screenshots || []);
      api('news', g.appid).then((items) => {
        if (state.detail !== g.id || !items || !items.length) return;
        extra.insertAdjacentHTML('beforeend', `<div class="news-box"><div class="nb-head">${icon('globe')}Neuigkeiten</div>${items.slice(0, 3).map((n) => `
          <button class="news-item" data-url="${esc(n.url)}"><b>${esc(n.title)}</b><span>${esc(new Date(n.date * 1000).toLocaleDateString('de-DE', { day: 'numeric', month: 'short', year: 'numeric' }))}${n.text ? ' · ' + esc(n.text) : ''}</span></button>`).join('')}</div>`);
        hydrateIcons(extra);
      }).catch(() => {});
      if (r.perf) perfCache[g.appid] = { level: r.perf.level, title: r.perf.title };
    }).catch(() => { const slot = $('#d-perf'); if (slot) slot.remove(); });
  }
  showEl(d);
  if (!same) d.scrollTop = 0;
  $('#d-play').innerHTML = g.installed === false ? `${icon('download')}Installieren` : `${icon('play')}Spielen`;
  $('#d-play').focus({ preventScroll: true });
}

/* Erfolge + Spieldauer laden (beides darf fehlen – dann bleibt der Bereich einfach weg) */
function loadDetailInfo(g) {
  const info = state.dInfo;
  const done = (key) => (r) => {
    if (state.detail !== g.id) return;
    info[key] = r && r.ok ? r : false;
    renderDetailInfo(g);
  };
  if (info.ach === null) {
    if (g.source === 'steam' && g.appid) { info.ach = 'loading'; api('achievements', g.id).then(done('ach')).catch(() => done('ach')(null)); }
    else info.ach = false;
  }
  if (info.hltb === null) { info.hltb = 'loading'; api('hltb', g.id).then(done('hltb')).catch(() => done('hltb')(null)); }
  renderDetailInfo(g);
}

const fmtH = (h) => (h >= 10 ? Math.round(h) : String(h).replace('.', ',')) + ' Std.';
const fmtDay = (ts) => new Date(ts * 1000).toLocaleDateString('de-DE', { day: 'numeric', month: 'short', year: 'numeric' });

function statTile(ico, label, value, sub = '', bar = null, cls = '') {
  return `<div class="d-stat ${cls}">
    <div class="ds-head">${icon(ico)}${esc(label)}</div>
    <b>${value}</b>
    ${bar !== null ? `<div class="ds-bar"><i style="--w:${Math.max(2, Math.min(100, bar))}%"></i></div>` : ''}
    <span>${sub}</span></div>`;
}

function renderDetailInfo(g) {
  const { ach, hltb } = state.dInfo || {};
  const played = g.playtime || 0;
  const tiles = [];
  tiles.push(statTile('gamepad', 'Spielzeit', played ? esc(fmtHours(played)) : '–',
    g.playCount ? `${g.playCount}× über Lumen gestartet` : !played ? 'Noch nicht gespielt' : g.source === 'manual' ? 'von Lumen gemessen' : 'laut ' + esc((SOURCES[g.source] || SOURCES.manual).label)));
  tiles.push(statTile('clock', 'Zuletzt gespielt', g.lastPlayed ? esc(timeAgo(g.lastPlayed)) : '–',
    g.lastPlayed ? esc(new Date(g.lastPlayed * 1000).toLocaleString('de-DE', { weekday: 'long', day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' })) + ' Uhr' : played ? 'Datum unbekannt' : 'Noch nie gestartet'));
  if (ach === 'loading') tiles.push(statTile('trophy', 'Erfolge', '<i class="ds-skel"></i>', 'Lade …', null, 'loading'));
  else if (ach && ach.achieved !== null) tiles.push(statTile('trophy', 'Erfolge', `${ach.achieved}<small> / ${ach.total}</small>`, ach.achieved === ach.total ? 'Alle geschafft! 🏆' : `${ach.pct} % freigeschaltet`, ach.pct, 'trophy'));
  else if (ach) tiles.push(statTile('trophy', 'Erfolge', `${ach.total}`, 'Fortschritt nicht sichtbar'));
  if (hltb === 'loading') tiles.push(statTile('hourglass', 'Spieldauer', '<i class="ds-skel"></i>', 'Frage HowLongToBeat …', null, 'loading'));
  else if (hltb) {
    const main = hltb.main || hltb.plus || hltb.complete;
    const pct = main ? Math.round(played / 60 / main * 100) : 0;
    const left = main ? main - played / 60 : 0;
    const sub = !played ? `Hauptstory laut HowLongToBeat` : left > 0.5 ? `noch ca. ${fmtH(Math.round(left * 10) / 10)} bis zum Story-Ende` : 'Story-Zeit erreicht ✓';
    tiles.push(statTile('hourglass', 'Spieldauer', main ? fmtH(main) : '–', sub, played ? pct : null, 'hltb'));
  }
  const box = $('#d-stats');
  box.innerHTML = tiles.join('');
  box.style.setProperty('--n', tiles.length);

  // Erfolge-Bereich (Hauptspalte)
  let sec = $('#d-ach');
  if (ach && ach !== 'loading' && (ach.recent.length || ach.next.length || ach.hint)) {
    if (!sec) { sec = document.createElement('section'); sec.id = 'd-ach'; sec.className = 'd-card d-ach'; const about = $('#d-extra .d-about'); about ? about.after(sec) : $('#d-extra').prepend(sec); }
    sec.innerHTML = achievementsHtml(ach);
  } else if (sec) sec.remove();

  // Spieldauer-Karte (Seitenspalte)
  let card = $('#d-hltb');
  if (hltb && hltb !== 'loading') {
    if (!card) { card = document.createElement('section'); card.id = 'd-hltb'; card.className = 'd-card d-hltb'; $('#d-side').prepend(card); }
    card.innerHTML = hltbHtml(hltb, played / 60);
  } else if (card) card.remove();
  hydrateIcons($('#detail'));
}

function achIcon(a) {
  return `<span class="ach-ico${a.unlocked ? '' : ' locked'}">${a.icon ? `<img src="${esc(a.icon)}" alt="" loading="lazy" onerror="this.remove()">` : ''}${icon(a.unlocked ? 'trophy' : 'lock')}</span>`;
}
const rarity = (p) => p === null || p === undefined ? '' : p < 5 ? 'ultra' : p < 15 ? 'rare' : p < 40 ? 'uncommon' : '';
function achRow(a, showTime) {
  const r = rarity(a.pct);
  return `<div class="ach-row" title="${esc(a.desc)}">${achIcon(a)}<div class="ach-txt"><b>${esc(a.name)}</b><span>${esc(a.desc || (a.unlocked ? '' : 'Geheimer Erfolg'))}</span></div>
    <div class="ach-meta">${a.pct !== null && a.pct !== undefined ? `<em class="${r}">${String(a.pct).replace('.', ',')} %</em>` : ''}${showTime && a.time ? `<small>${esc(fmtDay(a.time))}</small>` : ''}</div></div>`;
}

function achievementsHtml(a) {
  const head = `<div class="d-card-head">${icon('trophy')}<h3>Erfolge</h3>${a.achieved !== null ? `<span class="d-count">${a.achieved} von ${a.total}</span>` : ''}</div>`;
  if (a.hint) return `${head}<p class="d-hint">${esc(a.hint)}</p>`;
  const bar = `<div class="ach-progress"><i style="--w:${Math.max(1, a.pct)}%"></i></div>`;
  const rare = a.rarest && a.rarest.pct !== null && a.rarest.pct < 20 ? `<div class="ach-rare">${achIcon(a.rarest)}<div><small>Dein seltenster Erfolg</small><b>${esc(a.rarest.name)}</b><span>Nur ${String(a.rarest.pct).replace('.', ',')} % aller Spieler haben ihn</span></div></div>` : '';
  const recent = a.recent.length ? `<div class="ach-col"><h4>Zuletzt freigeschaltet</h4>${a.recent.slice(0, 4).map((x) => achRow(x, true)).join('')}</div>` : '';
  const next = a.next.length ? `<div class="ach-col"><h4>Als Nächstes</h4>${a.next.slice(0, 4).map((x) => achRow(x, false)).join('')}</div>` : '';
  const note = a.source === 'client' ? '<p class="d-hint">Auszug aus deinem Steam-Client. Für die komplette Liste mach unter Steam → Profil → Privatsphäre die Spieldetails öffentlich.</p>' : '';
  return `${head}${bar}${rare}<div class="ach-cols">${recent}${next}</div>${note}`;
}

function hltbHtml(h, playedH) {
  const rows = [['Hauptstory', h.main], ['Story + Extras', h.plus], ['Alles (100 %)', h.complete]].filter((r) => r[1]);
  const max = Math.max(...rows.map((r) => r[1]), playedH);
  const you = playedH > 0 ? `<i class="hl-you" style="--x:${Math.min(100, playedH / max * 100)}%" data-l="Du: ${esc(fmtH(Math.round(playedH * 10) / 10))}"></i>` : '';
  return `<div class="d-card-head">${icon('hourglass')}<h3>Wie lange dauert es?</h3></div>
    <div class="hl-rows">${rows.map(([l, v], i) => `<div class="hl-row"><span>${l}</span><div class="hl-bar"><i style="--w:${v / max * 100}%;--d:${i * 0.08}s"></i>${i === 0 ? you : ''}</div><b>${fmtH(v)}</b></div>`).join('')}</div>
    <button class="d-link" data-url="${esc(h.url)}">Quelle: HowLongToBeat ${icon('external')}</button>`;
}

function updateDetailMeta(g) {
  $('#d-meta').innerHTML = `
    ${g.size ? `<span>${icon('download')}${fmtSize(g.size)}</span>` : ''}
    ${g.launchArgs ? `<span title="Startoptionen">${icon('code')}${esc(g.launchArgs)}</span>` : ''}
    ${g.installDir ? `<span title="${esc(g.installDir)}">${icon('folder')}${esc(g.installDir.length > 46 ? '…' + g.installDir.slice(-45) : g.installDir)}</span>` : ''}
    ${g.installed === false ? `<span>${icon('download')}Nicht installiert</span>` : ''}`;
  $('#d-fav').classList.toggle('on', g.favorite);
  if (state.dInfo && $('#d-stats')) renderDetailInfo(g);
}

function closeDetail() {
  if ($('#d-title').isContentEditable) finishRename(false);
  hideAnimated($('#detail'));
  state.detail = null;
  closeMenu();
  const back = state.returnFocus;
  state.returnFocus = null;
  if (back && back.isConnected && back !== document.body) back.focus({ preventScroll: true });
}

/* ======================================================================= Aktionen */
async function launch(id) {
  const g = findGame(id);
  if (!g) return;
  const installing = g.installed === false;
  toast(installing ? `${g.name}: Installation wird in ${SOURCES[g.source]?.label || 'dem Store'} geöffnet …` : `${g.name} wird gestartet …`, installing ? 'download' : 'play');
  const r = await api('launch', id);
  if (!r || !r.ok) { toast(`Start fehlgeschlagen: ${r?.error || 'Unbekannter Fehler'}`, 'alert', true); return; }
  if (r.install) return;
  g.lastPlayed = r.lastPlayed;
  g.playCount = r.playCount;
  render();
  if (state.detail === id) updateDetailMeta(g);
}

async function toggleFavorite(id) {
  const g = findGame(id);
  g.favorite = await api('toggle_favorite', id);
  render();
  if (state.detail === id) updateDetailMeta(g);
}

function startRename() {
  const t = $('#d-title');
  t.contentEditable = 'true';
  t.focus();
  document.getSelection().selectAllChildren(t);
}

async function finishRename(save = true) {
  const t = $('#d-title');
  t.contentEditable = 'false';
  const g = findGame(state.detail);
  if (!g) return;
  const name = t.textContent.trim();
  if (!save || !name || name === g.name) { t.textContent = g.name; return; }
  replaceGame(await api('rename_game', g.id, name));
  render();
  toast('Umbenannt', 'edit');
}

async function editLaunchArgs(g) {
  const cur = findGame(g.id)?.launchArgs || '';
  $('#prompt-input').placeholder = 'z. B. -dx11 -fullscreen';
  const val = await askName(`Startoptionen für ${g.name}`, cur, 'Speichern');
  $('#prompt-input').placeholder = '';
  if (val === null || val === cur) return;  // abgebrochen oder unverändert
  const saved = await api('set_launch_args', g.id, val);
  const x = findGame(g.id); if (x) x.launchArgs = saved;
  toast(saved ? `Startoptionen gespeichert: ${saved}` : 'Startoptionen entfernt', 'code');
  if (state.detail === g.id) updateDetailMeta(x);
}

async function changeCover(id) {
  const g = await api('set_cover', id);
  if (!g) return;
  replaceGame(g); render();
  if (state.detail === id) openDetail(g);
}

async function refindArt(id) {
  await api('refind_art', id);
  toast('Suche nach Cover … das kann einen Moment dauern', 'image');
}

async function resetCover(id) {
  const g = await api('reset_cover', id);
  replaceGame(g); render();
  if (state.detail === id) openDetail(g);
}

async function hideGame(id, hidden) {
  const g = findGame(id);
  g.hidden = await api('set_hidden', id, hidden);
  if (state.detail === id) closeDetail();
  render();
  toast(hidden ? `${g.name} ausgeblendet` : `${g.name} wieder sichtbar`, hidden ? 'eyeOff' : 'eye');
}

async function removeGame(id) {
  const g = findGame(id);
  await api('remove_game', id);
  state.games = state.games.filter((x) => x.id !== id);
  if (state.detail === id) closeDetail();
  render();
  toast(`${g.name} entfernt`, 'trash');
}

async function addGame() {
  const g = await api('add_game');
  if (!g) return;
  replaceGame(g); render();
  toast(`${g.name} hinzugefügt`, 'plus');
  openDetail(g);
}

async function rescan() {
  const btn = $('#btn-rescan');
  btn.classList.add('spin');
  const res = await api('rescan');
  state.games = res.games;
  btn.classList.remove('spin');
  render();
  toast(`${state.games.length} Spiele gefunden`, 'refresh');
}

async function openFolder(id) {
  const r = await api('open_folder', id);
  if (!r.ok) toast(r.error, 'alert', true);
}

/* ======================================================================= Menü */
function openMenu(g, x, y) {
  const m = $('#menu');
  const items = [
    ['play', 'Spielen', () => launch(g.id)],
    [g.favorite ? 'star' : 'star', g.favorite ? 'Aus Favoriten entfernen' : 'Zu Favoriten', () => toggleFavorite(g.id)],
    '-',
    ['folder2', 'Zu Sammlung …', () => openCollectionMenu(g, x, y), null, true],
    ['tag', 'Preise vergleichen', () => goShop(g.name)],
    ...(g.appid ? [['globe', 'Store-Seite öffnen', () => api('open_url', `https://store.steampowered.com/app/${g.appid}/`)]] : []),
    ['image', 'Cover ändern …', () => changeCover(g.id)],
    ...(g.custom ? [['undo', 'Original-Cover', () => resetCover(g.id)]] : [['refresh', 'Cover neu suchen', () => refindArt(g.id)]]),
    ['edit', 'Umbenennen', () => { if (state.detail !== g.id) openDetail(g); startRename(); }],
    ...(g.argsSupported ? [['code', g.launchArgs ? `Startoptionen: ${g.launchArgs.slice(0, 18)}` : 'Startoptionen …', () => editLaunchArgs(g)]] : []),
    ...(g.installDir ? [['folder', 'Ordner öffnen', () => openFolder(g.id)]] : []),
    '-',
    g.hidden ? ['eye', 'Wieder einblenden', () => hideGame(g.id, false)] : ['eyeOff', 'Ausblenden', () => hideGame(g.id, true)],
    ...(g.manual ? [['trash', 'Aus Lumen entfernen', () => removeGame(g.id), 'danger']] : []),
  ];
  m.innerHTML = '';
  for (const it of items) {
    if (it === '-') { m.insertAdjacentHTML('beforeend', '<hr>'); continue; }
    const [ic, label, fn, cls, keepOpen] = it;
    const b = document.createElement('button');
    if (cls) b.className = cls;
    b.innerHTML = `${icon(ic)}<span>${esc(label)}</span>${keepOpen ? '<span class="sub">›</span>' : ''}`;
    b.onclick = () => { if (!keepOpen) closeMenu(); fn(); };
    m.appendChild(b);
  }
  m.hidden = false;
  const r = m.getBoundingClientRect();
  m.style.left = Math.min(x, innerWidth - r.width - 10) + 'px';
  m.style.top = Math.min(y, innerHeight - r.height - 10) + 'px';
}
function closeMenu() { $('#menu').hidden = true; }

/* ======================================================================= Toasts */
function toast(text, ic = 'play', error = false) {
  const el = document.createElement('div');
  el.className = 'toast' + (error ? ' error' : '');
  el.innerHTML = `${icon(ic)}<span>${esc(text)}</span>`;
  $('#toasts').appendChild(el);
  setTimeout(() => { el.classList.add('out'); setTimeout(() => el.remove(), 300); }, 2600);
}

/* ======================================================================= Events */
function bindEvents() {
  $('#hc-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const v = $('#hc-profile').value.trim();
    if (!v) return;
    const b = $('#hc-form button'); b.disabled = true; b.innerHTML = '<span class="spinner sm"></span>Lade …';
    await connectSteam(v, null, null);
    b.disabled = false; b.textContent = 'Verbinden';
    if (state.view === 'home') renderHome();
  });
  $('#hc-close').onclick = () => { savePref('hideConnect', true); $('#home-connect').hidden = true; };
  $('#acc-connect').onclick = async () => {
    const key = $('#acc-key').value.trim();
    const b = $('#acc-connect'); b.disabled = true;
    await connectSteam($('#acc-profile').value.trim(), key || null, $('#acc-status'));
    b.disabled = false; renderAccounts();
  };
  $('#acc-key-howto').onclick = () => api('open_url', 'https://steamcommunity.com/dev/apikey');
  $('#lib-filters').addEventListener('click', (e) => { const b = e.target.closest('[data-view]'); if (b && b.dataset.view !== state.view) goView(b.dataset.view); });
  $('#nav').addEventListener('click', (e) => {
    if (e.target.closest('[data-new-col]')) { e.stopPropagation(); newCollection(); return; }
    const b = e.target.closest('[data-view]');
    if (!b) return;
    goView(b.dataset.view);
  });

  const onCardClick = (e) => {
    const play = e.target.closest('[data-play]');
    if (play) { e.stopPropagation(); launch(play.dataset.play); return; }
    const c = e.target.closest('[data-id]');
    if (c) openDetail(findGame(c.dataset.id));
  };
  $('#grid').addEventListener('click', onCardClick);
  $('#continue-row').addEventListener('click', onCardClick);
  $('#grid').addEventListener('dblclick', (e) => { const c = e.target.closest('[data-id]'); if (c && !e.target.closest('[data-play]')) { closeDetail(); launch(c.dataset.id); } });
  document.addEventListener('contextmenu', (e) => {
    const c = e.target.closest('[data-id]');
    e.preventDefault();
    if (c) openMenu(findGame(c.dataset.id), e.clientX, e.clientY);
  });
  document.addEventListener('mousedown', (e) => { if (!e.target.closest('#menu')) closeMenu(); });

  $('#grid').addEventListener('click', (e) => {
    const h = e.target.closest('[data-hsort]');
    if (!h) return;
    e.stopPropagation();
    state.sort = h.dataset.hsort; savePref('libSort', state.sort); animateNext = false; render();
  }, true);
  $('#view-seg').addEventListener('click', (e) => {
    const b = e.target.closest('[data-layout]');
    if (!b) return;
    savePref('layout', b.dataset.layout); animateNext = true; render(); animateNext = false;
  });
  $('#lib-sort').onchange = (e) => { state.sort = e.target.value; savePref('libSort', state.sort); animateNext = true; render(); animateNext = false; };
  const size = $('#card-size');
  size.value = loadPref('cardSize', 158);
  const applySize = () => { document.documentElement.style.setProperty('--lib-card', size.value + 'px'); $('#grid').style.setProperty('--card-min', size.value + 'px'); };
  size.oninput = () => { applySize(); savePref('cardSize', +size.value); };
  applySize();
  document.querySelectorAll('[data-goto]').forEach((b) => (b.onclick = () => goView(b.dataset.goto)));
  $('#home-top-row').addEventListener('click', onCardClick);
  $('#home-random').onclick = randomGame;
  $('#col-rename').onclick = async () => {
    const id = state.view.slice(4); const c = collections.find((x) => x.id === id);
    const name = await askName('Sammlung umbenennen', c?.name, 'Speichern');
    if (!name) return;
    collections = await api('collection_rename', id, name); animateNext = false; render();
  };
  $('#col-delete').onclick = async () => {
    const id = state.view.slice(4); const c = collections.find((x) => x.id === id);
    collections = await api('collection_delete', id);
    toast(`Sammlung „${c?.name}“ gelöscht – die Spiele bleiben in der Bibliothek`, 'trash');
    state.view = 'all'; await refreshLibraryData();
  };
  $('#home').addEventListener('click', (e) => {
    const h = e.target.closest('[data-wish]');
    if (h) { e.stopPropagation(); toggleWish(h.dataset.wish, h); return; }
    const c = e.target.closest('.deal');
    if (!c) return;
    if (c.dataset.wishkey) { goView('wishlist'); return; }
    openFreeDeal(c.dataset.deal);
  });

  const search = $('#search');
  search.addEventListener('input', () => {
    state.query = search.value.trim();
    if (state.query && (state.view === 'home' || state.view === 'wishlist' || state.view === 'shop')) state.view = 'all';
    render();
  });
  search.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') { const first = visibleGames()[0]; if (first) openDetail(first); }
    if (e.key === 'Escape') { search.value = ''; state.query = ''; render(); search.blur(); }
  });

  $('#btn-add').onclick = addGame;
  $('#btn-settings').onclick = openSettings;
  $('#settings-form').addEventListener('submit', (e) => { e.preventDefault(); saveSettings(); });
  $('#set-howto').onclick = () => api('open_url', 'https://docs.isthereanydeal.com/');
  $('#set-tabs').addEventListener('click', (e) => {
    const b = e.target.closest('[data-tab]');
    if (!b) return;
    showSettingsTab(b.dataset.tab);
  });
  $('#swatches').addEventListener('click', (e) => {
    const b = e.target.closest('[data-accent]');
    if (!b) return;
    savePref('accent', b.dataset.accent); applyAccent(b.dataset.accent); renderSwatches();
  });
  $('#data-export').onclick = async () => {
    const r = await api('data_export');
    if (r && r.ok) toast('Sicherung gespeichert', 'download'); else if (r) toast(r.error, 'alert', true);
  };
  $('#data-import').onclick = async () => {
    const r = await api('data_import');
    if (!r) return;
    if (!r.ok) { toast(r.error, 'alert', true); return; }
    toast('Sicherung wiederhergestellt – Lumen lädt neu …', 'refresh');
    setTimeout(() => location.reload(), 900);
  };
  $('#sys-redetect').onclick = async () => {
    $('#sys-box').innerHTML = '<div class="loading-row" style="padding:12px"><div class="spinner"></div>Erkenne Hardware …</div>';
    state.system = await api('system_redetect'); renderSystemBox();
    for (const k in perfCache) delete perfCache[k];
  };
  $('#set-sgdb-howto').onclick = () => api('open_url', 'https://www.steamgriddb.com/profile/preferences/api');
  document.querySelectorAll('.modal').forEach((m) => m.addEventListener('mousedown', (e) => {
    if (e.target === m || e.target.closest('[data-close]')) closeModal(m);
  }));
  bindShopEvents();
  $('#lightbox').addEventListener('click', (e) => {
    const b = e.target.closest('[data-lb]');
    if (b?.dataset.lb === 'prev') stepShot(-1);
    else if (b?.dataset.lb === 'next') stepShot(1);
    else if (b || e.target.id === 'lightbox') hideAnimated($('#lightbox'));
  });
  bindUpdateEvents();
  bindWishEvents();
  window.addEventListener('resize', () => { movePill(); moveScopeThumb(); });
  $('#btn-rescan').onclick = rescan;
  document.querySelectorAll('[data-win]').forEach((b) => (b.onclick = () => api(b.dataset.win)));

  $('#d-close').onclick = closeDetail;
  $('#d-play').onclick = () => launch(state.detail);
  $('#d-fav').onclick = () => toggleFavorite(state.detail);
  $('#d-more').onclick = (e) => { const r = e.currentTarget.getBoundingClientRect(); openMenu(findGame(state.detail), r.left, r.bottom + 8); };
  $('#detail').addEventListener('mousedown', (e) => { if (e.target.classList.contains('detail-shade') || e.target.id === 'detail') closeDetail(); });
  $('#detail').addEventListener('click', (e) => {
    if (e.target.closest('[data-open-settings]')) { openSettings('pc'); return; }
    const n = e.target.closest('.news-item[data-url], .d-link[data-url]');
    if (n) api('open_url', n.dataset.url);
  });
  $('#d-title').addEventListener('keydown', (e) => {
    if (e.key === 'Enter') { e.preventDefault(); finishRename(true); }
    if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); finishRename(false); }
  });
  $('#d-title').addEventListener('blur', () => { if ($('#d-title').isContentEditable) finishRename(true); });

  document.addEventListener('keydown', (e) => {
    const typing = e.target.matches('input, [contenteditable="true"]');
    if ((e.ctrlKey || e.metaKey) && (e.key === 'k' || e.key === 'f')) {
      e.preventDefault();
      const target = state.view === 'shop' ? $('#shop-q') : search;
      if (state.view === 'wishlist') goView('all');
      (state.view === 'shop' ? $('#shop-q') : search).focus(); target.select(); return;
    }
    if ((e.ctrlKey || e.metaKey) && /^[1-5]$/.test(e.key)) { e.preventDefault(); goView(['home', 'all', 'favorites', 'shop', 'wishlist'][+e.key - 1]); return; }
    if ((e.ctrlKey || e.metaKey) && e.key === ',') { e.preventDefault(); openSettings(); return; }
    if (e.key === 'F5') { e.preventDefault(); rescan(); return; }
    if (e.key === 'F11') { e.preventDefault(); toggleCouch(); return; }
    if (!$('#lightbox').hidden) {
      if (e.key === 'ArrowRight') { e.preventDefault(); stepShot(1); return; }
      if (e.key === 'ArrowLeft') { e.preventDefault(); stepShot(-1); return; }
      if (e.key === 'Escape') { hideAnimated($('#lightbox')); return; }
    }
    if (e.key === 'Escape') {
      const modal = [...document.querySelectorAll('.modal')].find((m) => !m.hidden && m.getClientRects().length);
      if (!$('#menu').hidden) closeMenu(); else if (modal) (modal._cancel ? modal._cancel() : closeModal(modal)); else if (state.detail) closeDetail();
      return;
    }
    if (typing || e.target.matches('select')) return;
    if (e.key === '?') { showEl($('#keys-modal')); return; }
    const arrow = { ArrowLeft: 'left', ArrowRight: 'right', ArrowUp: 'up', ArrowDown: 'down' }[e.key];
    if (arrow && !e.altKey && !e.ctrlKey) { e.preventDefault(); moveFocus(arrow); return; }
    if (state.view === 'shop' && e.key.length === 1 && !e.ctrlKey && !e.altKey && !e.metaKey && /\S/.test(e.key)) { $('#shop-q').focus(); return; }
    if (state.detail && e.key === 'Enter' && document.activeElement === document.body) { launch(state.detail); return; }
    if (!state.detail && e.key.length === 1 && !e.ctrlKey && !e.altKey && !e.metaKey && /\S/.test(e.key)) {
      if (state.view === 'home' || state.view === 'wishlist') { state.view = 'all'; render(); }
      search.focus();
    }
  });
}

/* ======================================================================= Bewertungen & Leistung */
const perfCache = {};
const PERF_COLORS = { great: '#3ddc84', good: '#3ddc84', ok: '#f5c26b', low: '#ff9f5a', no: '#ff6b70', unknown: '#5c6174' };
const PERF_SHORT = { great: 'Läuft super', good: 'Läuft flüssig', ok: 'Spielbar', low: 'Knapp', no: 'Zu schwach', unknown: '?' };
const ratingColor = (p) => p >= 80 ? '#3ddc84' : p >= 70 ? '#a3e635' : p >= 40 ? '#f5c26b' : '#ff6b70';

function ratingPill(r) {
  if (!r) return '';
  return `<span class="rate-pill" style="--c:${ratingColor(r.pct)}" title="${esc(r.desc)} · ${r.count ? r.count.toLocaleString('de-DE') + ' Bewertungen' : r.source}">${icon('star2')}${r.pct} %</span>`;
}

function perfPill(p) {
  if (!p) return '<span class="perf-pill loading"><span class="pd"></span>PC-Check</span>';
  if (p.level === 'unknown') return '';
  return `<span class="perf-pill" style="--c:${PERF_COLORS[p.level]}" title="${esc(p.title)} (Schätzung für deinen PC)"><span class="pd"></span>${PERF_SHORT[p.level]}</span>`;
}

const perfQueue = new Set();
let perfBusy = false;
let perfObserver = null;

function observePerf(container) {
  if (!perfObserver) {
    perfObserver = new IntersectionObserver((entries) => {
      for (const en of entries) {
        if (!en.isIntersecting) continue;
        const app = en.target.dataset.app;
        perfObserver.unobserve(en.target);
        if (app && !perfCache[app]) { perfQueue.add(app); }
      }
      pumpPerf();
    }, { rootMargin: '200px' });
  }
  // alte (entfernte) Karten nicht weiter beobachten -> kein Speicherleck bei langen Sitzungen
  perfObserver.disconnect();
  document.querySelectorAll('#content [data-app]').forEach((el) => { if (!perfCache[el.dataset.app]) perfObserver.observe(el); });
  void container;
}

async function pumpPerf() {
  if (perfBusy || !perfQueue.size) return;
  perfBusy = true;
  try {
    while (perfQueue.size) {
      const batch = [...perfQueue].slice(0, 6);
      batch.forEach((a) => perfQueue.delete(a));
      const res = await api('perf_batch', batch).catch(() => ({}));
      for (const a of batch) {
        perfCache[a] = res[a] || { level: 'unknown' };
        document.querySelectorAll(`[data-app="${CSS.escape(a)}"] .perf-pill`).forEach((pill) => { pill.outerHTML = perfPill(perfCache[a]); });
        document.querySelectorAll(`.lrow[data-app="${CSS.escape(a)}"] .lperf`).forEach((cell) => { cell.innerHTML = perfPill(perfCache[a]); });
        document.querySelectorAll(`.card[data-app="${CSS.escape(a)}"] .art`).forEach((artEl) => {
          if (!artEl.querySelector('.perf-pill')) artEl.insertAdjacentHTML('beforeend', perfPill(perfCache[a]));
        });
        if (res[a]?.rating) document.querySelectorAll(`.deal[data-app="${CSS.escape(a)}"] .deal-tags-sm`).forEach((t) => {
          if (!t.querySelector('.rate-pill')) t.insertAdjacentHTML('afterbegin', ratingPill(res[a].rating));
        });
      }
      if (shop.perfFilter && state.view === 'shop') applyPerfFilter(shop.data?.results || []);
    }
  } finally { perfBusy = false; }
}

function applyPerfFilter(results) {
  const ok = new Set(['great', 'good', 'ok']);
  let pending = 0, shown = 0;
  document.querySelectorAll('#deal-grid .deal, #deal-groups .deal').forEach((card) => {
    const app = card.dataset.app;
    if (!app) { card.hidden = true; return; }
    const p = perfCache[app];
    if (!p) { pending++; perfQueue.add(app); card.hidden = true; return; }
    card.hidden = !ok.has(p.level);
    if (!card.hidden) shown++;
  });
  document.querySelectorAll('#deal-groups .deal-group').forEach((g) => { g.hidden = !g.querySelector('.deal:not([hidden])') && !pending; });
  $('#shop-count').textContent = pending ? `Prüfe Leistung … ${shown} passend, ${pending} offen` : `${shown} laufen auf deinem PC`;
  if (pending) pumpPerf();
  void results;
}

function perfPanel(p, system) {
  if (!p) return '';
  const sysLine = system ? `${esc(system.gpu || 'Grafikkarte unbekannt')} · ${esc(system.cpu || 'CPU unbekannt')} · ${system.ram_gb ? system.ram_gb + ' GB RAM' : 'RAM ?'}` : '';
  const rows = p.parts.map((part) => {
    const unit = part.key === 'ram' ? ' GB' : '';
    const max = Math.max(part.mine || 0, part.rec || 0, part.min || 0) * 1.15 || 1;
    const pct = (v) => Math.min(100, (v / max) * 100).toFixed(1);
    const reqText = [part.min_text ? `Min: ${part.min_text}` : '', part.rec_text ? `Empf.: ${part.rec_text}` : ''].filter(Boolean).join('  ·  ');
    return `<div class="perf-row">
      <span class="pl">${esc(part.label)}</span>
      <div class="pbar" style="--c:${PERF_COLORS[part.level || 'unknown']}">
        ${part.mine ? `<span class="pfill" style="--w:${pct(part.mine)}%"></span>` : '<span class="pnone">unbekannt</span>'}
        ${part.min ? `<span class="ptick" style="left:${pct(part.min)}%" data-l="Min"></span>` : ''}
        ${part.rec ? `<span class="ptick rec" style="left:${pct(part.rec)}%" data-l="Empf."></span>` : ''}
      </div>
      <span class="pv">${part.level ? PERF_SHORT[part.level] : '–'}</span>
      ${reqText ? `<span class="preq">${esc(reqText)}${unit && part.mine ? ` · Du: ${part.mine}${unit}` : ''}</span>` : ''}
    </div>`;
  }).join('');
  return `<div class="perf-panel" style="--c:${PERF_COLORS[p.level]}">
    <div class="perf-head"><span class="perf-dot"></span><div><b>${esc(p.title)}</b><span>${esc(p.text)}</span></div><span class="perf-est">Schätzung</span></div>
    ${p.level !== 'unknown' || p.parts.some((x) => x.min || x.rec) ? `<div class="perf-rows">${rows}<div class="perf-legend"><span><i></i>Mindestanforderung</span><span><i class="rec"></i>Empfohlen</span><span>Balken = dein PC</span></div></div>` : ''}
    <div class="perf-sys">${icon('cpu')}<span>Dein PC: ${sysLine}</span><button type="button" class="link-btn" data-open-settings="pc">Ändern</button>${p.storage ? `<span class="perf-storage">Speicher: ${esc(p.storage)}</span>` : ''}</div>
  </div>`;
}

function ratingsBlock(list) {
  if (!list || !list.length) return '';
  return list.map((r) => `<span class="rating-chip" style="--c:${ratingColor(r.pct)}"><b>${r.source === 'Metacritic' ? r.pct : r.pct + ' %'}</b><span>${esc(r.source)}${r.source !== 'Metacritic' ? ` · ${esc(r.desc)}` : ''}${r.count ? ` · ${r.count.toLocaleString('de-DE')}` : ''}</span></span>`).join('');
}

/* ======================================================================= Preisvergleich */
const CURRENCY_SIGN = { EUR: '€', CHF: 'CHF', GBP: '£', USD: '$' };
const SCOPE_SOURCES = { all: null, shops: ['steam', 'gog', 'epic', 'itad', 'cheapshark'], indie: ['itch', 'freetogame', 'gamerpower', 'epic'], opensource: ['github'] };
const shop = {
  f: { query: '', price: 'any', sale: false, tags: [], sort: 'relevance', scope: 'all', rating: 0 },
  perfFilter: false,
  data: null, loading: false, error: null, started: false, token: 0, status: {}, tags: [], free: null, srcList: [],
};
const fmtCache = {};
function fmtPrice(v, cur) {
  if (v === null || v === undefined) return '–';
  if (v === 0) return 'Gratis';
  cur = cur || 'EUR';
  fmtCache[cur] ||= new Intl.NumberFormat('de-DE', { style: 'currency', currency: cur });
  return fmtCache[cur].format(v);
}
const fmtStars = (n) => n >= 1000 ? (n / 1000).toFixed(n >= 10000 ? 0 : 1).replace('.', ',') + 'k' : String(n);
const fmtDate = (iso) => iso ? new Date(iso).toLocaleDateString('de-DE', { day: 'numeric', month: 'short' }) : '';
const tagLabel = (k) => (shop.tags.find((t) => t.key === k) || {}).label || k;
const isDefault = () => !shop.f.query && shop.f.price === 'any' && !shop.f.sale && !shop.f.tags.length && shop.f.scope === 'all' && !shop.f.rating && !shop.perfFilter;
function ownedSet() { return new Set(state.games.map((g) => norm(g.name))); }

async function ensureSettings() {
  if (!state.settings) state.settings = await api('get_settings');
  return state.settings;
}

function goShop(query) {
  state.view = 'shop';
  closeDetail();
  if (query) { shop.f = { query, price: 'any', sale: false, tags: [], sort: 'relevance', scope: 'all', rating: 0 }; shop.perfFilter = false; $('#shop-q').value = query; }
  render();
  if (query) runSearch();
}

async function startShop() {
  shop.started = true;
  loadSystem().then(renderSources);
  const [settings, tags, srcList] = await Promise.all([ensureSettings(), api('deals_tags'), api('deals_sources').catch(() => [])]);
  shop.tags = tags || [];
  shop.srcList = srcList || [];
  void settings;
  renderFilters();
  renderSources();
  loadFree();
  runSearch();
}

async function loadFree() {
  const res = await api('deals_free').catch(() => null);
  shop.free = res && res.ok ? res : null;
  shop.status.epic = res && res.ok ? { ok: true } : { ok: false, error: res?.error || 'Fehler' };
  renderSources();
  renderShop();
}

let searchTimer = null;
function queueSearch(delay = 420) { clearTimeout(searchTimer); searchTimer = setTimeout(runSearch, delay); }

async function runSearch() {
  clearTimeout(searchTimer);
  animateNext = true;
  shop.loading = true; shop.error = null;
  renderShop();
  const token = ++shop.token;
  const res = await api('deals_search', { ...shop.f }).catch((err) => ({ ok: false, error: String(err) }));
  if (token !== shop.token) return; // veraltete Antwort
  shop.loading = false;
  if (res.ok) {
    shop.data = res;
    for (const s of res.sources || []) {
      const key = { IsThereAnyDeal: 'itad', 'itch.io': 'itch' }[s.name] || s.name.toLowerCase();
      shop.status[key] = s;
    }
    if (!(res.sources || []).some((s) => s.ok)) shop.error = 'Keine Quelle hat geantwortet. Bist du online?';
  } else { shop.data = null; shop.error = res.error; }
  renderSources();
  renderShop();
  animateNext = false;
}

function moveScopeThumb() {
  const on = $('#scope .on');
  const thumb = $('#scope-thumb');
  if (!on || !on.offsetWidth) return;
  thumb.style.width = on.offsetWidth + 'px';
  thumb.style.transform = `translateX(${on.offsetLeft}px)`;
}

function renderFilters() {
  const sign = CURRENCY_SIGN[state.settings?.currency] || '€';
  document.querySelectorAll('#price-seg [data-price]').forEach((c) => {
    const p = c.dataset.price;
    if (!['free', 'any'].includes(p)) c.textContent = `bis ${p} ${sign}`;
    c.classList.toggle('on', shop.f.price === p);
  });
  hydrateIcons($('.shop-hero'));
  $('.chip[data-sale]').classList.toggle('on', shop.f.sale);
  document.querySelectorAll('#rating-seg [data-rating]').forEach((c) => c.classList.toggle('on', shop.f.rating === +c.dataset.rating));
  renderActiveFilters();
  $('.chip[data-perf]').classList.toggle('on', shop.perfFilter);
  const tagsOpen = loadPref('tagsOpen', false) || shop.f.tags.length > 0;
  $('#tag-row').hidden = !tagsOpen;
  $('#genre-toggle').classList.toggle('open', tagsOpen);
  $('#genre-toggle').classList.toggle('on', shop.f.tags.length > 0);
  $('#genre-label').textContent = shop.f.tags.length ? `Genres (${shop.f.tags.length})` : 'Genres';
  $('#tag-row').innerHTML = shop.tags.map((t) => `<button class="chip ${shop.f.tags.includes(t.key) ? 'on' : ''}" data-tag="${t.key}">${esc(t.label)}</button>`).join('');
  $('#f-sort').value = shop.f.sort;
  document.querySelectorAll('#scope [data-scope]').forEach((b) => b.classList.toggle('on', b.dataset.scope === shop.f.scope));
  requestAnimationFrame(moveScopeThumb);
  $('#shop-clear').hidden = !$('#shop-q').value;
  $('#f-reset').hidden = (isDefault() && shop.f.sort === 'relevance') || !$('#active-filters').hidden;
}

const SRC_GROUPS = [['shops', 'Shops & Preise'], ['indie', 'Indie & Gratis'], ['opensource', 'Open Source']];
function srcState(key) { return shop.status[key]; }

function renderSources() {
  const s = state.settings;
  if (!s) return;
  const list = shop.srcList || [];
  const on = list.filter((x) => x.on);
  $('#src-count').textContent = list.length ? `${on.length}/${list.length}` : '';
  $('#src-btn').classList.toggle('warn', list.some((x) => !x.on && !x.needsKey));
  const failed = on.filter((x) => srcState(x.key) && !srcState(x.key).ok).map((x) => x.name);
  const sp = state.system?.profile;
  $('#sources').innerHTML = [
    `<span>${icon('globe')}Preise in <b>${esc(s.currency)}</b></span>`,
    list.length ? `<span>${on.length} von ${list.length} Quellen aktiv${failed.length ? ` · <em class="bad">${esc(failed.join(', '))} nicht erreichbar</em>` : ''}</span>` : '',
    sp ? `<span class="sys-line">${icon('cpu')}${esc(sp.gpu || 'GPU ?')} · ${esc((sp.cpu || 'CPU ?').replace(/\s*\d+-Core Processor/i, ''))} · ${sp.ram_gb || '?'} GB <button class="link-btn" type="button" data-open-settings="pc">ändern</button></span>` : '',
  ].filter(Boolean).join('');
  if (!$('#src-pop').hidden) renderSrcPop();
}

function renderSrcPop() {
  const list = shop.srcList || [];
  const allowed = SCOPE_SOURCES[shop.f.scope];
  $('#src-pop').innerHTML = `
    <div class="src-pop-head"><b>Quellen</b><span>Wähle, wo Lumen nach Spielen und Preisen sucht.</span></div>
    ${SRC_GROUPS.map(([g, label]) => `
      <div class="src-group"><div class="src-glabel">${label}</div>
      ${list.filter((x) => x.group === g).map((x) => {
        const st = srcState(x.key);
        const dot = !x.on ? 'off' : !st ? '' : st.ok ? 'ok' : 'err';
        const info = x.needsKey ? 'Braucht einen kostenlosen Key' : !x.on ? x.desc
          : st && !st.ok ? `Fehler: ${st.error || 'nicht erreichbar'}` : st && st.count !== undefined ? `${x.desc} · ${st.count} Treffer` : x.desc;
        const dim = allowed && !allowed.includes(x.key) ? ' dim' : '';
        return `<div class="src-item${dim}">
          <span class="src-dot ${dot}"></span>
          <span class="src-text"><b>${esc(x.name)}</b><small class="${dot === 'err' ? 'bad' : ''}">${esc(info)}</small></span>
          ${x.needsKey ? '<button type="button" class="link-btn" data-open-settings="prices">Key eintragen</button>'
            : `<button type="button" class="switch ${x.on ? 'on' : ''}" data-src="${x.key}" role="switch" aria-checked="${x.on}" title="${x.on ? 'Ausschalten' : 'Einschalten'}"><i></i></button>`}
        </div>`;
      }).join('')}</div>`).join('')}
    <div class="src-pop-foot"><button type="button" class="link-btn" data-src-all>Alle einschalten</button><span>Änderungen gelten sofort</span></div>`;
}

function toggleSrcPop(force) {
  const pop = $('#src-pop');
  const open = force ?? pop.hidden;
  if (!open) { hideAnimated(pop); $('#src-btn').classList.remove('open'); return; }
  renderSrcPop();
  const r = $('#src-btn').getBoundingClientRect();
  const host = $('#shop').getBoundingClientRect();
  pop.style.top = (r.bottom - host.top + 8) + 'px';
  pop.style.right = Math.max(0, host.right - r.right) + 'px';
  showEl(pop);
  $('#src-btn').classList.add('open');
}

async function setSource(key, on) {
  const res = await api('deals_set_source', key, on).catch(() => null);
  if (!res) return;
  shop.srcList = res.sources;
  if (state.settings) { state.settings.sources = res.enabled; if (key === 'cheapshark') state.settings.cheapshark = on; }
  if (!on) delete shop.status[key];
  renderSources();
  renderSrcPop();
  clearTimeout(setSource._t);
  setSource._t = setTimeout(() => { loadFree(); runSearch(); }, 350); // mehrere Klicks bündeln
}

function renderActiveFilters() {
  const f = shop.f, sign = CURRENCY_SIGN[state.settings?.currency] || '€';
  const chips = [];
  if (f.query) chips.push(['query', `„${f.query}“`]);
  if (f.price === 'free') chips.push(['price', 'Gratis']);
  else if (f.price !== 'any') chips.push(['price', `bis ${f.price} ${sign}`]);
  if (f.rating) chips.push(['rating', `ab ${f.rating} % positiv`]);
  if (f.sale) chips.push(['sale', 'Im Angebot']);
  if (shop.perfFilter) chips.push(['perf', 'Läuft auf meinem PC']);
  for (const t of f.tags) chips.push(['tag:' + t, tagLabel(t)]);
  const box = $('#active-filters');
  box.hidden = !chips.length;
  box.innerHTML = chips.map(([k, l]) => `<button type="button" class="af" data-af="${esc(k)}">${esc(l)}${icon('close')}</button>`).join('') +
    (chips.length > 1 ? '<button type="button" class="link-btn" data-af="all">Alle entfernen</button>' : '');
}

function removeFilter(k) {
  const f = shop.f;
  if (k === 'all') { $('#f-reset').click(); return; }
  if (k === 'query') { f.query = ''; $('#shop-q').value = ''; }
  else if (k === 'price') f.price = 'any';
  else if (k === 'rating') f.rating = 0;
  else if (k === 'sale') f.sale = false;
  else if (k === 'perf') { shop.perfFilter = false; renderFilters(); animateNext = true; renderShop(); animateNext = false; return; }
  else if (k.startsWith('tag:')) f.tags = f.tags.filter((t) => t !== k.slice(4));
  runSearch();
}

const RESULT_GROUPS = [
  ['shops', 'In Shops', 'Steam, GOG, Epic & mehr – mit Preisvergleich', (r) => (r.kinds || ['store']).some((k) => k === 'store' || k === 'giveaway')],
  ['indie', 'Indie & Free-to-Play', 'itch.io, FreeToGame und Gratis-Aktionen', (r) => !(r.kinds || []).includes('opensource')],
  ['opensource', 'Open Source', 'Frei und quelloffen – kostenlos spielbar', () => true],
];
function groupResults(results) {
  if (shop.f.scope !== 'all' || shop.f.sort !== 'relevance') return null;
  const buckets = RESULT_GROUPS.map(() => []);
  for (const r of results) buckets[RESULT_GROUPS.findIndex(([, , , test]) => test(r))].push(r);
  const used = buckets.filter((b) => b.length).length;
  return used > 1 ? buckets : null;
}

function renderShop() {
  if (!shop.started) { startShop(); return; }
  renderFilters();
  const def = isDefault();

  const freeItems = shop.free?.results || [];
  $('#free-sec').hidden = !(def && freeItems.length);
  if (def && freeItems.length) { fillGrid($('#free-row'), freeItems.map((r) => dealCard(r, ownedSet().has(norm(r.title))))); observePerf($('#free-row')); }

  let title = { all: 'Top-Deals gerade', shops: 'Top-Deals gerade', indie: 'Indie & Gratis', opensource: 'Beliebte Open-Source-Spiele' }[shop.f.scope];
  if (shop.f.query) title = `Ergebnisse für „${shop.f.query}“`;
  else if (!def && !(shop.f.price === 'any' && !shop.f.sale && !shop.f.tags.length && !shop.f.rating)) {
    const bits = [];
    if (shop.f.price === 'free') bits.push('Kostenlose Spiele');
    else if (shop.f.price !== 'any') bits.push(`Spiele bis ${shop.f.price} ${CURRENCY_SIGN[state.settings?.currency] || '€'}`);
    else bits.push(shop.f.sale ? 'Angebote' : 'Spiele');
    if (shop.f.sale && shop.f.price !== 'any') bits.push('im Angebot');
    if (shop.f.tags.length) bits.push('· ' + shop.f.tags.map(tagLabel).join(', '));
    if (shop.f.rating) bits.push(`· ab ${shop.f.rating} % positiv`);
    title = bits.join(' ');
  }
  $('#shop-title').textContent = title;

  const grid = $('#deal-grid');
  const groupsEl = $('#deal-groups');
  const empty = $('#shop-empty');
  if (shop.loading) {
    groupsEl.replaceChildren();
    $('#shop-count').textContent = '';
    empty.hidden = true;
    grid.innerHTML = Array.from({ length: 8 }, () => '<div class="deal skeleton"><div class="deal-img"></div><div class="deal-body"><span class="t"></span><span class="price-row"></span></div></div>').join('');
    return;
  }
  const results = shop.data?.results || [];
  $('#shop-count').textContent = results.length ? `${results.length} Spiele` : '';
  if (shop.error || !results.length) {
    grid.replaceChildren();
    groupsEl.replaceChildren();
    empty.hidden = false;
    $('#shop-empty-title').textContent = shop.error ? 'Das hat nicht geklappt' : 'Nichts gefunden';
    $('#shop-empty-text').textContent = shop.error || (shop.f.tags.length > 1 ? 'Mit weniger Tags findest du mehr – Tags werden kombiniert.' : 'Probier einen anderen Suchbegriff oder weniger Filter.');
    return;
  }
  empty.hidden = true;
  const owned = ownedSet();
  const groups = groupResults(results);
  if (groups) {
    grid.replaceChildren();
    groupsEl.replaceChildren(...RESULT_GROUPS.map(([key, label, sub], gi) => {
      const items = groups[gi];
      if (!items.length) return null;
      const sec = document.createElement('section');
      sec.className = 'deal-group';
      sec.dataset.group = key;
      const LIMIT = 12;
      sec.innerHTML = `<div class="group-head"><h3>${label}</h3><span class="count">${items.length}</span><span class="group-sub">${sub}</span>
        <span class="spacer"></span>${items.length > LIMIT ? `<button type="button" class="link-btn" data-more>Alle ${items.length} zeigen</button>` : ''}</div><div class="deal-grid"></div>`;
      const g = sec.querySelector('.deal-grid');
      fillGrid(g, items.slice(0, LIMIT).map((r) => dealCard(r, owned.has(norm(r.title)))));
      sec.querySelector('[data-more]')?.addEventListener('click', (e) => {
        e.currentTarget.remove();
        g.append(...items.slice(LIMIT).map((r) => dealCard(r, owned.has(norm(r.title)))));
        observePerf(g);
        if (shop.perfFilter) applyPerfFilter(results);
      });
      return sec;
    }).filter(Boolean));
  } else {
    groupsEl.replaceChildren();
    fillGrid(grid, results.map((r) => dealCard(r, owned.has(norm(r.title)))));
  }
  observePerf(grid);
  if (shop.perfFilter) applyPerfFilter(results);
}

function dealCard(r, owned) {
  const el = document.createElement('button');
  el.className = 'deal';
  el.dataset.deal = r.key;
  const img = document.createElement('div');
  img.className = 'deal-img';
  img.appendChild(tileFor(r.title));
  if (r.images?.length) { const i = document.createElement('img'); i.alt = ''; i.loading = 'lazy'; img.appendChild(i); loadArt(i, r.images); }
  const b = r.best;
  if (r.free) {
    img.insertAdjacentHTML('beforeend', r.free.status === 'now'
      ? `<span class="free-badge">Gratis bis ${esc(fmtDate(r.free.until))}</span>`
      : `<span class="free-badge soon">Gratis ab ${esc(fmtDate(r.free.start))}</span>`);
  }
  if (b && b.cut > 0 && !(r.free && r.free.status === 'now')) img.insertAdjacentHTML('beforeend', `<span class="cut">−${b.cut}%</span>`);
  if (owned) img.insertAdjacentHTML('beforeend', '<span class="owned">In deiner Bibliothek</span>');
  img.insertAdjacentHTML('beforeend', `<span class="heart ${wish.keys.has(r.key) ? 'on' : ''}" data-wish="${esc(r.key)}" title="Auf die Wunschliste">${icon('heart')}</span>`);
  el.appendChild(img);
  const more = (r.shops?.length || 0) - 1;
  const kinds = r.kinds || [];
  const kindHtml = kinds.includes('opensource')
    ? `<span class="price free">Open Source</span>${r.meta?.stars ? `<span class="stars">${icon('star2')}${fmtStars(r.meta.stars)}</span>` : ''}<span class="shopname">${esc(r.meta?.language || 'GitHub')}</span>`
    : null;
  const priceHtml = kindHtml || (b
    ? `<span class="price ${b.price === 0 ? 'free' : ''}">${b.approx ? '<span class="approx">≈ </span>' : ''}${fmtPrice(b.price, b.currency)}</span>
       ${b.regular && b.regular > b.price ? `<span class="regular">${fmtPrice(b.regular, b.currency)}</span>` : ''}
       <span class="shopname">${esc(kinds.includes('f2p') && b.price === 0 && kinds.length === 1 ? 'Free-to-Play' : b.shop)}${more > 0 ? ` <span class="more-shops">+${more}</span>` : ''}</span>`
    : '<span class="noprice">Kein Preis verfügbar</span>');
  const tags = (r.tags || []).slice(0, 2).map((t) => `<span class="pill">${esc(tagLabel(t))}</span>`).join('');
  if (r.appid) el.dataset.app = r.appid;
  el.insertAdjacentHTML('beforeend', `<div class="deal-body"><span class="t">${esc(r.title)}</span><div class="price-row">${priceHtml}</div>
    <div class="deal-tags-sm">${ratingPill(r.rating)}${r.appid ? perfPill(perfCache[r.appid]) : ''}${r.rating || r.appid ? '' : tags}</div></div>`);
  return el;
}

function openFreeDeal(key) {
  if (!key) return;
  openDeal(key);
}

function findDealPreview(key) {
  return (shop.data?.results || []).find((r) => r.key === key) || (shop.free?.results || []).find((r) => r.key === key) || {};
}

async function openDeal(key) {
  const preview = findDealPreview(key);
  const m = $('#deal-modal');
  const banner = $('#dm-banner');
  banner.innerHTML = '';
  banner.appendChild(tileFor(preview.title || ''));
  if (preview.images?.length) { const i = document.createElement('img'); i.style.cssText = 'position:absolute;inset:0'; banner.appendChild(i); loadArt(i, preview.images); }
  $('#dm-title').textContent = preview.title || '';
  $('#dm-sub').textContent = '';
  $('#dm-foot').textContent = '';
  $('#dm-desc').hidden = true;
  $('#dm-tags').innerHTML = '';
  $('#dm-links').innerHTML = '';
  $('#dm-gallery').innerHTML = '';
  $('#dm-ratings').innerHTML = '';
  $('#dm-perf').innerHTML = preview.appid ? '<div class="perf-panel loading"><div class="spinner"></div>Prüfe, wie das Spiel auf deinem PC läuft …</div>' : '';
  setWishBtn(key);
  $('#dm-offers').innerHTML = '<div class="loading-row"><div class="spinner"></div>Vergleiche Preise in allen Shops …</div>';
  showEl(m);
  m.dataset.key = key;

  const res = await api('deals_game', key).catch((err) => ({ ok: false, error: String(err) }));
  if (m.hidden || m.dataset.key !== key) return;
  if (!res.ok) { $('#dm-offers').innerHTML = `<div class="loading-row">${esc(res.error)}</div>`; return; }
  const cur = res.currency;
  const offers = res.offers || [];
  const best = res.best;
  const owned = ownedSet().has(norm(res.title));
  $('#dm-sub').innerHTML = [
    best ? `<span>Bester Preis: <b>${best.approx ? '≈ ' : ''}${fmtPrice(best.price, best.currency || cur)}</b> bei ${esc(best.shop)}</span>` : '',
    res.historyLow != null ? `<span>Tiefstpreis bisher: <b>${fmtPrice(res.historyLow, cur)}</b></span>` : '',
    res.free ? `<span><b>${res.free.status === 'now' ? (res.free.until ? `Gratis bis ${esc(fmtDate(res.free.until))}` : 'Gerade gratis') : `Gratis ab ${esc(fmtDate(res.free.start))}`}</b></span>` : '',
    res.release ? `<span>Erschienen: ${esc(res.release)}</span>` : '',

    owned ? '<span><b>✓ Schon in deiner Bibliothek</b></span>' : '',
    res.meta?.stars ? `<span>★ <b>${fmtStars(res.meta.stars)}</b> Sterne auf GitHub</span>` : '',
    res.meta?.license ? `<span>Lizenz: <b>${esc(res.meta.license)}</b></span>` : '',
    res.meta?.language ? `<span>Sprache: ${esc(res.meta.language)}</span>` : '',
    res.meta?.publisher ? `<span>Publisher: ${esc(res.meta.publisher)}</span>` : '',
  ].join('');
  const links = [];
  if (res.meta?.homepage) links.push(`<button class="go" data-url="${esc(res.meta.homepage)}">${icon('globe')}Offizielle Website</button>`);
  if (res.meta?.repo) links.push(`<button class="go" data-url="https://github.com/${esc(res.meta.repo)}/releases">${icon('download')}Downloads (Releases)</button>`);
  if (res.meta?.instructions) links.push(`<span class="hint-sm">${esc(res.meta.instructions.slice(0, 220))}</span>`);
  $('#dm-links').innerHTML = links.join('');
  $('#dm-ratings').innerHTML = ratingsBlock(res.ratings);
  $('#dm-gallery').innerHTML = galleryHtml(res.screenshots);
  bindGallery($('#dm-gallery'), res.screenshots || []);
  $('#dm-perf').innerHTML = res.perf ? perfPanel(res.perf, state.system?.profile) : '';
  if (res.appid && res.perf) perfCache[res.appid] = { level: res.perf.level, title: res.perf.title };
  hydrateIcons($('#dm-perf'));
  if (res.description) { $('#dm-desc').textContent = res.description; $('#dm-desc').hidden = false; }
  $('#dm-tags').innerHTML = (res.tags || []).map((t) => `<span class="pill">${esc(tagLabel(t))}</span>`).join('');

  if (!offers.length) {
    $('#dm-offers').innerHTML = '<div class="loading-row">Gerade bietet kein Shop dieses Spiel an.</div>';
  } else {
    $('#dm-offers').innerHTML = offers.map((o) => {
      const isBest = best && o === offers.find((x) => x.shop === best.shop && x.price === best.price);
      const notes = [o.drm, o.voucher ? `Gutschein: ${o.voucher}` : '', o.approx ? '<span class="approx-note">≈ aus US-$ umgerechnet</span>' : ''].filter(Boolean);
      return `
      <div class="offer ${isBest ? 'best' : ''}">
        <div class="shop">${isBest ? '<span class="tagbest">Bester Preis</span>' : ''}${esc(o.shop)}${notes.length ? `<small>${notes.map((n) => n.startsWith('<') ? n : esc(n)).join(' · ')}</small>` : ''}</div>
        <span class="cutpill ${o.cut > 0 ? '' : 'none'}">${o.cut > 0 ? '−' + o.cut + '%' : '·'}</span>
        <span class="regular">${o.regular && o.regular > o.price ? fmtPrice(o.regular, o.currency || cur) : ''}</span>
        <span class="price ${o.price === 0 ? 'free' : ''}">${o.approx ? '<span class="approx">≈ </span>' : ''}${fmtPrice(o.price, o.currency || cur)}</span>
        ${o.url ? `<button class="go" data-url="${esc(o.url)}">Zum Shop ${icon('external')}</button>` : '<span></span>'}
      </div>`;
    }).join('');
  }
  const used = (res.sources || []).filter((s) => s.ok).map((s) => s.name);
  const failed = (res.sources || []).filter((s) => !s.ok).map((s) => s.name);
  $('#dm-foot').innerHTML = [
    `Preise in ${esc(cur)}`,
    (res.kinds || ['store']).every((k) => k === 'opensource') ? 'Kostenlos & quelloffen' : 'Nur offizielle Shops und autorisierte Händler',
    failed.length ? `Nicht erreichbar: ${esc(failed.join(', '))}` : '',
    res.page ? `<button class="link-btn" data-url="${esc(res.page)}">Preisverlauf ansehen</button>` : '',
  ].filter(Boolean).join(' · ');
  $('#dm-foot [data-url]')?.addEventListener('click', (e) => api('open_url', e.currentTarget.dataset.url));
  void used;
}

function bindShopEvents() {
  const q = $('#shop-q');
  q.addEventListener('input', () => { shop.f.query = q.value.trim(); $('#shop-clear').hidden = !q.value; queueSearch(); });
  $('#shop-form').addEventListener('submit', (e) => { e.preventDefault(); shop.f.query = q.value.trim(); runSearch(); });
  $('#shop-clear').onclick = () => { q.value = ''; shop.f.query = ''; runSearch(); q.focus(); };
  $('#price-seg').addEventListener('click', (e) => {
    const b = e.target.closest('[data-price]');
    if (!b || b.dataset.price === shop.f.price) return;
    shop.f.price = b.dataset.price; runSearch();
  });
  $('#rating-seg').addEventListener('click', (e) => {
    const b = e.target.closest('[data-rating]');
    if (!b || +b.dataset.rating === shop.f.rating) return;
    shop.f.rating = +b.dataset.rating; runSearch();
  });
  $('#active-filters').addEventListener('click', (e) => { const b = e.target.closest('[data-af]'); if (b) removeFilter(b.dataset.af); });
  $('#src-btn').onclick = (e) => { e.stopPropagation(); toggleSrcPop(); };
  $('#src-pop').addEventListener('click', (e) => {
    e.stopPropagation();
    const sw = e.target.closest('[data-src]');
    if (sw) {
      const on = !sw.classList.contains('on');
      const list = shop.srcList || [];
      if (!on && list.filter((x) => x.on).length <= 1) { toast('Mindestens eine Quelle muss an bleiben', 'alert'); return; }
      sw.classList.toggle('on', on);
      setSource(sw.dataset.src, on);
      return;
    }
    if (e.target.closest('[data-src-all]')) {
      for (const x of shop.srcList || []) if (!x.on && !x.needsKey) setSource(x.key, true);
      return;
    }
    if (e.target.closest('[data-open-settings]')) { toggleSrcPop(false); openSettings('prices'); }
  });
  document.addEventListener('click', () => { if (!$('#src-pop').hidden) toggleSrcPop(false); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !$('#src-pop').hidden) { e.stopImmediatePropagation(); toggleSrcPop(false); } }, true);
  $('.chip[data-sale]').onclick = () => { shop.f.sale = !shop.f.sale; runSearch(); };
  $('#tag-row').addEventListener('click', (e) => {
    const c = e.target.closest('[data-tag]');
    if (!c) return;
    const t = c.dataset.tag;
    shop.f.tags = shop.f.tags.includes(t) ? shop.f.tags.filter((x) => x !== t) : [...shop.f.tags, t];
    runSearch();
  });
  $('#genre-toggle').onclick = () => {
    const open = $('#tag-row').hidden;
    savePref('tagsOpen', open);
    renderFilters();
  };
  $('#f-sort').onchange = (e) => { shop.f.sort = e.target.value; runSearch(); };
  $('#f-reset').onclick = () => { shop.f = { query: '', price: 'any', sale: false, tags: [], sort: 'relevance', scope: 'all', rating: 0 }; shop.perfFilter = false; q.value = ''; runSearch(); };
  $('.chip[data-perf]').onclick = () => { shop.perfFilter = !shop.perfFilter; renderFilters(); animateNext = true; renderShop(); animateNext = false; };
  $('#scope').addEventListener('click', (e) => {
    const b = e.target.closest('[data-scope]');
    if (!b || b.dataset.scope === shop.f.scope) return;
    shop.f.scope = b.dataset.scope; runSearch();
  });
  $('#shop').addEventListener('click', (e) => {
    if (e.target.closest('[data-open-settings]')) { openSettings(e.target.closest('[data-open-settings]').dataset.openSettings || 'prices'); return; }
    const h = e.target.closest('[data-wish]');
    if (h) { e.stopPropagation(); toggleWish(h.dataset.wish, h); return; }
    const c = e.target.closest('[data-deal]');
    if (c) openDeal(c.dataset.deal);
  });
  $('#dm-offers').addEventListener('click', (e) => {
    const b = e.target.closest('[data-url]');
    if (b) api('open_url', b.dataset.url);
  });
  $('#dm-links').addEventListener('click', (e) => {
    const b = e.target.closest('[data-url]');
    if (b) api('open_url', b.dataset.url);
  });
  $('#deal-modal').addEventListener('click', (e) => { if (e.target.closest('[data-open-settings]')) openSettings('pc'); });
  $('#dm-wish').onclick = () => toggleWish($('#deal-modal').dataset.key, $('#dm-wish'));
}

/* ======================================================================= Einstellungen & Modals */
function showSettingsTab(tab) {
  document.querySelectorAll('#set-tabs [data-tab]').forEach((x) => x.classList.toggle('on', x.dataset.tab === tab));
  document.querySelectorAll('.set-pane').forEach((p) => { p.hidden = p.dataset.pane !== tab; });
}

async function openSettings(tab) {
  const s = await ensureSettings();
  $('#set-country').value = s.country || 'DE';
  $('#set-key').value = s.itadKey || '';
  $('#set-sgdb').value = s.sgdbKey || '';
  $('#set-cs').checked = s.cheapshark !== false;
  $('#set-min').checked = !!s.minimizeOnLaunch;
  $('#set-notify').checked = s.notifications !== false;
  $('#set-free').checked = s.notifyFree !== false;
  renderSwatches();
  $('#set-auto').checked = !!s.autostart;
  $('#set-version').textContent = 'Lumen ' + (s.version || '');
  ownedInfo = await api('owned_status').catch(() => ownedInfo);
  renderAccounts();
  await loadSystem();
  const o = state.system?.override || {};
  $('#sys-gpu').value = o.gpu || ''; $('#sys-cpu').value = o.cpu || ''; $('#sys-ram').value = o.ram_gb || '';
  $('#set-error').hidden = true;
  showSettingsTab(typeof tab === 'string' ? tab : 'general');
  showEl($('#settings-modal'));
}

async function saveSettings() {
  const btn = $('#set-save');
  btn.disabled = true; btn.textContent = 'Prüfe …';
  const before = JSON.stringify(state.system?.override || {});
  const sysRes = await api('system_set_override', { gpu: $('#sys-gpu').value, cpu: $('#sys-cpu').value, ram_gb: $('#sys-ram').value ? +$('#sys-ram').value : null });
  state.system = sysRes;
  if (JSON.stringify(sysRes.override || {}) !== before) { for (const k in perfCache) delete perfCache[k]; }
  const res = await api('save_settings', { itadKey: $('#set-key').value, sgdbKey: $('#set-sgdb').value, country: $('#set-country').value, cheapshark: $('#set-cs').checked, minimizeOnLaunch: $('#set-min').checked, notifications: $('#set-notify').checked, notifyFree: $('#set-free').checked, autostart: $('#set-auto').checked });
  btn.disabled = false; btn.textContent = 'Speichern';
  if (!res.ok) {
    $('#set-error').textContent = res.error; $('#set-error').hidden = false;
    showSettingsTab(/SteamGridDB/.test(res.error) ? 'images' : 'prices');
    $('#set-error').hidden = false;
    return;
  }
  state.settings = res;
  if (shop.started) { api('deals_sources').then((l) => { shop.srcList = l || []; renderSources(); }).catch(() => {}); }
  shop.status = {};
  closeModal($('#settings-modal'));
  toast('Einstellungen gespeichert', 'gear');
  if (shop.started) { renderFilters(); renderSources(); loadFree(); runSearch(); }
}

function closeModal(m) { hideAnimated(m); }

async function loadSystem() {
  state.system = await api('system_info').catch(() => null);
  renderSystemBox();
  return state.system;
}

function renderSystemBox() {
  const s = state.system;
  const box = $('#sys-box');
  if (!box) return;
  if (!s) { box.innerHTML = ''; return; }
  const p = s.profile || {};
  const item = (label, val, score) => `<div class="sys-item"><span>${label}</span><b>${esc(val || 'nicht erkannt')}</b>${score === null || score === undefined ? (val ? '<em>nicht in der Datenbank – bitte unten genauer angeben</em>' : '') : ''}</div>`;
  box.innerHTML = item('Grafikkarte', p.gpu, p.gpu_score) + item('Prozessor', p.cpu, p.cpu_score) + item('Arbeitsspeicher', p.ram_gb ? p.ram_gb + ' GB' : null, p.ram_gb ? 1 : null);
  const note = $('#sys-note');
  if (note) note.textContent = p.gpu ? `${p.gpu} · ${p.cpu || ''}` : '';
}

/* ======================================================================= Wunschliste */
async function loadWishlist() {
  const res = await api('wishlist');
  wish.items = res.items || [];
  wish.checking = res.checking;
  wish.keys = new Set(wish.items.map((w) => w.key));
  wish.loaded = true;
}

function setWishBtn(key) {
  const on = wish.keys.has(key);
  const b = $('#dm-wish');
  b.classList.toggle('on', on);
  b.querySelector('.wl').textContent = on ? 'Auf der Wunschliste' : 'Merken';
}

async function toggleWish(key, btn) {
  const preview = findDealPreview(key);
  const res = await api('wishlist_toggle', key, preview && preview.title ? preview : null);
  if (!res.ok) { toast(res.error, 'alert', true); return; }
  if (res.on) wish.keys.add(key); else wish.keys.delete(key);
  document.querySelectorAll(`[data-wish="${CSS.escape(key)}"]`).forEach((h) => { h.classList.toggle('on', res.on); if (res.on) pop(h); });
  if ($('#deal-modal').dataset.key === key) { setWishBtn(key); if (res.on) pop($('#dm-wish')); }
  toast(res.on ? `${preview.title || 'Spiel'} ist auf deiner Wunschliste` : 'Von der Wunschliste entfernt', 'heart');
  await loadWishlist();
  renderNav();
  if (state.view === 'wishlist') renderWishlist();
}

function sparkline(hist) {
  if (!hist || hist.length < 2) return '<span class="spark-empty">Verlauf folgt</span>';
  const vals = hist.map((h) => h[1]);
  const min = Math.min(...vals), max = Math.max(...vals);
  const w = 120, h = 34, pad = 3;
  const pts = vals.map((v, i) => [pad + (i / (vals.length - 1)) * (w - pad * 2), max === min ? h / 2 : pad + (1 - (v - min) / (max - min)) * (h - pad * 2)]);
  const d = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join('');
  const down = vals[vals.length - 1] < vals[0];
  const last = pts[pts.length - 1];
  return `<svg class="spark ${down ? 'down' : ''}" viewBox="0 0 ${w} ${h}"><path d="${d}" pathLength="1"/><circle cx="${last[0]}" cy="${last[1]}" r="2.6"/></svg>`;
}

function renderWishlist() {
  if (!wish.loaded) { loadWishlist().then(renderWishlist); return; }
  const items = wish.items;
  const cur = items.find((w) => w.best)?.best?.currency || state.settings?.currency || 'EUR';
  $('#wish-count').textContent = items.length ? `${items.length} ${items.length === 1 ? 'Spiel' : 'Spiele'}` : '';
  const checked = Math.max(0, ...items.map((w) => w.checked || 0));
  $('#wish-checked').textContent = wish.checking ? 'Prüfe Preise …' : (checked ? `Geprüft: ${timeAgo(checked).replace('Vor', 'vor')}` : '');
  $('#wish-refresh').classList.toggle('spin', wish.checking);
  const hits = items.filter((w) => w.hit).length;
  const sum = items.reduce((a, w) => a + (w.best?.price || 0), 0);
  const saved = items.reduce((a, w) => a + (w.best && w.best.regular > w.best.price ? w.best.regular - w.best.price : 0), 0);
  $('#wish-stats').innerHTML = `
    <div class="stat"><b>${items.length}</b><span>Spiele</span></div>
    <div class="stat ${hits ? 'hit' : ''}"><b>${hits}</b><span>Wunschpreis erreicht</span></div>
    <div class="stat"><b>${fmtPrice(sum || null, cur)}</b><span>Alles zusammen</span></div>
    <div class="stat"><b>${fmtPrice(saved || null, cur)}</b><span>gespart ggü. Normalpreis</span></div>`;
  $('#wish-empty').hidden = items.length > 0;
  const list = $('#wish-list');
  const rows = items.map((w) => {
    const b = w.best;
    const row = document.createElement('div');
    row.className = 'wish-row' + (w.hit ? ' hit' : '');
    row.dataset.key = w.key;
    const img = document.createElement('div');
    img.className = 'wish-img';
    img.appendChild(tileFor(w.title));
    if (w.images?.length) { const i = document.createElement('img'); i.alt = ''; img.appendChild(i); loadArt(i, w.images); }
    row.appendChild(img);
    const change = w.change;
    row.insertAdjacentHTML('beforeend', `
      <div class="wish-main">
        <b>${esc(w.title)}</b>
        <div class="wish-sub">${w.hit ? '<span class="hit-pill">Wunschpreis erreicht!</span>' : ''}${(w.tags || []).slice(0, 3).map((t) => `<span class="pill">${esc(tagLabel(t))}</span>`).join('')}<span>seit ${esc(new Date((w.added || 0) * 1000).toLocaleDateString('de-DE', { day: 'numeric', month: 'short' }))}</span></div>
      </div>
      <div class="wish-spark" title="Preisverlauf">${sparkline(w.history)}</div>
      <div class="wish-price">
        ${b ? `<span class="price ${b.price === 0 ? 'free' : ''}">${b.approx ? '≈ ' : ''}${fmtPrice(b.price, b.currency)}</span>` : '<span class="noprice">Kein Preis</span>'}
        <span class="wish-meta">${b ? `${b.cut > 0 ? `<span class="cutpill">−${b.cut}%</span>` : ''}${esc(b.shop)}` : ''}</span>
        ${change ? `<span class="delta ${change < 0 ? 'down' : 'up'}">${change < 0 ? '▼' : '▲'} ${fmtPrice(Math.abs(change), b?.currency)} seit gemerkt</span>` : ''}
      </div>
      <label class="wish-target"><span>Wunschpreis</span>
        <span class="target-input"><input type="number" min="0" step="0.5" inputmode="decimal" placeholder="–" value="${w.target ?? ''}" data-target="${esc(w.key)}"><em>${CURRENCY_SIGN[b?.currency || cur] || '€'}</em></span>
      </label>
      <div class="wish-actions">
        ${b?.url ? `<button class="go" data-url="${esc(b.url)}">Zum Shop ${icon('external')}</button>` : ''}
        <button class="icon-btn" data-compare="${esc(w.key)}" title="Alle Preise vergleichen">${icon('tag')}</button>
        <button class="icon-btn danger" data-unwish="${esc(w.key)}" title="Entfernen">${icon('trash')}</button>
      </div>`);
    return row;
  });
  fillGrid(list, rows);
}

function bindWishEvents() {
  $('#wish-refresh').onclick = async () => {
    await api('wishlist_refresh');
    wish.checking = true; renderWishlist();
    toast('Prüfe alle Preise … das dauert einen Moment', 'refresh');
  };
  const doImport = async (steamid) => {
    const btn = $('#wish-import');
    btn.classList.add('spin'); btn.disabled = true;
    toast('Hole deine Steam-Wunschliste …', 'download');
    const r = await api('wishlist_import_steam', steamid || null).catch((err) => ({ ok: false, error: String(err) }));
    btn.classList.remove('spin'); btn.disabled = false;
    if (!r.ok) {
      $('#wish-import-msg').textContent = r.error;
      $('#wish-import-row').hidden = !r.needId;
      if (!r.needId) toast(r.error, 'alert', true);
      return;
    }
    $('#wish-import-row').hidden = true;
    toast(r.added ? `${r.added} Spiele von Steam übernommen – Preise werden geprüft` : 'Alle Spiele deiner Steam-Wunschliste sind schon drauf', 'heart');
    await loadWishlist(); wish.checking = r.added > 0; renderNav(); animateNext = true; renderWishlist(); animateNext = false;
  };
  $('#wish-import').onclick = () => doImport();
  $('#wish-import2').onclick = () => doImport();
  $('#wish-import-row').addEventListener('submit', (e) => { e.preventDefault(); doImport($('#wish-steamid').value); });
  $('#wish-goshop').onclick = () => { state.view = 'shop'; viewTransition(); render(); animateNext = false; };
  const list = $('#wish-list');
  list.addEventListener('click', async (e) => {
    const go = e.target.closest('[data-url]');
    if (go) { api('open_url', go.dataset.url); return; }
    const un = e.target.closest('[data-unwish]');
    if (un) {
      const row = un.closest('.wish-row');
      row.classList.add('leaving');
      await new Promise((r) => setTimeout(r, reduceMotion ? 0 : 260));
      await api('wishlist_toggle', un.dataset.unwish, null);
      await loadWishlist(); renderNav(); animateNext = false; renderWishlist();
      return;
    }
    const cmp = e.target.closest('[data-compare]');
    if (cmp) {
      const w = wish.items.find((x) => x.key === cmp.dataset.compare);
      if (!shop.data) shop.data = { results: [] };
      if (!findDealPreview(w.key).title) shop.data.results.push({ key: w.key, title: w.title, images: w.images, tags: w.tags, best: w.best });
      await api('deals_search', { query: w.title, scope: 'shops' }).catch(() => null);
      openDeal(w.key);
    }
  });
  list.addEventListener('change', async (e) => {
    const inp = e.target.closest('[data-target]');
    if (!inp) return;
    const updated = await api('wishlist_set_target', inp.dataset.target, inp.value === '' ? null : inp.value);
    const i = wish.items.findIndex((w) => w.key === inp.dataset.target);
    if (updated && i >= 0) wish.items[i] = updated;
    if (updated?.hit) toast(`${updated.title}: Wunschpreis schon erreicht!`, 'heart');
    animateNext = false; renderWishlist(); renderNav();
  });
}

window.lumenWish = async (alerts) => {
  await loadWishlist();
  renderNav();
  if (state.view === 'wishlist') { animateNext = false; renderWishlist(); }
  for (const a of alerts || []) {
    if (a.type === 'target') toast(`🎯 ${a.title}: Wunschpreis erreicht – ${fmtPrice(a.price, a.currency)} bei ${a.shop}`, 'heart');
    else toast(`${a.title} ist günstiger: ${fmtPrice(a.price, a.currency)} statt ${fmtPrice(a.old, a.currency)}`, 'tag');
  }
};

/* ======================================================================= Updates */
const upd = { info: null, remote: null };

function updStatus(html, cls = '') {
  const el = $('#upd-status');
  el.className = 'upd-status ' + cls;
  el.innerHTML = html;
  el.hidden = !html;
  hydrateIcons(el);
}

async function openUpdates() {
  upd.info = await api('update_info');
  $('#upd-current').textContent = 'Version ' + upd.info.version;
  $('#upd-repo').value = upd.info.repo || '';
  if (upd.remote?.newer) showRemote(upd.remote); else updStatus('');
  $('#upd-zip').innerHTML = upd.info.installed ? '<span data-icon="folder"></span>Update aus Lumen-Setup.exe …' : '<span data-icon="folder"></span>Update aus ZIP installieren …';
  hydrateIcons($('#upd-zip'));
  if (upd.info.frozen && !upd.info.installed) updStatus('Du nutzt eine selbst gebaute EXE. Am einfachsten: <b>Lumen-Setup.exe</b> von GitHub installieren – dann kommen Updates per Knopfdruck.', 'bad');
  showEl($('#update-modal'));
}

function showReady(r) {
  const same = !r.newer;
  updStatus(`
    <div><b>Version ${esc(r.version)}</b> ist bereit zur Installation.</div>
    <div class="notes">${r.version === 'aus Datei' ? 'Der Installer ersetzt Lumen und startet es neu – deine Bibliothek und Einstellungen bleiben erhalten.' : same ? `Achtung: Das ist nicht neuer als deine Version (${esc(r.current)}). Du kannst sie trotzdem installieren.` : `Von ${esc(r.current)} auf ${esc(r.version)} – deine Bibliothek, Favoriten und Einstellungen bleiben erhalten.`}</div>
    <button type="button" class="btn-primary" id="upd-install"><span data-icon="download"></span>Jetzt installieren &amp; neu starten</button>`, same ? '' : 'good');
  $('#upd-install').onclick = installUpdate;
}

function showRemote(r) {
  if (!r.newer) { updStatus(`Du hast die neueste Version (<b>${esc(r.current)}</b>).`, 'good'); return; }
  updStatus(`
    <div><b>Version ${esc(r.version)}</b> ist verfügbar (du hast ${esc(r.current)}).</div>
    ${(r.changes || []).length ? `<div class="notes news-list">${changesHtml(r.changes)}</div>` : r.notes ? `<div class="notes">${esc(r.notes)}</div>` : ''}
    <button type="button" class="btn-primary" id="upd-get"><span data-icon="download"></span>Herunterladen &amp; installieren</button>`, 'good');
  $('#upd-get').onclick = async (e) => {
    e.currentTarget.disabled = true; e.currentTarget.textContent = 'Lade herunter …';
    const res = await api('update_download');
    if (!res.ok) { showUpdateError(res); return; }
    installUpdate();
  };
}

function showUpdateError(r) {
  updStatus(`<div>${esc(r.error)}</div>
    ${r.browserUrl ? `<div class="notes">Kein Problem: Lade das Update über deinen Browser herunter und installiere es dann mit dem Knopf oben (${upd.info?.installed ? 'Lumen-Setup.exe' : 'ZIP'}).</div>
    <button type="button" class="btn-primary" id="upd-browser"><span data-icon="globe"></span>Update im Browser herunterladen</button>` : ''}`, 'bad');
  $('#upd-browser')?.addEventListener('click', () => api('open_url', r.browserUrl));
}

async function installUpdate() {
  updStatus('<div class="loading-row" style="padding:10px"><div class="spinner"></div>Update wird installiert …</div>');
  $('#upd-actions').hidden = true;
  const res = await api('update_install');
  $('#upd-actions').hidden = false;
  if (!res.ok) { updStatus(esc(res.error), 'bad'); return; }
  updStatus(`<b>Fertig!</b> Version ${esc(res.version)} ist installiert. Lumen startet gleich neu …`, 'good');
  $('#upd-dot').hidden = true;
}

async function autoCheckUpdates() {
  const info = await api('update_info').catch(() => null);
  if (!info || !info.repo || (info.frozen && !info.installed)) return;
  const r = await api('update_check').catch(() => null);
  if (r && r.ok && r.newer) {
    const known = upd.remote?.version === r.version;
    upd.remote = r;
    $('#upd-dot').hidden = false;
    if (!known) toast(`Update auf Version ${r.version} verfügbar – unten links auf Updates`, 'download');
  }
}

function bindUpdateEvents() {
  $('#btn-update').onclick = openUpdates;
  $('#upd-zip').onclick = async () => {
    const r = await api('update_pick_zip');
    if (!r) return;
    if (!r.ok) { updStatus(esc(r.error), 'bad'); return; }
    showReady(r);
  };
  $('#upd-check').onclick = async (e) => {
    if (!$('#upd-repo').value.trim()) { $('#upd-adv').open = true; $('#upd-repo').focus(); updStatus('Trag unten dein GitHub-Repo ein, dann kann Lumen dort nach Updates suchen. Ohne Repo: neue ZIP oben auswählen.'); return; }
    const btn = e.currentTarget; btn.disabled = true;
    updStatus('<div class="loading-row" style="padding:10px"><div class="spinner"></div>Suche nach Updates …</div>');
    const r = await api('update_check');
    btn.disabled = false;
    if (!r.ok) { showUpdateError(r); return; }
    upd.remote = r;
    $('#upd-dot').hidden = !r.newer;
    showRemote(r);
  };
  $('#upd-repo-save').onclick = async () => {
    await api('update_set_repo', $('#upd-repo').value);
    toast('GitHub-Repo gespeichert', 'download');
    $('#upd-check').click();
  };
}

/* ======================================================================= Akzentfarbe */
const ACCENTS = { lila: ['#8b7bff', '#5ad1ff'], blau: ['#4f8bff', '#5ad1ff'], gruen: ['#2fd17c', '#a3e635'], rot: ['#ff5d6c', '#ffb35a'], orange: ['#ff9a3d', '#ffd25e'], pink: ['#ff5d8f', '#b57cf0'] };
function applyAccent(name) {
  const [a, b] = ACCENTS[name] || ACCENTS.lila;
  const root = document.documentElement.style;
  root.setProperty('--accent', a);
  root.setProperty('--accent-2', b);
}
function renderSwatches() {
  const cur = loadPref('accent', 'lila');
  $('#swatches').innerHTML = Object.entries(ACCENTS).map(([k, [a, b]]) => `<button type="button" class="swatch ${k === cur ? 'on' : ''}" data-accent="${k}" title="${k}" style="background:linear-gradient(135deg, ${a}, ${b})"></button>`).join('');
}
applyAccent(loadPref('accent', 'lila'));

/* ======================================================================= Screenshots */
const lb = { list: [], i: 0 };
function galleryHtml(shots) {
  if (!shots || !shots.length) return '';
  return `<div class="gallery-strip">${shots.map((s, i) => `<button class="shot" data-shot="${i}"><img loading="lazy" src="${esc(s.thumb || s.full)}" alt=""></button>`).join('')}</div>`;
}
function bindGallery(container, shots) {
  container.querySelectorAll('[data-shot]').forEach((b) => (b.onclick = (e) => { e.stopPropagation(); openLightbox(shots, +b.dataset.shot); }));
}
function openLightbox(list, i) {
  lb.list = list; lb.i = i;
  showShot();
  showEl($('#lightbox'));
}
function showShot() {
  const s = lb.list[lb.i];
  if (!s) return;
  const img = $('#lb-img');
  img.classList.remove('in'); void img.offsetWidth;
  img.src = s.full || s.thumb;
  img.classList.add('in');
  $('#lb-count').textContent = `${lb.i + 1} / ${lb.list.length}`;
}
function stepShot(d) { lb.i = (lb.i + d + lb.list.length) % lb.list.length; showShot(); }

/* ======================================================================= Was ist neu */
function changesHtml(changes) {
  return (changes || []).map(([ver, points]) => `<div class="news-ver"><b>Version ${esc(ver)}</b><ul>${points.map((p) => `<li>${esc(p)}</li>`).join('')}</ul></div>`).join('');
}
function showWelcome() {
  const vis = state.games.filter((g) => !g.hidden);
  const stores = [...new Set(vis.map((g) => (SOURCES[g.source] || SOURCES.manual).label))];
  $('#news-title').textContent = 'Willkommen bei Lumen';
  $('#news-list').innerHTML = `
    <div class="news-ver"><b>${vis.length ? `${vis.length} Spiele gefunden` : 'Noch keine Spiele gefunden'}</b><ul>
      <li>${stores.length ? `Aus ${esc(stores.join(', '))} – Cover laden im Hintergrund nach.` : 'Über das + unten links kannst du jede .exe hinzufügen.'}</li></ul></div>
    <div class="news-ver"><b>Gut zu wissen</b><ul>
      <li><kbd>Strg K</kbd> sucht, <kbd>F11</kbd> startet den Großbild-Modus, <kbd>?</kbd> zeigt alle Tastenkürzel</li>
      <li>Fenster an den Rand ziehen zum Andocken, an den oberen Rand für Vollbild</li>
      <li>Im Preisvergleich auf das Herz tippen – die Wunschliste meldet Preisstürze</li></ul></div>
    <div class="news-ver"><b>Optional (kostenlos)</b><ul>
      <li><button type="button" class="link-btn" data-welcome-tab="images">SteamGridDB-Key</button> für Cover zu wirklich jedem Spiel</li>
      <li><button type="button" class="link-btn" data-welcome-tab="prices">IsThereAnyDeal-Key</button> für 50+ weitere Shops mit Euro-Preisen</li></ul></div>`;
  $('#news-list').querySelectorAll('[data-welcome-tab]').forEach((b) => (b.onclick = () => { hideAnimated($('#news-modal')); openSettings(b.dataset.welcomeTab); }));
  showEl($('#news-modal'));
}

async function showWhatsNew() {
  const r = await api('whats_new').catch(() => null);
  if (r && r.first) { showWelcome(); return; }
  if (!r || !r.show || !(r.changes || []).length) return;
  $('#news-title').textContent = `Neu in Lumen ${r.version}`;
  $('#news-list').innerHTML = changesHtml(r.changes);
  showEl($('#news-modal'));
}

/* ======================================================================= Sammlungen */
async function loadCollections() {
  collections = await api('collections').catch(() => []) || [];
}

function askName(title, value, okLabel) {
  return new Promise((resolve) => {
    const m = $('#prompt-modal');
    $('#prompt-title').textContent = title;
    $('#prompt-ok').textContent = okLabel || 'OK';
    const inp = $('#prompt-input');
    inp.value = value || '';
    showEl(m);
    setTimeout(() => { inp.focus(); inp.select(); }, 30);
    const done = (v) => { $('#prompt-form').onsubmit = null; m.onmousedown = null; m._cancel = null; closeModal(m); resolve(v); };
    m._cancel = () => done(null);
    $('#prompt-form').onsubmit = (e) => { e.preventDefault(); done(inp.value.trim()); };
    m.onmousedown = (e) => { if (e.target === m || e.target.closest('[data-close]')) done(null); };
  });
}

async function newCollection(gid) {
  const name = await askName('Neue Sammlung', '', 'Anlegen');
  if (!name) return;
  const r = await api('collection_create', name, gid || null);
  if (!r.ok) { toast(r.error, 'alert', true); return; }
  collections = r.collections;
  await refreshLibraryData();
  toast(gid ? `Zu „${name}“ hinzugefügt` : `Sammlung „${name}“ angelegt`, 'folder2');
}

async function refreshLibraryData() {
  const res = await api('get_library');
  state.games = res.games || [];
  animateNext = false; render();
  if (state.detail) { const g = findGame(state.detail); if (g) updateDetailMeta(g); }
}

function openCollectionMenu(g, x, y) {
  const m = $('#menu');
  m.innerHTML = '';
  for (const c of collections) {
    const on = (findGame(g.id)?.collections || []).includes(c.id);
    const b = document.createElement('button');
    b.innerHTML = `${icon(on ? 'check' : 'folder')}<span>${esc(c.name)}</span>`;
    b.onclick = async () => {
      closeMenu();
      const r = await api('collection_toggle', c.id, g.id);
      collections = r.collections || collections;
      await refreshLibraryData();
      toast(r.on ? `Zu „${c.name}“ hinzugefügt` : `Aus „${c.name}“ entfernt`, 'folder2');
    };
    m.appendChild(b);
  }
  if (collections.length) m.insertAdjacentHTML('beforeend', '<hr>');
  const nb = document.createElement('button');
  nb.innerHTML = `${icon('plus')}<span>Neue Sammlung …</span>`;
  nb.onclick = () => { closeMenu(); newCollection(g.id); };
  m.appendChild(nb);
  m.hidden = false;
  const r = m.getBoundingClientRect();
  m.style.left = Math.min(x, innerWidth - r.width - 10) + 'px';
  m.style.top = Math.min(y, innerHeight - r.height - 10) + 'px';
}

/* ======================================================================= Großbild-Modus */
function toggleCouch() {
  const on = !document.body.classList.contains('couch');
  document.body.classList.toggle('couch', on);
  api('win_fullscreen').catch(() => {});
  if (on && !['home', 'all', 'favorites', 'recent', 'backlog'].includes(state.view)) goView('all');
  setTimeout(() => { movePill(); moveFocus('down'); }, 350);
  toast(on ? 'Großbild-Modus – F11 zum Beenden' : 'Großbild-Modus beendet', 'gamepad');
}

/* ======================================================================= Zufallsspiel */
function randomGame() {
  const pool = state.games.filter((g) => !g.hidden);
  if (!pool.length) { toast('Noch keine Spiele in der Bibliothek', 'alert', true); return; }
  // wenig gespielte Spiele bekommen eine höhere Chance
  const weights = pool.map((g) => 1 / (1 + (g.playtime || 0) / 600));
  let r = Math.random() * weights.reduce((a, b) => a + b, 0);
  const pick = pool.find((g, i) => (r -= weights[i]) <= 0) || pool[0];
  openDetail(pick);
}

/* ======================================================================= Navigation mit Pfeiltasten & Controller */
const NAV_SELECTOR = '.card, .lrow, .deal, .wide, .nav-item';

function navTargets() {
  const scope = !$('#deal-modal').hidden || !$('#settings-modal').hidden ? null : state.detail ? $('#detail') : document;
  if (!scope) return [];
  const sel = state.detail ? '#d-play, #d-fav, #d-more, #d-close' : NAV_SELECTOR;
  return [...scope.querySelectorAll(sel)].filter((el) => el.offsetParent !== null && !el.closest('[hidden]'));
}

function moveFocus(dir) {
  const items = navTargets();
  if (!items.length) return;
  const cur = document.activeElement && items.includes(document.activeElement) ? document.activeElement : null;
  if (!cur) { (items.find((el) => el.matches('.card, .lrow, .deal, .wide')) || items[0]).focus(); return; }
  const r0 = cur.getBoundingClientRect();
  const c0 = { x: r0.left + r0.width / 2, y: r0.top + r0.height / 2 };
  let best = null, bestScore = Infinity;
  for (const el of items) {
    if (el === cur) continue;
    const r = el.getBoundingClientRect();
    const c = { x: r.left + r.width / 2, y: r.top + r.height / 2 };
    const dx = c.x - c0.x, dy = c.y - c0.y;
    const ok = { left: dx < -4, right: dx > 4, up: dy < -4, down: dy > 4 }[dir];
    if (!ok) continue;
    const main = dir === 'left' || dir === 'right' ? Math.abs(dx) : Math.abs(dy);
    const cross = dir === 'left' || dir === 'right' ? Math.abs(dy) : Math.abs(dx);
    const score = main + cross * 2.2;
    if (score < bestScore) { bestScore = score; best = el; }
  }
  if (best) { best.focus({ preventScroll: true }); best.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }
}

const pad = { active: false, prev: [], lastMove: 0 };
function pollGamepad() {
  const gp = [...(navigator.getGamepads ? navigator.getGamepads() : [])].find(Boolean);
  if (!gp) { pad.active = false; return; }
  const pressed = gp.buttons.map((b) => b.pressed);
  const edge = (i) => pressed[i] && !pad.prev[i];
  const now = performance.now();
  const ax = gp.axes[0] || 0, ay = gp.axes[1] || 0;
  const dir = pressed[12] || ay < -0.6 ? 'up' : pressed[13] || ay > 0.6 ? 'down' : pressed[14] || ax < -0.6 ? 'left' : pressed[15] || ax > 0.6 ? 'right' : null;
  if (dir && now - pad.lastMove > (pad.held ? 120 : 260)) { pad.held = pad.lastDir === dir; pad.lastDir = dir; pad.lastMove = now; moveFocus(dir); }
  if (!dir) { pad.held = false; pad.lastDir = null; }
  if (edge(0)) { // A
    if (state.detail && document.activeElement === document.body) launch(state.detail);
    else document.activeElement?.click();
  }
  if (edge(1)) document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' })); // B
  if (edge(3) && state.detail) toggleFavorite(state.detail); // Y
  if (edge(4) || edge(5)) { // LB / RB: Ansicht wechseln
    const order = ['home', 'all', 'favorites', 'shop', 'wishlist'];
    const i = Math.max(0, order.indexOf(state.view));
    goView(order[(i + (edge(5) ? 1 : order.length - 1)) % order.length]);
    setTimeout(() => moveFocus('down'), 380);
  }
  if (edge(9)) goView('home'); // Start
  if (edge(8)) toggleCouch(); // Select/View: Großbild-Modus
  pad.prev = pressed;
  requestAnimationFrame(pollGamepad);
}
window.addEventListener('gamepadconnected', (e) => {
  toast(`Controller verbunden: ${e.gamepad.id.replace(/\s*\(.*\)/, '').slice(0, 40)}`, 'gamepad');
  if (!pad.active) { pad.active = true; requestAnimationFrame(pollGamepad); }
});

/* ======================================================================= Start */
async function load() {
  renderSkeleton();
  try {
    const res = await api('get_library');
    state.games = res.games || [];
  } catch (err) {
    console.error(err);
    toast('Bibliothek konnte nicht geladen werden', 'alert', true);
  }
  animateNext = true;
  render();
  animateNext = false;
}

/* ======================================================================= Plugins */
const plug = { data: null, loading: false, ui: {}, lastJson: {}, timer: null, running: [], busy: null, open: {}, cur: null };

async function loadPlugins(refresh = false) {
  const res = await api('plugins_overview', refresh).catch(() => null);
  if (res) plug.data = res;
  renderNav();
  return res;
}

function stopPluginPoll() { clearInterval(plug.timer); plug.timer = null; }

function renderPlugins() {
  if (!plug.data) { $('#plugins-body').innerHTML = '<div class="loading-row" style="padding:60px"><div class="spinner"></div>Lade Plugins …</div>'; loadPlugins().then(() => { if (state.view === 'plugins' || state.view.startsWith('plugin:')) renderPlugins(); }); return; }
  if (state.view.startsWith('plugin:')) { renderPluginPage(state.view.slice(7)); return; }
  stopPluginPoll();
  const { installed = [], available = [] } = plug.data;
  const card = (p) => `
    <div class="plug-card ${p.installed && !p.enabled ? 'off' : ''}" style="--pc:${esc(p.color || 'var(--accent)')}">
      <div class="plug-ico">${icon(p.icon || 'plug')}</div>
      <div class="plug-main">
        <div class="plug-title"><b>${esc(p.name)}</b><span class="plug-ver">v${esc(p.version || '?')}</span>${(p.tags || []).map((t) => `<span class="plug-tag">${esc(t)}</span>`).join('')}</div>
        <p>${esc(p.summary || '')}</p>
        ${p.error ? `<p class="bad">Fehler: ${esc(p.error)}</p>` : ''}
      </div>
      <div class="plug-actions">
        ${p.installed ? `
          ${p.update ? `<button class="btn-primary sm" data-plug-install="${p.id}">${icon('download')}Update auf ${esc(p.update)}</button>` : ''}
          ${p.enabled && p.loaded ? `<button class="btn-ghost sm" data-goto-plugin="${p.id}">Öffnen</button>` : ''}
          <button type="button" class="switch ${p.enabled ? 'on' : ''}" data-plug-toggle="${p.id}" title="${p.enabled ? 'Ausschalten' : 'Einschalten'}"><i></i></button>
          <button class="icon-btn sm" data-plug-remove="${p.id}" title="Entfernen">${icon('trash')}</button>`
        : `<button class="btn-primary sm" data-plug-install="${p.id}" ${plug.busy === p.id ? 'disabled' : ''}>${plug.busy === p.id ? '<span class="spinner sm"></span>Installiere …' : icon('download') + 'Installieren'}</button>`}
      </div>
    </div>`;
  $('#plugins-body').innerHTML = `
    <div class="plug-hero">
      <div><span class="eyebrow">Erweiterungen</span><h1>Plugins</h1>
      <p>Mach Lumen zu deinem Launcher: Plugins fügen neue Funktionen hinzu und lassen sich jederzeit an- und ausschalten oder wieder entfernen. Alle Plugins kommen geprüft aus dem offiziellen Lumen-Repository.</p></div>
      <button class="btn-ghost sm" id="plug-refresh">${icon('refresh')}Katalog aktualisieren</button>
    </div>
    <div class="section-head"><h2>Installiert</h2><span class="count">${installed.length || ''}</span></div>
    ${installed.length ? `<div class="plug-list">${installed.map(card).join('')}</div>` : '<div class="plug-empty">Noch keine Plugins installiert – such dir unten eins aus.</div>'}
    <div class="section-head"><h2>Verfügbar</h2><span class="count">${available.length || ''}</span></div>
    ${available.length ? `<div class="plug-list">${available.map(card).join('')}</div>` : '<div class="plug-empty">Du hast schon alle Plugins installiert. Neue kommen mit Lumen-Updates dazu.</div>'}`;
}

function renderPluginPage(pid) {
  const p = (plug.data?.installed || []).find((x) => x.id === pid);
  if (!p || !p.enabled) { state.view = 'plugins'; render(); return; }
  $('#plugins-body').innerHTML = `
    <div class="plug-page-head" style="--pc:${esc(p.color || 'var(--accent)')}">
      <div class="plug-ico lg">${icon(p.icon || 'plug')}</div>
      <div><h1>${esc(p.name)}</h1><p>${esc(p.summary || '')}</p></div>
      <button class="icon-btn sm" data-view-go="plugins" title="Plugins verwalten">${icon('gear')}</button>
    </div>
    <div class="plug-blocks" id="plug-blocks"><div class="loading-row" style="padding:40px"><div class="spinner"></div>Lade …</div></div>`;
  plug.lastJson[pid] = null;
  loadPluginUi(pid);
  stopPluginPoll();
  plug.timer = setInterval(() => { if (state.view === 'plugin:' + pid && !document.hidden) loadPluginUi(pid); }, 3000);
}

async function loadPluginUi(pid) {
  const res = await api('plugin_ui', pid).catch((e) => ({ ok: false, error: String(e) }));
  if (state.view !== 'plugin:' + pid) return;
  const box = $('#plug-blocks');
  if (!box) return;
  const json = JSON.stringify(res);
  if (json === plug.lastJson[pid]) return;
  const focused = document.activeElement;
  if (focused && box.contains(focused) && focused.matches('input, select')) return; // nicht beim Tippen überschreiben
  plug.lastJson[pid] = json;
  plug.cur = pid;
  box.innerHTML = res.ok ? res.blocks.map(pluginBlock).join('') : `<div class="plug-notice bad"><b>Das Plugin hat einen Fehler</b><p>${esc(res.error)}</p></div>`;
  box.dataset.pid = pid;
}

function pluginBlock(b, i) {
  const opt = (o, v) => `<option value="${esc(o.value)}" ${String(o.value) === String(v ?? '') ? 'selected' : ''}>${esc(o.label)}</option>`;
  const btn = (x) => `<button type="button" class="${x.primary ? 'btn-primary' : 'btn-ghost'} sm" data-pa="${esc(x.action)}" data-payload='${esc(JSON.stringify(x.payload ?? null))}'>${x.icon ? icon(x.icon) : ''}${esc(x.label)}</button>`;
  switch (b.type) {
    case 'status':
      return `<div class="plug-stats">${b.items.map((x) => `
        <div class="pstat ${x.tone || ''}">
          <div class="pstat-top">${icon(x.icon || 'gauge')}<span>${esc(x.label)}</span></div>
          <b>${esc(x.value)}</b>${x.sub ? `<small>${esc(x.sub)}</small>` : ''}
          ${x.swatch ? `<div class="pswatch" style="background:${grad(x.swatch)}"></div>` : ''}
          ${x.meter !== undefined ? `<div class="pmeter"><i style="width:${Math.round(x.meter)}%"></i></div>` : ''}
          ${x.spark && x.spark.length > 2 ? sparkSvg(x.spark, 'pspark') : ''}
        </div>`).join('')}</div>`;
    case 'sensors': {
      const fmt = (v, u) => v === null || v === undefined ? '–' : `${u === 'RPM' ? Math.round(v) : String(Math.round(v * 10) / 10).replace('.', ',')}${u === 'RPM' ? ' RPM' : u === '%' ? ' %' : ' °C'}`;
      const pos = (v, x) => Math.max(0, Math.min(100, ((v - x.lo) / ((x.hi - x.lo) || 1)) * 100));
      return `<div class="psens">${b.title ? `<div class="psens-head">${b.icon ? icon(b.icon) : ''}<b>${esc(b.title)}</b>${b.sub ? `<span>${esc(b.sub)}</span>` : ''}</div>` : ''}
        ${b.items.map((x) => `<div class="psrow ${x.tone || ''}">
          <span class="psname" title="${esc(x.name)}">${esc(x.name)}</span>
          ${x.spark && x.spark.length > 2 ? sparkSvg(x.spark, 'psspark') : '<span class="psspark"></span>'}
          <span class="psbar"><i style="width:${pos(x.value, x)}%"></i>${x.max !== null && x.max !== undefined ? `<em style="left:${pos(x.max, x)}%" title="Höchstwert ${esc(fmt(x.max, x.unit))}"></em>` : ''}</span>
          <b>${esc(fmt(x.value, x.unit))}</b>
          <small>${x.max !== null && x.max !== undefined ? `max ${esc(fmt(x.max, x.unit))}` : ''}</small>
        </div>`).join('')}</div>`;
    }
    case 'notice':
      return `<div class="plug-notice ${b.tone || 'info'}">${b.title ? `<b>${esc(b.title)}</b>` : ''}<p>${esc(b.text || '')}</p>
        ${(b.actions || []).length ? `<div class="pbtns">${b.actions.map(btn).join('')}</div>` : ''}</div>`;
    case 'heading':
      return `<div class="phead"><h3>${esc(b.text)}</h3>${b.sub ? `<span>${esc(b.sub)}</span>` : ''}</div>`;
    case 'text':
      return `<p class="ptext ${b.tone || ''}">${esc(b.text)}</p>`;
    case 'toggle':
      return `<div class="prow"><div class="plabel"><b>${esc(b.label)}</b>${b.hint ? `<small>${esc(b.hint)}</small>` : ''}</div>
        <button type="button" class="switch ${b.value ? 'on' : ''}" data-pset="${esc(b.key)}" data-kind="toggle" data-act="${esc(b.action || 'set')}"><i></i></button></div>`;
    case 'select':
      return `<div class="prow"><div class="plabel"><b>${esc(b.label)}</b>${b.hint ? `<small>${esc(b.hint)}</small>` : ''}</div>
        <label class="bar-select"><select data-pset="${esc(b.key)}" data-act="${esc(b.action || 'set')}">${b.options.map((o) => opt(o, b.value)).join('')}</select></label></div>`;
    case 'number':
      return `<div class="prow"><div class="plabel"><b>${esc(b.label)}</b>${b.hint ? `<small>${esc(b.hint)}</small>` : ''}</div>
        <label class="pnum"><input type="number" data-pset="${esc(b.key)}" data-act="${esc(b.action || 'set')}" value="${esc(b.value)}" min="${b.min ?? ''}" max="${b.max ?? ''}" step="${b.step ?? 1}"><span>${esc(b.unit || '')}</span></label></div>`;
    case 'buttons':
      return `<div class="pbtns">${b.items.map(btn).join('')}</div>`;
    case 'list':
      return `<div class="plist">${b.items.map((x) => `<div class="pli"><div><b>${esc(x.title)}</b>${x.sub ? `<small>${esc(x.sub)}</small>` : ''}</div>
        ${x.right ? `<span class="pright">${esc(x.right)}</span>` : ''}${x.switch !== undefined ? `<button type="button" class="switch ${x.switch ? 'on' : ''}" data-pa="${esc(x.action)}" data-payload='${esc(JSON.stringify(x.payload ?? null))}'><i></i></button>` : x.action ? `<button class="link-btn" data-pa="${esc(x.action)}" data-payload='${esc(JSON.stringify(x.payload ?? null))}'>${esc(x.actionLabel || 'OK')}</button>` : ''}</div>`).join('')}</div>`;
    case 'pair':
      return `<form class="ppair" data-pair="${esc(b.action)}">${b.fields.map((f) => `<label class="bar-select"><select name="${esc(f.key)}" required>
        <option value="">${esc(f.placeholder || '')}</option>${f.options.map((o) => opt(o, '')).join('')}</select></label>`).join('')}
        <button type="submit" class="btn-primary sm">${icon('plus')}${esc(b.label || 'Hinzufügen')}</button></form>`;
    case 'group': {
      const key = plug.cur + ':' + b.id;
      const open = plug.open[key] ?? !b.collapsed;
      return `<div class="pgroup ${open ? 'open' : ''}" data-gkey="${esc(key)}">
        <button type="button" class="pgroup-head" data-gtoggle>${b.icon ? icon(b.icon) : ''}<b>${esc(b.title)}</b>${b.sub ? `<span>${esc(b.sub)}</span>` : ''}<i class="chev">▾</i></button>
        <div class="pgroup-body"><div>${(b.blocks || []).map(pluginBlock).join('')}</div></div></div>`;
    }
    case 'presets':
      return `<div class="ppresets">${b.items.map((x) => `
        <button type="button" class="ppreset ${x.active ? 'on' : ''} ${x.animated ? 'anim' : ''}" data-pa="${esc(b.action)}" data-payload='${esc(JSON.stringify(x.id))}'>
          <span class="ppreset-sw" style="--g:${grad(x.colors, true)}"></span>
          <span class="ppreset-txt"><b>${esc(x.name)}</b><small>${esc(x.sub || '')}</small></span>
          <span class="ppreset-fx">${esc(x.effect || '')}</span>
        </button>`).join('')}</div>`;
    case 'colors':
      return `<div class="prow"><div class="plabel"><b>${esc(b.label || 'Farben')}</b><small>Klick auf eine Farbe zum Ändern, × zum Entfernen</small></div>
        <div class="pcolors" data-colors="${esc(b.key)}" data-max="${b.max || 6}">${(b.value || []).map((c, ci) => `
          <span class="pcolor"><input type="color" value="${esc(c)}" data-ci="${ci}"><button type="button" data-cdel="${ci}" title="Entfernen">×</button></span>`).join('')}
          ${(b.value || []).length < (b.max || 6) ? '<button type="button" class="pcolor-add" data-cadd title="Farbe hinzufügen">+</button>' : ''}</div></div>`;
    case 'slider':
      return `<div class="prow"><div class="plabel"><b>${esc(b.label)}</b>${b.hint ? `<small>${esc(b.hint)}</small>` : ''}</div>
        <label class="pslider"><input type="range" data-pset="${esc(b.key)}" data-act="${esc(b.action || 'set')}" min="${b.min ?? 0}" max="${b.max ?? 100}" step="${b.step ?? 1}" value="${esc(b.value)}"
          style="--v:${((b.value - (b.min ?? 0)) / ((b.max ?? 100) - (b.min ?? 0))) * 100}%"><output>${esc(b.value)}${esc(b.unit || '')}</output></label></div>`;
    default:
      return '';
  }
}

function sparkSvg(vals, cls) {
  const v = vals.filter((x) => typeof x === 'number');
  if (v.length < 2) return '';
  let lo = Math.min(...v), hi = Math.max(...v);
  if (hi - lo < 4) { const m = (hi + lo) / 2; lo = m - 2; hi = m + 2; }
  const W = 100, H = 28;
  const pts = v.map((x, i) => `${(i / (v.length - 1) * W).toFixed(1)},${(H - 2 - ((x - lo) / (hi - lo)) * (H - 4)).toFixed(1)}`);
  return `<svg class="${cls}" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none"><polygon points="0,${H} ${pts.join(' ')} ${W},${H}"/><polyline points="${pts.join(' ')}"/></svg>`;
}

function grad(cols, loop) {
  const c = (cols || []).length ? cols : ['#444'];
  if (c.length === 1) return `linear-gradient(90deg, ${c[0]}, ${c[0]})`;
  const list = loop ? [...c, c[0]] : c;
  return `linear-gradient(90deg, ${list.join(', ')})`;
}

async function pluginAction(pid, action, payload) {
  const res = await api('plugin_action', pid, action, payload).catch((e) => ({ ok: false, error: String(e) }));
  if (!res.ok || res.error) toast(res.error || 'Fehler', 'alert', true);
  else if (res.toast) toast(res.toast, 'plug');
  plug.lastJson[pid] = null;
  if (document.activeElement && $('#plug-blocks')?.contains(document.activeElement)) document.activeElement.blur();
  loadPluginUi(pid);
}

function bindPluginEvents() {
  const body = $('#plugins-body');
  body.addEventListener('click', async (e) => {
    const t = (sel) => e.target.closest(sel);
    if (t('#plug-refresh')) { const b = t('#plug-refresh'); b.disabled = true; await loadPlugins(true); renderPlugins(); toast('Katalog aktualisiert', 'plug'); return; }
    if (t('[data-view-go]')) { goView(t('[data-view-go]').dataset.viewGo); return; }
    if (t('[data-goto-plugin]')) { goView('plugin:' + t('[data-goto-plugin]').dataset.gotoPlugin); return; }
    const inst = t('[data-plug-install]');
    if (inst) {
      const id = inst.dataset.plugInstall;
      plug.busy = id; renderPlugins();
      const res = await api('plugin_install', id);
      plug.busy = null;
      if (res.ok) { plug.data = { installed: res.installed, available: res.available }; toast('Plugin installiert', 'plug'); renderNav(); }
      else toast(res.error, 'alert', true);
      renderPlugins();
      return;
    }
    const tog = t('[data-plug-toggle]');
    if (tog) {
      const on = !tog.classList.contains('on');
      tog.classList.toggle('on', on);
      const res = await api('plugin_enable', tog.dataset.plugToggle, on);
      if (res.ok) plug.data = { installed: res.installed, available: res.available };
      else toast(res.error, 'alert', true);
      renderNav(); renderPlugins();
      return;
    }
    const rm = t('[data-plug-remove]');
    if (rm) {
      if (!rm.classList.contains('confirm')) { rm.classList.add('confirm'); rm.innerHTML = 'Wirklich?'; setTimeout(() => { if (rm.isConnected) { rm.classList.remove('confirm'); rm.innerHTML = icon('trash'); } }, 3000); return; }
      const res = await api('plugin_uninstall', rm.dataset.plugRemove);
      if (res.ok) { plug.data = { installed: res.installed, available: res.available }; toast('Plugin entfernt', 'trash'); }
      renderNav(); renderPlugins();
      return;
    }
    const gt = t('[data-gtoggle]');
    if (gt) { const g = gt.parentElement; const on = !g.classList.contains('open'); g.classList.toggle('open', on); plug.open[g.dataset.gkey] = on; return; }
    const pid = $('#plug-blocks')?.dataset.pid;
    if (!pid) return;
    const pa = t('[data-pa]');
    if (pa) { let payload = null; try { payload = JSON.parse(pa.dataset.payload || 'null'); } catch { /* */ } pluginAction(pid, pa.dataset.pa, payload); return; }
    const sw = t('[data-kind="toggle"]');
    if (sw) { const on = !sw.classList.contains('on'); sw.classList.toggle('on', on); pluginAction(pid, sw.dataset.act, { key: sw.dataset.pset, value: on }); }
  });
  const sendColors = (box, list) => { const pid = $('#plug-blocks')?.dataset.pid; if (pid) pluginAction(pid, 'set', { key: box.dataset.colors, value: list }); };
  const readColors = (box) => [...box.querySelectorAll('input[type=color]')].map((i) => i.value);
  body.addEventListener('input', (e) => {
    const r = e.target.closest('.pslider input');
    if (r) { r.style.setProperty('--v', ((r.value - r.min) / (r.max - r.min)) * 100 + '%'); r.nextElementSibling.textContent = r.value + (r.nextElementSibling.textContent.replace(/^[\d.]+/, '')); }
  });
  body.addEventListener('click', (e) => {
    const add = e.target.closest('[data-cadd]');
    const del = e.target.closest('[data-cdel]');
    const box = e.target.closest('[data-colors]');
    if (!box || (!add && !del)) return;
    e.stopPropagation();
    const list = readColors(box);
    if (add) list.push(list[list.length - 1] || '#ffffff');
    if (del && list.length > 1) list.splice(+del.dataset.cdel, 1);
    sendColors(box, list);
  }, true);
  body.addEventListener('change', (e) => {
    const cin = e.target.closest('[data-colors] input[type=color]');
    if (cin) { sendColors(cin.closest('[data-colors]'), readColors(cin.closest('[data-colors]'))); return; }
    const el = e.target.closest('[data-pset]');
    const pid = $('#plug-blocks')?.dataset.pid;
    if (!el || !pid || el.dataset.kind === 'toggle') return;
    pluginAction(pid, el.dataset.act, { key: el.dataset.pset, value: ['number', 'range'].includes(el.type) ? Number(el.value) : el.value });
  });
  body.addEventListener('submit', (e) => {
    const f = e.target.closest('[data-pair]');
    const pid = $('#plug-blocks')?.dataset.pid;
    if (!f || !pid) return;
    e.preventDefault();
    pluginAction(pid, f.dataset.pair, Object.fromEntries(new FormData(f).entries()));
  });
}

function boot() {
  if (booted) return load();
  booted = true;
  hydrateIcons();
  bindEvents();
  api('deals_tags').then((t) => { shop.tags = t || []; }).catch(() => {});
  loadCollections().then(renderNav);
  loadWishlist().then(renderNav).catch(() => {});
  bindPluginEvents();
  loadPlugins().catch(() => {});
  api('running_games').then((ids) => { plug.running = ids || []; renderNav(); }).catch(() => {});
  load();
  setTimeout(autoCheckUpdates, 4000);
  setInterval(autoCheckUpdates, 6 * 3600 * 1000);  // läuft Lumen lange (Autostart), trotzdem Updates finden
  setTimeout(showWhatsNew, 900);
}

window.lumen = {
  pluginEvent: (event, payload) => {
    if (event === 'toast') toast(payload.text, payload.icon || 'plug');
    else if (event === 'plugin' && state.view === 'plugin:' + payload.id) loadPluginUi(payload.id);
    else if (event === 'games-running') { plug.running = payload.ids || []; renderNav(); }
  },
  freeUpdated: (titles) => {
    toast(`Neu gratis: ${titles.slice(0, 2).join(', ')}${titles.length > 2 ? ' …' : ''}`, 'gift');
    shop.free = null; shop.freeRequested = false;
    if (state.view === 'home') { animateNext = false; renderHome(); }
  },
  systemUpdated: () => { loadSystem().then(() => { for (const k in perfCache) delete perfCache[k]; if (shop.started) renderSources(); }); },
  wishlistUpdated: (alerts) => window.lumenWish(alerts),
  refresh: async () => {
    const res = await api('get_library');
    const before = new Map(state.games.map((g) => [g.id, g]));
    state.games = res.games || [];
    if (state.view === 'shop' || state.view === 'wishlist') { renderNav(); return; }
    // Nur Cover geändert? Dann gezielt einzelne Karten austauschen statt alles neu zu zeichnen (kein Flackern).
    const sig = (g) => [g.name, g.favorite, g.hidden, g.playtime, g.lastPlayed].join('|');
    const sameShape = before.size === state.games.length && state.games.every((g) => before.has(g.id) && sig(before.get(g.id)) === sig(g));
    if (sameShape && state.view !== 'home') {
      document.querySelectorAll('#grid .card, #grid .lrow').forEach((card) => {
        const g = findGame(card.dataset.id);
        const old = before.get(card.dataset.id);
        if (g && old && JSON.stringify(g.cover) !== JSON.stringify(old.cover)) card.replaceWith(card.classList.contains('lrow') ? rowEl(g) : cardEl(g));
      });
      observePerf($('#grid'));
    } else {
      animateNext = false;
      render();
    }
    const g = state.detail && findGame(state.detail);
    if (g) { updateDetailMeta(g); }
  },
};

window.addEventListener('pywebviewready', () => { backend = window.pywebview.api; boot(); });
// Im normalen Browser (ohne Python) läuft Lumen mit Beispieldaten – praktisch zum Gestalten.
setTimeout(() => { if (!backend) boot(); }, 700);

/* ======================================================================= Beispieldaten */
const Mock = (() => {
  const now = Date.now() / 1000;
  const list = [
    ['Cyberpunk 2077', 'gog'], ['Elden Ring', 'steam'], ["Baldur's Gate 3", 'steam'], ['Alan Wake 2', 'epic'],
    ['Hades II', 'steam'], ['The Witcher 3: Wild Hunt', 'gog'], ["Assassin's Creed Mirage", 'ubisoft'], ['Counter-Strike 2', 'steam'],
    ['Fortnite', 'epic'], ['Stardew Valley', 'steam'], ['Hollow Knight', 'gog'], ['Rocket League', 'epic'],
    ['Minecraft', 'manual'], ['Red Dead Redemption 2', 'steam'], ['Forza Horizon 5', 'steam'], ['Satisfactory', 'epic'],
    ['Anno 1800', 'ubisoft'], ['Lethal Company', 'steam'],
  ];
  const ago = [900, 86000, 260000, 610000];
  const games = list.map(([name, source], i) => ({
    id: `${source}:${i}`, name, source, installDir: `D:\\Games\\${name.replace(/[^\w ]/g, '')}`,
    favorite: [1, 4, 9].includes(i), hidden: false,
    lastPlayed: i < 4 ? now - ago[i] : null, playCount: i < 4 ? 14 - i * 3 : 0,
    cover: [], hero: [], custom: false, manual: source === 'manual', appid: source === 'steam' ? String(2000 + i) : null,
    argsSupported: true, launchArgs: '',
    playtime: [2710, 1830, 9420, 640, 120, 3300, 0, 15000, 45, 880, 0, 230, 5400, 0, 760, 0, 1200, 90][i], size: (i + 3) * 7.3e9, added: now - i * 86400,
  }));
  const g = (id) => games.find((x) => x.id === id);
  window.mockGames = games;
  window.syncMockCols = () => games.forEach((x) => { x.collections = mockCols.filter((c) => c.games.includes(x.id)).map((c) => c.id); });
  const wait = (v) => new Promise((r) => setTimeout(() => r(v), 120));
  return {
    get_library: () => { syncMockCols(); return wait({ games: [...games, ...(mockOwned.on ? mockOwned.games : [])].map((x) => ({ ...x })) }); },
    owned_status: () => wait({ profile: mockOwned.on ? 'https://steamcommunity.com/id/glegnartv/' : '', hasKey: false, steam: mockOwned.on ? { ok: true, name: 'GlegnarTV', count: 42, local: 3 } : {}, epic: {}, count: mockOwned.on ? mockOwned.games.length : 0 }),
    owned_connect: () => { mockOwned.on = true; return wait({ ok: true, profile: 'x', steam: { ok: true, name: 'GlegnarTV', count: 42 }, count: mockOwned.games.length }, 1200); },
    rescan: () => wait({ games: games.map((x) => ({ ...x })) }),
    launch: (id) => { const x = g(id); x.lastPlayed = Date.now() / 1000; x.playCount++; return wait({ ok: true, lastPlayed: x.lastPlayed, playCount: x.playCount }); },
    toggle_favorite: (id) => { const x = g(id); x.favorite = !x.favorite; return wait(x.favorite); },
    set_hidden: (id, h) => { g(id).hidden = h; return wait(h); },
    rename_game: (id, name) => { g(id).name = name; return wait({ ...g(id) }); },
    add_game: () => wait(null), set_cover: () => wait(null), reset_cover: (id) => wait({ ...g(id) }),
    remove_game: () => wait(true), open_folder: () => wait({ ok: true }),
    win_minimize() {}, win_toggle_maximize() {}, win_close() {}, win_fullscreen: () => wait(true),
    data_export: () => wait({ ok: true }), data_import: () => wait(null),
    get_settings: () => wait({ itadKey: '', country: 'DE', currency: 'EUR', cheapshark: true, sources: { steam: true, gog: true, epic: true, itad: false, cheapshark: true, itch: true, freetogame: true, gamerpower: true, github: true } }),
    save_settings: (v) => wait({ ok: true, itadKey: v.itadKey, country: v.country, currency: 'EUR', cheapshark: v.cheapshark, sources: { steam: true, gog: true, epic: true, itad: !!v.itadKey, cheapshark: v.cheapshark, itch: true, freetogame: true, gamerpower: true, github: true } }),
    open_url: () => wait(true),
    refind_art: () => wait(true),
    set_launch_args: (id, a) => { const x = g(id); x.launchArgs = a; return wait(a); },
    achievements: (id) => wait(g(id)?.name.startsWith('Counter') ? { ok: true, source: 'global', achieved: null, total: 167, pct: 0, recent: [], next: [], rarest: null, hint: 'Mach in Steam unter Profil → Privatsphäre die Spieldetails öffentlich, dann zeigt Lumen deinen Fortschritt.' } : {
      ok: true, source: 'profil', achieved: 34, total: 54, pct: 63, all: true,
      recent: [['Den Turm erobert', 'Besiege den Absolutisten im Turm', 9.8, 2], ['Herz des Schmieds', 'Schmiede eine legendäre Waffe', 31.4, 9], ['Zweite Chance', 'Erwecke einen Gefährten wieder', 61.2, 14], ['Gute Gesellschaft', 'Rekrutiere vier Gefährten', 72.5, 30]].map(([name, desc, pct, d]) => ({ name, desc, pct, icon: '', unlocked: true, time: Date.now() / 1000 - d * 86400 })),
      next: [['Ehrenmodus', 'Schließe das Spiel im Ehrenmodus ab', 4.1], ['Meisterdieb', 'Stiehl 200 Gegenstände', 18.6], ['Bücherwurm', 'Lies 100 Bücher', 22.0]].map(([name, desc, pct]) => ({ name, desc, pct, icon: '', unlocked: false, time: 0 })),
      rarest: { name: 'Den Turm erobert', desc: '', pct: 9.8, icon: '', unlocked: true, time: 0 } }),
    hltb: (id) => wait(g(id)?.name.startsWith('Minecraft') ? { ok: false } : { ok: true, name: g(id)?.name, main: 75, plus: 118, complete: 176, url: 'https://howlongtobeat.com/game/68033' }),
    news: () => wait([{ title: 'Patch 8 ist da: Neue Enden und Fotomodus', date: Date.now() / 1000 - 86400 * 3, url: 'https://example.com', text: 'Das bisher größte Update bringt neue Inhalte, Verbesserungen und hunderte Fehlerbehebungen.' }, { title: 'Hotfix 2', date: Date.now() / 1000 - 86400 * 20, url: 'https://example.com', text: 'Stabilitätsverbesserungen.' }]),
    whats_new: () => wait({ show: true, version: '2.0.0', changes: [['2.0.0', ['Screenshots in der Detailansicht', 'Fenster „Was ist neu“']], ['1.9.0', ['Sammlungen']]] }),
    system_info: () => wait(mockSystem),
    system_redetect: () => wait(mockSystem),
    system_set_override: (o) => { mockSystem.override = o; if (o.gpu) mockSystem.profile.gpu = o.gpu; return wait(mockSystem); },
    perf_batch: (ids) => wait(Object.fromEntries(ids.map((id) => { const lv = ['great', 'good', 'good', 'ok', 'low', 'no'][(+String(id).replace(/\D/g, '') || 3) % 6]; return [id, { level: lv, title: lv, rating: { pct: 70 + (+String(id).replace(/\D/g, '') % 29), count: 1234, desc: 'Sehr positiv', source: 'Steam' } }]; }))),
    perf_detail: (id) => wait({ screenshots: mockShots, description: 'Sammle eine Gruppe, erkunde die Vergessenen Reiche und schreibe deine eigene Geschichte.', perf: mockPerf, rating: { pct: 92, count: 45210, desc: 'Sehr positiv', source: 'Steam' }, metacritic: 86, system: mockSystem.profile }),
    wishlist: () => wait({ items: mockWish, checking: false }),
    wishlist_toggle: (key, preview) => {
      const i = mockWish.findIndex((w) => w.key === key);
      if (i >= 0) { mockWish.splice(i, 1); return wait({ ok: true, on: false }); }
      const d = [...mockDeals, ...mockFree].find((x) => x.key === key) || preview;
      mockWish.unshift({ key, title: d.title, images: d.images || [], tags: d.tags || [], kinds: ['store'], added: Date.now() / 1000, target: null, best: d.best, history: [[0, d.best?.price ?? 0]], checked: Date.now() / 1000, hit: false, change: null });
      return wait({ ok: true, on: true });
    },
    wishlist_set_target: (key, t) => { const w = mockWish.find((x) => x.key === key); w.target = t === null ? null : +t; w.hit = w.target !== null && w.best.price <= w.target; return wait({ ...w }); },
    wishlist_refresh: () => wait({ ok: true }),
    collections: () => wait(mockCols.map((c) => ({ id: c.id, name: c.name, count: c.games.length }))),
    collection_create: (name, gid) => { mockCols.push({ id: 'c' + mockCols.length, name, games: gid ? [gid] : [] }); syncMockCols(); return wait({ ok: true, collections: mockCols.map((c) => ({ id: c.id, name: c.name, count: c.games.length })) }); },
    collection_toggle: (cid, gid) => { const c = mockCols.find((x) => x.id === cid); const on = !c.games.includes(gid); c.games = on ? [...c.games, gid] : c.games.filter((x) => x !== gid); syncMockCols(); return wait({ ok: true, on, collections: mockCols.map((x) => ({ id: x.id, name: x.name, count: x.games.length })) }); },
    collection_rename: (cid, name) => { mockCols.find((x) => x.id === cid).name = name; return wait(mockCols.map((c) => ({ id: c.id, name: c.name, count: c.games.length }))); },
    collection_delete: (cid) => { mockCols = mockCols.filter((x) => x.id !== cid); syncMockCols(); return wait(mockCols.map((c) => ({ id: c.id, name: c.name, count: c.games.length }))); },
    wishlist_import_steam: (id) => wait(id ? { ok: true, added: 2, total: 5 } : { ok: false, needId: true, error: 'Die Wunschliste ist leer oder privat. Stell sie in Steam unter Profil → Privatsphäre → Spieldetails auf „Öffentlich“.' }),
    update_info: () => wait({ version: '1.5.0', repo: '', frozen: false }),
    update_set_repo: () => wait(true),
    update_pick_zip: () => wait({ ok: true, version: '1.6.0', current: '1.5.0', newer: true }),
    update_check: () => wait({ ok: true, version: '1.6.0', current: '1.5.0', newer: true, notes: '• Neue Filter\n• Schnellere Cover' }),
    update_download: () => wait({ ok: true, version: '1.6.0', current: '1.5.0', newer: true }),
    update_install: () => wait({ ok: true, version: '1.6.0' }),
    plugins_overview: () => wait(mockPlug()),
    plugin_install: (id) => { mockPlugInst[id] = { enabled: true }; return wait({ ok: true, ...mockPlug() }, 900); },
    plugin_uninstall: (id) => { delete mockPlugInst[id]; return wait({ ok: true, ...mockPlug() }); },
    plugin_enable: (id, on) => { mockPlugInst[id].enabled = on; return wait({ ok: true, ...mockPlug() }); },
    plugin_ui: (id) => wait({ ok: true, blocks: id === 'rgb' ? mockRgbUi() : mockFanUi() }),
    plugin_action: (id, name, p) => {
      if (id === 'rgb') { if (name === 'preset') mockRgb.preset = p; if (name === 'set') { mockRgb[p.key] = p.value; if (p.key === 'colors' || p.key === 'effect') mockRgb.preset = 'custom'; } if (name === 'device') mockRgb.off[p] = !mockRgb.off[p]; if (name === 'zone') mockRgb.zones = p.value; return wait({ ok: true }); }
      if (name === 'set') mockPlugState.s[p.key] = p.value; if (name === 'add_game') mockPlugState.s.per[p.game] = p.cfg; if (name === 'remove_game') delete mockPlugState.s.per[p]; return wait({ ok: true, toast: name === 'apply' ? 'Profil aktiv' : undefined }); },
    running_games: () => wait(['steam:1']),
    deals_sources: () => wait(mockSrc),
    deals_set_source: (k, on) => { mockSrc.find((x) => x.key === k).on = on; return wait({ sources: mockSrc.map((x) => ({ ...x })), enabled: Object.fromEntries(mockSrc.map((x) => [x.key, x.on])) }); },
    deals_tags: () => wait([['action','Action'],['adventure','Abenteuer'],['rpg','Rollenspiel'],['strategy','Strategie'],['shooter','Shooter'],['simulation','Simulation'],['openworld','Open World'],['survival','Survival'],['horror','Horror'],['racing','Rennspiel'],['sports','Sport'],['puzzle','Puzzle'],['indie','Indie'],['casual','Casual'],['coop','Koop'],['multiplayer','Multiplayer'],['opensource','Open Source']].map(([key,label]) => ({ key, label }))),
    deals_free: () => wait({ ok: true, currency: 'EUR', results: mockFree }),
    deals_search: (f) => {
      if (f.scope === 'opensource') return wait({ ok: true, currency: 'EUR', results: mockOss.filter((d) => !f.query || norm(d.title).includes(norm(f.query))), sources: [{ name: 'GitHub', ok: true, count: 3 }] });
      let r = mockDeals.filter((d) => (!f.rating || d.rating.pct >= f.rating) && (!f.query || norm(d.title).includes(norm(f.query)))
        && (f.price === 'any' || (f.price === 'free' ? d.best.price === 0 : d.best.price <= +f.price))
        && (!f.sale || d.best.cut > 0) && f.tags.every((t) => d.tags.includes(t)));
      if (f.scope === 'all' && (f.query || f.price === 'free') && !f.sale) r = [...r, ...mockOss.filter((d) => !f.query || norm(d.title).includes(norm(f.query)))];
      if (f.sort === 'price') r = [...r].sort((a, b) => a.best.price - b.best.price);
      if (f.sort === 'discount') r = [...r].sort((a, b) => b.best.cut - a.best.cut);
      return wait({ ok: true, currency: 'EUR', results: r, sources: [{ name: 'Steam', ok: true, count: 50 }, { name: 'GOG', ok: true, count: 31 }] });
    },
    deals_game: (key) => {
      const oss = mockOss.find((x) => x.key === key);
      if (oss) return wait({ ok: true, title: oss.title, currency: 'EUR', offers: [oss.best], best: oss.best, tags: oss.tags, kinds: ['opensource'], description: 'Ein freies, quelloffenes Echtzeit-Strategiespiel über antike Kriegsführung.', meta: { stars: oss.meta.stars, license: 'GPL-2.0', language: oss.meta.language, homepage: 'https://example.com', repo: 'example/game' }, sources: [] });
      const d = [...mockDeals, ...mockFree].find((x) => x.key === key) || mockDeals[0];
      const base = d.best.price || 19.99, reg = d.best.regular || 19.99;
      const offers = [['Gamesplanet', 1, false], ['Steam', 1.12, false], ['GOG', 1.2, false], ['Fanatical', 0.97, true], ['Humble Store', 1.05, true]]
        .map(([shop, k, approx]) => ({ shop, price: +(Math.min(base * k, reg)).toFixed(2), regular: reg, cut: Math.max(0, Math.round((1 - Math.min(base * k, reg) / reg) * 100)), url: 'https://example.com', currency: 'EUR', approx, drm: shop === 'GOG' ? 'DRM-frei' : 'Steam', voucher: shop === 'Gamesplanet' ? 'WINTER10' : null }))
        .sort((a, b) => a.approx - b.approx || a.price - b.price);
      return wait({ ok: true, title: d.title, currency: 'EUR', offers, best: offers[0], appid: '1091500', perf: mockPerf, screenshots: mockShots,
        ratings: [{ pct: 86, count: 712345, desc: 'Sehr positiv', source: 'Steam' }, { pct: 86, count: 0, desc: 'Kritiker', source: 'Metacritic' }], historyLow: +(base * 0.8).toFixed(2), tags: d.tags, description: 'Ein episches Abenteuer in einer offenen Welt voller Entscheidungen, Geheimnisse und Gefahren.', release: '10. Dez. 2020', metacritic: 86, free: d.free, page: 'https://isthereanydeal.com', sources: [{ name: 'Steam', ok: true }, { name: 'CheapShark', ok: true }] });
    },
  };
})();
var mockDeals = [
  ['Cyberpunk 2077', 23.99, 59.99, 'Steam', ['action', 'rpg', 'openworld']], ['Elden Ring', 35.99, 59.99, 'Gamesplanet', ['action', 'rpg', 'openworld']],
  ['Hades II', 22.49, 29.99, 'Steam', ['action', 'indie']], ['Satisfactory', 26.79, 38.99, 'GOG', ['simulation', 'coop']],
  ['Red Dead Redemption 2', 17.99, 59.99, 'Steam', ['action', 'adventure', 'openworld']], ['Disco Elysium', 9.99, 39.99, 'GOG', ['rpg', 'indie']],
  ['Counter-Strike 2', 0, 0, 'Steam', ['shooter', 'multiplayer']], ['Frostpunk 2', 29.99, 44.99, 'GOG', ['strategy', 'survival']],
  ['Phasmophobia', 9.79, 13.99, 'Steam', ['horror', 'coop', 'multiplayer']], ['Stardew Valley', 9.99, 13.99, 'Steam', ['simulation', 'indie', 'coop']],
  ['Warframe', 0, 0, 'Steam', ['action', 'shooter', 'coop']], ['Forza Horizon 5', 29.99, 59.99, 'Steam', ['racing', 'openworld']],
].map(([title, price, regular, shop, tags], i) => ({ key: 'd' + i, appid: String(1000 + i), rating: { pct: [94, 96, 98, 97, 92, 91, 86, 79, 95, 98, 85, 88][i], count: 10000 + i * 777, desc: 'Sehr positiv', source: 'Steam' }, title, images: [], tags, shops: [shop, 'GOG', 'Fanatical'].slice(0, 1 + (i % 3)), best: { shop, price, regular, cut: regular ? Math.round((1 - price / regular) * 100) : 0, url: 'https://example.com', currency: 'EUR', approx: false } }));
var mockOwned = { on: false, games: ['Portal 2', 'Half-Life 2', 'Terraria', 'Stardew Valley', 'Hollow Knight: Silksong', 'Rocket League', 'Among Us', 'Deep Rock Galactic'].map((name, i) => ({
  id: 'steam:9' + i, name, source: 'steam', installed: false, favorite: false, hidden: false, lastPlayed: null, playtime: [620, 0, 1340, 0, 0, 95, 30, 0][i], collections: [], cover: [], hero: [], playCount: 0 })) };
var mockPlugState = { installed: false, enabled: true, s: { auto: true, normal: 'C:\\FanControl\\Configurations\\Leise.json', game: 'C:\\FanControl\\Configurations\\Spielen.json', delay: 30, alert: 85, per: {} } };
var mockPlugMeta = { id: 'fancontrol', name: 'Lüftersteuerung', version: '1.0.0', icon: 'fan', color: '#5ad1ff', tags: ['Hardware', 'Automatik'], summary: 'Leise im Alltag, kühl beim Zocken – schaltet Fan-Control-Profile automatisch, wenn ein Spiel läuft.', description: 'Arbeitet mit dem kostenlosen Fan Control zusammen: Lumen erkennt laufende Spiele und wechselt automatisch auf dein Spiel-Profil (auch pro Spiel), danach zurück auf leise.' };
var mockPlugInst = {};
var mockRgbMeta = { id: 'rgb', name: 'RGB-Beleuchtung', version: '1.0.0', icon: 'bulb', color: '#ff2d95', tags: ['Hardware', 'Design'], summary: 'Lüfter, Grafikkarte, Mainboard und RAM in einem Look – mit Vorlagen wie Vice City (GTA-6-Look), Night City, Arktis und passenden Farben pro Spiel.', description: 'Steuert die RGB-Beleuchtung aller Geräte, die OpenRGB unterstützt – ohne Hersteller-Software. Vorlagen mit Effekten, eigene Farben, Temperatur-Modus und passende Beleuchtung pro Spiel.' };
function mockPlug() {
  const all = [mockPlugMeta, mockRgbMeta];
  return { installed: all.filter((m) => mockPlugInst[m.id]).map((m) => ({ ...m, installed: true, enabled: mockPlugInst[m.id].enabled, loaded: mockPlugInst[m.id].enabled })),
    available: all.filter((m) => !mockPlugInst[m.id]).map((m) => ({ ...m, installed: false })) };
}
var mockRgb = { preset: 'vicecity', brightness: 85, speed_override: 35, colors: ['#ff2d95', '#7b2cff', '#00e5ff'], effect: 'wave', off: {} };
var mockPresets = [['vicecity', 'Vice City', 'GTA-6-Look: Sonnenuntergang über Miami', ['#ff2d95', '#ff7a3d', '#b03bff', '#2de2e6'], 'Welle', 1], ['neon', 'Neon Nights', 'Pink und Cyan wie Leuchtreklame', ['#ff00a8', '#00e5ff'], 'Welle', 1],
  ['nightcity', 'Night City', 'Cyberpunk-Gelb, Cyan und Rot', ['#fcee0a', '#00f0ff', '#ff003c'], 'Farbwechsel', 1], ['arktis', 'Arktis', 'Weiß und Eisblau – passt zu hellen Setups', ['#ffffff', '#bfe9ff'], 'Verlauf', 0],
  ['lumen', 'Lumen', 'Die Lumen-Farben Lila und Blau', ['#8b7bff', '#5ad1ff'], 'Welle', 1], ['matrix', 'Matrix', 'Grüner Code-Regen', ['#00ff41', '#003b00'], 'Welle', 1],
  ['feuer', 'Lagerfeuer', 'Flackerndes Rot, Orange, Gelb', ['#ff2a00', '#ff8a00', '#ffcc33'], 'Flackern', 1], ['ozean', 'Ozean', 'Tiefblau bis Türkis in Wellen', ['#0033ff', '#00a2ff', '#00ffd5'], 'Welle', 1],
  ['sunset', 'Sunset Drive', 'Synthwave: Lila, Pink, Orange', ['#5b2cff', '#ff2e97', '#ffb03a'], 'Atmen', 1], ['rainbow', 'Regenbogen', 'Alle Farben, fließend', ['#ff0000', '#ffee00', '#00ff66', '#00aaff', '#aa00ff'], 'Regenbogen', 1],
  ['weiss', 'Reinweiß', 'Neutral helles Weiß', ['#ffffff'], 'Statisch', 0], ['temp', 'Temperatur', 'Farbe folgt der Grafikkarte', ['#00ff6a', '#ffd000', '#ff1e1e'], 'Temperatur (GPU)', 1], ['off', 'Aus', 'Alle Lichter aus', ['#000000'], 'Statisch', 0]];
function mockRgbUi() {
  const R = mockRgb, cur = mockPresets.find((p) => p[0] === R.preset);
  const opts = [{ value: '', label: '– nicht ändern –' }, ...mockPresets.map((p) => ({ value: p[0], label: p[1] })), { value: 'custom', label: 'Eigene Farben' }];
  const devs = [['ASUS ROG STRIX B550-F', 'Mainboard', 8], ['NVIDIA GeForce RTX 2070', 'Grafikkarte', 4], ['Corsair Vengeance RGB (2×)', 'RAM', 20], ['ARGB-Lüfter (Hub)', 'LED-Streifen', 36], ['Logitech G213', 'Tastatur', 5]];
  return [
    { type: 'status', items: [{ label: 'OpenRGB', value: 'verbunden', sub: '5 Geräte · 73 LEDs', tone: 'ok', icon: 'bulb' }, { label: 'Aktive Beleuchtung', value: cur ? cur[1] : 'Eigene Farben', sub: cur ? cur[4] : 'Welle', icon: 'palette', swatch: cur ? cur[3] : R.colors },
      { label: 'Gerade im Spiel', value: '–', sub: 'Lumen erkennt das automatisch', tone: 'muted', icon: 'gamepad' }] },
    ...(R.zones ? [] : [{ type: 'notice', tone: 'warn', title: 'Anschluss ohne LED-Anzahl gefunden', text: 'An D_LED1 (B550 GAMING X V2), D_LED2 (B550 GAMING X V2) ist noch keine LED-Zahl eingestellt – dort hängen meist die RGB-Lüfter oder LED-Streifen. Unter „Geräte & Anschlüsse“ die Anzahl eintragen (z. B. 3 Lüfter × 8 LEDs = 24).' }]),
    { type: 'presets', action: 'preset', items: [...mockPresets.map((p) => ({ id: p[0], name: p[1], sub: p[2], colors: p[3], effect: p[4], active: R.preset === p[0], animated: !!p[5] })), { id: 'custom', name: 'Eigene Farben', sub: 'Unter „Eigene Farben“ zusammenstellen', colors: R.colors, effect: 'Welle', active: R.preset === 'custom', animated: true }] },
    { type: 'slider', key: 'brightness', label: 'Helligkeit', value: R.brightness, min: 0, max: 100, unit: '%' },
    { type: 'group', id: 'custom', title: 'Eigene Farben & Tempo', icon: 'palette', collapsed: R.preset !== 'custom', sub: 'Bis zu 6 Farben, Effekt und Geschwindigkeit', blocks: [
      { type: 'colors', key: 'colors', value: R.colors, max: 6, label: 'Farben (1–6)' },
      { type: 'select', key: 'effect', label: 'Effekt', value: R.effect, options: [['static', 'Statisch'], ['gradient', 'Verlauf'], ['wave', 'Welle'], ['cycle', 'Farbwechsel'], ['breathe', 'Atmen'], ['fire', 'Flackern'], ['rainbow', 'Regenbogen'], ['temp', 'Temperatur (GPU)']].map(([value, label]) => ({ value, label })) },
      { type: 'slider', key: 'speed_override', label: 'Tempo', value: R.speed_override, min: 0, max: 100, unit: '%' }] },
    { type: 'group', id: 'games', title: 'Beim Spielen', icon: 'gamepad', collapsed: true, sub: 'automatisch passend', blocks: [
      { type: 'toggle', key: 'match_game', label: 'Passende Vorlage zum Spiel', value: true, hint: 'Z. B. GTA → Vice City, Cyberpunk → Night City.' },
      { type: 'select', key: 'game_preset', label: 'Sonst beim Spielen', value: '', options: opts }] },
    { type: 'group', id: 'devices', title: 'Geräte & Anschlüsse', icon: 'bulb', collapsed: !!R.zones, sub: '5 Geräte · 73 LEDs', blocks: [
      { type: 'list', items: devs.map(([n, k, l]) => ({ title: n, sub: `${k} · ${l} LEDs`, switch: !R.off[n], action: 'device', payload: n })) },
      { type: 'number', key: 'zone:0:1', action: 'zone', label: 'D_LED1 – B550 GAMING X V2', value: R.zones || 0, min: 0, max: 240, unit: 'LEDs', hint: 'Anzahl aller LEDs an diesem Anschluss (Lüfter × LEDs pro Lüfter).' },
      { type: 'number', key: 'zone:0:2', action: 'zone', label: 'D_LED2 – B550 GAMING X V2', value: 0, min: 0, max: 240, unit: 'LEDs' },
      { type: 'buttons', items: [{ label: 'Geräte neu einlesen', action: 'rescan', icon: 'refresh' }] }] },
  ];
}
function mockFanUi() {
  const S = mockPlugState.s, opts = [{ value: '', label: '– nicht umschalten –' }, { value: 'C:\\FanControl\\Configurations\\Leise.json', label: 'Leise' }, { value: 'C:\\FanControl\\Configurations\\Spielen.json', label: 'Spielen' }, { value: 'C:\\FanControl\\Configurations\\Vollgas.json', label: 'Vollgas' }];
  return [
    { type: 'status', items: [{ label: 'Fan Control', value: 'läuft', tone: 'ok', icon: 'fan' }, { label: 'Aktives Profil', value: 'Spielen', sub: 'für Cyberpunk 2077', icon: 'layers' },
      { label: 'Gerade im Spiel', value: 'Cyberpunk 2077', tone: 'ok', icon: 'gamepad' }, { label: 'Grafikkarte', value: '71 °C', sub: 'Lüfter 54 % · Last 97 %', tone: 'ok', icon: 'thermo', meter: 68 }] },
    { type: 'toggle', key: 'auto', label: 'Beim Spielen automatisch umschalten', value: S.auto, hint: 'Lumen erkennt laufende Spiele aus deiner Bibliothek – egal ob über Lumen oder direkt gestartet.' },
    { type: 'select', key: 'normal', label: 'Profil normal', value: S.normal, options: opts },
    { type: 'select', key: 'game', label: 'Profil beim Spielen', value: S.game, options: opts },
    { type: 'buttons', items: [{ label: 'Normal jetzt', action: 'apply', payload: 'normal', icon: 'moon' }, { label: 'Spielen jetzt', action: 'apply', payload: 'game', icon: 'bolt', primary: true }] },
    { type: 'group', id: 'pergame', title: 'Eigenes Profil pro Spiel', icon: 'gamepad', collapsed: true, sub: 'z. B. Vollgas für Cyberpunk, leise für Stardew Valley', blocks: [
      { type: 'pair', action: 'add_game', label: 'Hinzufügen', fields: [{ key: 'game', placeholder: 'Spiel wählen …', options: mockGames.slice(0, 8).map((g) => ({ value: g.id, label: g.name })) }, { key: 'cfg', placeholder: 'Profil …', options: opts.slice(1) }] }] },
    { type: 'group', id: 'advanced', title: 'Erweitert', icon: 'gear', collapsed: true, sub: 'Verzögerung, Hitze-Warnung, Sensor-Datei, LibreHardwareMonitor', blocks: [
      { type: 'number', key: 'delay', label: 'Zurückschalten nach', value: S.delay, min: 0, max: 600, step: 10, unit: 'Sek.', hint: 'Hält die Lüfter nach dem Spiel noch kurz oben.' },
      { type: 'number', key: 'alert', label: 'Warnen, wenn die Grafikkarte heißer wird als', value: S.alert, min: 0, max: 100, unit: '°C', hint: '0 = aus.' },
      { type: 'toggle', key: 'sensor', label: 'Sensor-Datei für Fan Control schreiben', value: !!S.sensor, hint: 'Ohne Profilwechsel.' },
      { type: 'buttons', items: [{ label: 'Fan Control öffnen', action: 'open_fc', icon: 'external' }, { label: 'Profil-Ordner', action: 'open_dir', icon: 'folder' }] }] },
  ];
}
var mockSrc = [['steam', 'Steam', 'shops', 'Preise, Angebote, Bewertungen'], ['gog', 'GOG', 'shops', 'DRM-freie Spiele, Angebote'], ['epic', 'Epic', 'shops', 'Gratis-Aktionen der Woche'],
  ['itad', 'IsThereAnyDeal', 'shops', 'Über 30 Shops, Bestpreis-Verlauf'], ['cheapshark', 'CheapShark', 'shops', 'Weitere Shops, Preise ≈ umgerechnet'], ['itch', 'itch.io', 'indie', 'Indie-Spiele, viele gratis'],
  ['freetogame', 'FreeToGame', 'indie', 'Free-to-Play-Spiele'], ['gamerpower', 'GamerPower', 'indie', 'Gratis-Aktionen aller Shops'], ['github', 'GitHub', 'opensource', 'Open-Source-Spiele']]
  .map(([key, name, group, desc]) => ({ key, name, group, desc, on: key !== 'itad', needsKey: key === 'itad' }));
var mockOss = [['0 A.D.', 3200, 'C++', ['strategy']], ['Veloren', 6100, 'Rust', ['rpg', 'openworld', 'multiplayer']], ['SuperTuxKart', 5000, 'C++', ['racing']], ['Mindustry', 23000, 'Java', ['strategy', 'indie']]]
  .map(([title, stars, language, tags], i) => ({ key: 'o' + i, title, images: [], tags: [...tags, 'opensource'], kinds: ['opensource'], meta: { stars, language, license: 'GPL-3.0' }, shops: ['GitHub'], best: { shop: 'GitHub', price: 0, regular: null, cut: 0, url: 'https://github.com', currency: 'EUR' } }));
var mockShots = Array.from({ length: 5 }, (_, i) => { const svg = (w, h) => 'data:image/svg+xml;utf8,' + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="hsl(${i * 60},60%,35%)"/><stop offset="1" stop-color="hsl(${i * 60 + 40},70%,15%)"/></linearGradient></defs><rect width="100%" height="100%" fill="url(#g)"/><text x="50%" y="55%" font-size="${h / 6}" fill="white" fill-opacity=".4" text-anchor="middle" font-family="sans-serif">Screenshot ${i + 1}</text></svg>`); return { thumb: svg(320, 180), full: svg(1600, 900) }; });
var mockCols = [{ id: 'c0', name: 'Mit Freunden', games: ['steam:7', 'epic:8', 'epic:11'] }];
var mockSystem = { profile: { gpu: 'NVIDIA GeForce RTX 3070', cpu: 'AMD Ryzen 5 5600X 6-Core Processor', ram_gb: 16, gpu_score: 130, cpu_score: 155 }, override: {}, gpus: [] };
var mockPerf = { level: 'good', title: 'Läuft flüssig', text: 'Empfohlene Anforderungen erfüllt – hohe Details, ~60 FPS in 1080p', storage: '70 GB SSD', parts: [
  { key: 'gpu', label: 'Grafikkarte', mine: 130, min: 40, rec: 90, level: 'good', min_text: 'GTX 970 / RX 470', rec_text: 'RTX 2060 Super / RX 5700 XT' },
  { key: 'cpu', label: 'Prozessor', mine: 155, min: 65, rec: 125, level: 'good', min_text: 'i5-4670K / Ryzen 3 1200', rec_text: 'i7-8700K / Ryzen 5 3600X' },
  { key: 'ram', label: 'Arbeitsspeicher', mine: 16, min: 8, rec: 16, level: 'good', min_text: '8 GB RAM', rec_text: '16 GB RAM' }] };
var mockWish = [
  { key: 'w1', title: 'Baldur\'s Gate 3', images: [], tags: ['rpg', 'adventure'], added: Date.now() / 1000 - 864e3, target: 40, best: { shop: 'Gamesplanet', price: 38.99, regular: 59.99, cut: 35, url: 'https://example.com', currency: 'EUR' }, history: [[1, 59.99], [2, 59.99], [3, 49.99], [4, 44.99], [5, 38.99]], checked: Date.now() / 1000 - 1800, hit: true, change: -21 },
  { key: 'w2', title: 'Silent Hill 2', images: [], tags: ['horror', 'adventure'], added: Date.now() / 1000 - 3e5, target: 25, best: { shop: 'Steam', price: 48.99, regular: 69.99, cut: 30, url: 'https://example.com', currency: 'EUR' }, history: [[1, 69.99], [2, 59.99], [3, 48.99]], checked: Date.now() / 1000 - 1800, hit: false, change: -21 },
  { key: 'w3', title: 'Hollow Knight: Silksong', images: [], tags: ['action', 'indie'], added: Date.now() / 1000 - 9e4, target: null, best: { shop: 'GOG', price: 19.99, regular: 19.99, cut: 0, url: 'https://example.com', currency: 'EUR' }, history: [[1, 19.99]], checked: Date.now() / 1000 - 1800, hit: false, change: null },
];
var mockFree = [['Mystery Island', 'now', 24.99], ['Neon Drift', 'now', 19.99], ['Kingdom of Ash', 'soon', 29.99]].map(([title, status, reg], i) => ({
  key: 'f' + i, title, images: [], tags: [], shops: ['Epic Games Store'], free: { status, start: new Date(Date.now() + (status === 'soon' ? 6 : -1) * 864e5).toISOString(), until: new Date(Date.now() + (status === 'soon' ? 13 : 6) * 864e5).toISOString() },
  best: { shop: 'Epic Games Store', price: status === 'now' ? 0 : reg, regular: reg, cut: status === 'now' ? 100 : 0, url: 'https://example.com', currency: 'EUR', approx: false } }));
