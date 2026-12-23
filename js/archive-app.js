const VIEWS = ["tree", "artifacts", "timeline", "places", "summary"];
const BASE = new URL(".", window.location.href);

const state = {
  archive: null,
  view: "tree",
  rootId: "dante-borgese",
  fan: { x: 0, y: 0, k: 1 },
  treeMode: "tree",
  artifactsMode: "gallery",
  timelineMode: "stories",
  filters: { branch: "all", person: "all", kind: "all" },
  personTab: "story",
  viewer: null,
  viewerZoom: 1,
  showInfo: true,
  map: null,
};

const $ = (sel, root = document) => root.querySelector(sel);
const peopleById = () => Object.fromEntries(state.archive.people.map((p) => [p.id, p]));
const sourcesById = () => Object.fromEntries(state.archive.sources.map((s) => [s.id, s]));
const artifactsById = () => Object.fromEntries(state.archive.artifacts.map((a) => [a.id, a]));

function asset(path) {
  return new URL(path, BASE).href;
}

function displayName(person) {
  if (!person) return "Unknown";
  return person.name;
}

function shortName(person) {
  if (!person) return "Unknown";
  if (person.living) return person.name;
  return person.name;
}

function fanLabel(person, depth = 1) {
  if (!person) return "";
  const base = person.name.replace(/\s*\([^)]*\)\s*$/, "");
  if (depth >= 1) {
    const parts = base.split(" ");
    return parts[0];
  }
  return base;
}

function renderMarkdown(text) {
  const escaped = String(text || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
  return escaped.replace(/\[([^\]]+)\]\((https?:[^)]+)\)/g, '<a href="$2" target="_blank" rel="noreferrer">$1</a>');
}

function yearsLabel(person) {
  if (!person || person.living) return "";
  const match = person.name.match(/\(([^)]+)\)/);
  return match ? match[1] : "";
}

function confidencePill(value) {
  const key = value === "family-story" ? "family-story" : value || "likely";
  const label = key === "family-story" ? "Family story" : key[0].toUpperCase() + key.slice(1);
  return `<span class="pill ${key}">${label}</span>`;
}

function leads() {
  return state.archive.leads || [];
}

function leadsForPerson(personId) {
  return leads().filter((lead) => (lead.person_ids || []).includes(personId));
}

function placeKey(name) {
  return String(name || "").toLowerCase().replace(/,?\s*italy$/, "").trim();
}

function leadsForPlace(placeName) {
  const key = placeKey(placeName);
  return leads().filter((lead) => (lead.places || []).some((place) => placeKey(place) === key || placeKey(place).includes(key) || key.includes(placeKey(place))));
}

function statusPill(status) {
  const label = String(status || "open").replace("_", " ");
  return `<span class="pill lead-${status || "open"}">${label}</span>`;
}

function piecePill(status) {
  const key = status || "needed";
  return `<span class="pill piece-${key}">${key}</span>`;
}

function renderPuzzlePieces(lead) {
  const pieces = lead.puzzle_pieces || [];
  if (!pieces.length) return "";
  return `
    <h4>Puzzle Pieces to Confirm</h4>
    <ol class="puzzle-list">
      ${pieces.map((piece) => `
        <li>
          <div class="puzzle-head">${piecePill(piece.status)} <strong>${piece.what_to_look_for}</strong></div>
          <p class="quiet">${piece.where_to_look}</p>
          <p>${piece.what_it_proves}</p>
        </li>`).join("")}
    </ol>`;
}

function renderLeadCard(lead, { compact = false } = {}) {
  const people = (lead.person_ids || []).map((id) => peopleById()[id]).filter(Boolean);
  return `
    <article class="lead-card" id="${lead.id}">
      <p class="quiet">${statusPill(lead.status)} ${confidencePill(lead.confidence)}</p>
      <h3>${lead.title}</h3>
      <p class="quiet">Research lead, not a confirmed tree fact.</p>
      ${people.length ? `<div class="person-pills">${people.map((person) => `<button type="button" data-person="${person.id}">${shortName(person)}</button>`).join("")}</div>` : ""}
      ${renderPuzzlePieces(lead)}
      ${compact ? "" : `
        ${lead.supporting_evidence?.length ? `<h4>Supporting evidence</h4><ul>${lead.supporting_evidence.map((item) => `<li>${item}</li>`).join("")}</ul>` : ""}
        ${lead.conflicts_or_caveats?.length ? `<h4>Conflicts or caveats</h4><ul>${lead.conflicts_or_caveats.map((item) => `<li>${item}</li>`).join("")}</ul>` : ""}
        ${lead.dna_matches?.length ? `<h4>DNA matches</h4><ul>${lead.dna_matches.map((match) => `<li>${match.name_or_handle}${match.cm ? ` · ${match.cm} cM` : ""}${match.relationship_estimate ? ` · ${match.relationship_estimate}` : ""}${match.notes ? ` — ${match.notes}` : ""}</li>`).join("")}</ul>` : ""}
        ${lead.negative_search_log?.length ? `<h4>Negative search log</h4><ul>${lead.negative_search_log.map((item) => `<li>${item.date}: ${item.source_checked} — ${item.outcome}</li>`).join("")}</ul>` : ""}
        ${lead.needs_family_input && lead.family_question ? `<p class="family-question"><strong>Family question.</strong> ${lead.family_question}</p>` : ""}
        ${lead.updates?.length ? `<h4>Updates</h4><ul>${lead.updates.map((item) => `<li>${item.date}: ${item.note}</li>`).join("")}</ul>` : ""}
      `}
    </article>`;
}

function branchColor(branch) {
  return state.archive.branches[branch]?.color || "#7D8F69";
}

async function loadArchive() {
  const res = await fetch(asset("data/archive.json"));
  if (!res.ok) throw new Error("Could not load archive data");
  state.archive = await res.json();
  state.rootId = state.archive.defaultRoot || "dante-borgese";
}

function closeOverlays() {
  $("#person-drawer").hidden = true;
  $("#place-drawer").hidden = true;
  $("#viewer").hidden = true;
}

function setView(view) {
  state.view = VIEWS.includes(view) ? view : "tree";
  closeOverlays();
  location.hash = state.view;
  document.querySelectorAll(".pill-nav button").forEach((btn) => {
    btn.setAttribute("aria-current", btn.dataset.view === state.view ? "page" : "false");
  });
  render();
}

function render() {
  const stage = $("#stage");
  if (state.view === "tree") {
    if (state.treeMode === "fan") renderFan(stage);
    else renderTree(stage);
  }
  if (state.view === "artifacts") renderArtifacts(stage);
  if (state.view === "timeline") renderTimeline(stage);
  if (state.view === "places") renderPlaces(stage);
  if (state.view === "summary") renderSummary(stage);
  renderContext();
}

function renderContext() {
  const bar = $("#context-bar");
  if (state.view === "tree") {
    bar.innerHTML = `
      <button type="button" data-act="mode-tree" aria-pressed="${state.treeMode === "tree"}">Tree</button>
      <button type="button" data-act="mode-fan" aria-pressed="${state.treeMode === "fan"}">Fan</button>
      <button type="button" data-act="zoom-in">+</button>
      <button type="button" data-act="zoom-out">−</button>
      <button type="button" data-act="zoom-reset">Reset</button>`;
  } else if (state.view === "artifacts") {
    bar.innerHTML = `
      <button type="button" data-act="gallery" aria-pressed="${state.artifactsMode === "gallery"}">Gallery</button>
      <button type="button" data-act="index" aria-pressed="${state.artifactsMode === "index"}">Index</button>`;
  } else if (state.view === "timeline") {
    bar.innerHTML = `
      <button type="button" data-act="stories" aria-pressed="${state.timelineMode === "stories"}">Stories</button>
      <button type="button" data-act="all" aria-pressed="${state.timelineMode === "all"}">All events</button>`;
  } else if (state.view === "places") {
    bar.innerHTML = `<button type="button" data-act="fit-map">Fit map</button>`;
  } else {
    bar.innerHTML = `<button type="button" data-act="top">Top</button>`;
  }
}

function ancestorsOf(rootId, depth = 4) {
  const byId = peopleById();
  const rings = [[{ id: rootId, ahn: 1 }]];
  for (let d = 1; d <= depth; d += 1) {
    const prev = rings[d - 1];
    const ring = [];
    prev.forEach((node) => {
      const person = byId[node.id];
      const parents = person?.parents || [];
      ring.push({ id: parents[0] || null, ahn: node.ahn * 2 });
      ring.push({ id: parents[1] || null, ahn: node.ahn * 2 + 1 });
    });
    rings.push(ring);
  }
  return rings;
}

function bindPanZoom(wrap, pan) {
  let dragging = false;
  let moved = false;
  let last = null;
  wrap.addEventListener("pointerdown", (ev) => {
    dragging = true;
    moved = false;
    last = { x: ev.clientX, y: ev.clientY };
  });
  wrap.addEventListener("pointermove", (ev) => {
    if (!dragging) return;
    const dx = ev.clientX - last.x;
    const dy = ev.clientY - last.y;
    if (Math.hypot(dx, dy) > 3) moved = true;
    if (!moved) return;
    state.fan.x += dx;
    state.fan.y += dy;
    last = { x: ev.clientX, y: ev.clientY };
    pan.style.transform = `translate(${state.fan.x}px, ${state.fan.y}px) scale(${state.fan.k})`;
  });
  wrap.addEventListener("pointerup", () => { dragging = false; });
  wrap.addEventListener("wheel", (ev) => {
    ev.preventDefault();
    state.fan.k = Math.min(2.8, Math.max(0.45, state.fan.k + (ev.deltaY < 0 ? 0.08 : -0.08)));
    pan.style.transform = `translate(${state.fan.x}px, ${state.fan.y}px) scale(${state.fan.k})`;
  }, { passive: false });
  wrap.querySelectorAll("[data-person]").forEach((node) => {
    node.addEventListener("click", (ev) => {
      if (moved) {
        ev.preventDefault();
        return;
      }
      openPerson(node.dataset.person);
    });
    node.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" || ev.key === " ") {
        ev.preventDefault();
        openPerson(node.dataset.person);
      }
    });
  });
  return () => moved;
}

function generationMap() {
  const byId = peopleById();
  const gen = {};
  function depth(id, seen = new Set()) {
    if (gen[id] != null) return gen[id];
    if (seen.has(id)) return 0;
    seen.add(id);
    const parents = (byId[id]?.parents || []).filter((pid) => byId[pid]);
    gen[id] = parents.length ? Math.max(...parents.map((pid) => depth(pid, seen))) + 1 : 0;
    return gen[id];
  }
  Object.keys(byId).forEach((id) => depth(id));
  return gen;
}

function treeNode(person) {
  const years = person.living ? "" : yearsLabel(person);
  return `<button type="button" class="tree-node ${person.branch || ""}" data-person="${person.id}" tabindex="0">
    <strong>${person.name.replace(/\s*\([^)]*\)\s*$/, "")}</strong>
    ${years ? `<span>${years}</span>` : ""}
  </button>`;
}

function renderTree(stage) {
  const byId = peopleById();
  const gen = generationMap();
  const maxGen = Math.max(...Object.values(gen), 0);
  const rows = [];
  for (let g = 0; g <= maxGen; g += 1) {
    const people = state.archive.people.filter((person) => gen[person.id] === g);
    const groups = [];
    const used = new Set();
    people.forEach((person) => {
      if (used.has(person.id)) return;
      const parentKey = (person.parents || []).slice().sort().join("|") || `solo-${person.id}`;
      const siblings = people.filter((other) => ((other.parents || []).slice().sort().join("|") || `solo-${other.id}`) === parentKey);
      const order = (byId[person.parents?.[0]]?.children || []);
      siblings.sort((a, b) => {
        const ai = order.indexOf(a.id);
        const bi = order.indexOf(b.id);
        return (ai === -1 ? 999 : ai) - (bi === -1 ? 999 : bi);
      });
      siblings.forEach((sib) => used.add(sib.id));
      const parents = (person.parents || []).map((pid) => byId[pid]).filter(Boolean);
      groups.push({ parents, siblings });
    });
    rows.push(`
      <section class="gen-row">
        <p class="gen-label">Generation ${g + 1}</p>
        <div class="gen-groups">
          ${groups.map((group) => `
            <div class="family-group">
              ${group.parents.length ? `<p class="quiet">${group.parents.map((parent) => parent.name.replace(/\s*\([^)]*\)\s*$/, "")).join(" + ")}</p>` : `<p class="quiet">No parents named yet</p>`}
              <div class="sib-row">${group.siblings.map(treeNode).join("")}</div>
            </div>`).join("")}
        </div>
      </section>`);
  }
  stage.innerHTML = `
    <section class="view fan-wrap" id="tree-wrap">
      <div class="tree-pan" id="tree-pan" style="transform:translate(${state.fan.x}px, ${state.fan.y}px) scale(${state.fan.k})">
        ${rows.join("")}
      </div>
    </section>`;
  bindPanZoom($("#tree-wrap"), $("#tree-pan"));
}

function renderFan(stage) {
  const byId = peopleById();
  const rings = ancestorsOf(state.rootId, 4);
  const size = 1100;
  const cx = size / 2;
  const cy = size / 2;
  const ringR = [0, 150, 250, 355, 470];
  let slices = "";
  rings.forEach((ring, depth) => {
    if (depth === 0) {
      const person = byId[state.rootId];
      slices += `<g class="fan-slice" data-person="${state.rootId}">
        <circle cx="${cx}" cy="${cy}" r="92" fill="${branchColor(person?.branch)}" opacity="0.9"></circle>
        <text class="fan-label" x="${cx}" y="${cy - 6}" text-anchor="middle" font-size="18">${fanLabel(person, 0)}</text>
        <text class="fan-meta" x="${cx}" y="${cy + 16}" text-anchor="middle" font-size="12">${yearsLabel(person)}</text>
      </g>`;
      return;
    }
    const inner = ringR[depth - 1] + (depth === 1 ? 96 : 8);
    const outer = ringR[depth];
    const sweep = (Math.PI * 2) / ring.length;
    ring.forEach((node, i) => {
      const start = -Math.PI / 2 + i * sweep;
      const end = start + sweep;
      const person = node.id ? byId[node.id] : null;
      const path = arcPath(cx, cy, inner, outer, start, end);
      const mid = (start + end) / 2;
      const lx = cx + Math.cos(mid) * ((inner + outer) / 2);
      const ly = cy + Math.sin(mid) * ((inner + outer) / 2);
      const fill = person ? branchColor(person.branch) : "#e7dfd0";
      slices += `<g class="fan-slice" ${person ? `data-person="${person.id}" tabindex="0" role="button"` : ""}>
        <path d="${path}" fill="${fill}" opacity="${person ? 0.88 : 0.7}" stroke="#f4efe4" stroke-width="2"></path>
        ${person ? `<text class="fan-label" x="${lx}" y="${ly}" text-anchor="middle" font-size="${depth > 2 ? 12 : 14}">${fanLabel(person, depth)}</text>` : ""}
      </g>`;
    });
  });

  stage.innerHTML = `
    <section class="view fan-wrap" id="fan-wrap">
      <svg class="fan-svg" viewBox="0 0 ${size} ${size}" id="fan-svg">
        <g id="fan-pan" transform="translate(${state.fan.x} ${state.fan.y}) scale(${state.fan.k})">${slices}</g>
      </svg>
    </section>`;

  const wrap = $("#fan-wrap");
  const pan = $("#fan-pan");
  let dragging = false;
  let moved = false;
  let last = null;
  const apply = () => pan.setAttribute("transform", `translate(${state.fan.x} ${state.fan.y}) scale(${state.fan.k})`);
  wrap.addEventListener("pointerdown", (ev) => {
    dragging = true;
    moved = false;
    last = { x: ev.clientX, y: ev.clientY };
  });
  wrap.addEventListener("pointermove", (ev) => {
    if (!dragging) return;
    const dx = ev.clientX - last.x;
    const dy = ev.clientY - last.y;
    if (Math.hypot(dx, dy) > 3) moved = true;
    if (!moved) return;
    state.fan.x += dx;
    state.fan.y += dy;
    last = { x: ev.clientX, y: ev.clientY };
    apply();
  });
  wrap.addEventListener("pointerup", () => { dragging = false; });
  wrap.addEventListener("wheel", (ev) => {
    ev.preventDefault();
    state.fan.k = Math.min(2.8, Math.max(0.55, state.fan.k + (ev.deltaY < 0 ? 0.08 : -0.08)));
    apply();
  }, { passive: false });
  wrap.querySelectorAll("[data-person]").forEach((node) => {
    node.addEventListener("click", (ev) => {
      if (moved) {
        ev.preventDefault();
        return;
      }
      openPerson(node.dataset.person);
    });
    node.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" || ev.key === " ") {
        ev.preventDefault();
        openPerson(node.dataset.person);
      }
    });
  });
}

function arcPath(cx, cy, inner, outer, start, end) {
  const p = (r, a) => [cx + Math.cos(a) * r, cy + Math.sin(a) * r];
  const [x1, y1] = p(outer, start);
  const [x2, y2] = p(outer, end);
  const [x3, y3] = p(inner, end);
  const [x4, y4] = p(inner, start);
  const large = end - start > Math.PI ? 1 : 0;
  return `M ${x1} ${y1} A ${outer} ${outer} 0 ${large} 1 ${x2} ${y2} L ${x3} ${y3} A ${inner} ${inner} 0 ${large} 0 ${x4} ${y4} Z`;
}

function filteredArtifacts() {
  return state.archive.artifacts.filter((item) => {
    if (state.filters.branch !== "all" && item.branch !== state.filters.branch) return false;
    if (state.filters.person !== "all" && !item.people.includes(state.filters.person)) return false;
    if (state.filters.kind !== "all" && item.kind !== state.filters.kind) return false;
    return true;
  });
}

function renderArtifacts(stage) {
  const items = filteredArtifacts();
  const people = state.archive.people.filter((p) => !p.living).sort((a, b) => a.name.localeCompare(b.name));
  const kinds = [...new Set(state.archive.artifacts.map((a) => a.kind))];
  const filters = `
    <div class="filters">
      ${["all", "borgese", "farinella", "saracco", "mariotti"].map((b) => `<button class="chip ${b === "all" ? "" : b}" data-filter="branch" data-value="${b}" aria-pressed="${state.filters.branch === b}">${b === "all" ? "All branches" : state.archive.branches[b].label}</button>`).join("")}
      <select data-filter="person">
        <option value="all">All people</option>
        ${people.map((p) => `<option value="${p.id}" ${state.filters.person === p.id ? "selected" : ""}>${shortName(p)}</option>`).join("")}
      </select>
      <select data-filter="kind">
        <option value="all">All record types</option>
        ${kinds.map((k) => `<option value="${k}" ${state.filters.kind === k ? "selected" : ""}>${k}</option>`).join("")}
      </select>
    </div>`;
  let body = "";
  if (state.artifactsMode === "gallery") {
    body = `<div class="masonry">${items.map((item) => `
      <article class="artifact-card" data-artifact="${item.id}">
        <img src="${asset(item.file)}" alt="${item.caption}" loading="lazy">
        <div class="pad">
          <h3>${item.caption}</h3>
          <div class="meta">${item.date || "Undated"} · ${item.kind}</div>
        </div>
      </article>`).join("")}</div>`;
  } else {
    body = `<table class="index-table"><thead><tr><th>Artifact</th><th>Date</th><th>Type</th><th>People</th></tr></thead><tbody>
      ${items.map((item) => `<tr data-artifact="${item.id}"><td>${item.caption}</td><td>${item.date || "—"}</td><td>${item.kind}</td><td>${item.people.map((id) => shortName(peopleById()[id])).join(", ")}</td></tr>`).join("")}
    </tbody></table>`;
  }
  stage.innerHTML = `<section class="view">${filters}${body}</section>`;
  stage.querySelectorAll("[data-filter]").forEach((el) => {
    el.addEventListener("click", () => {
      if (el.dataset.filter && el.dataset.value) {
        state.filters[el.dataset.filter] = el.dataset.value;
        renderArtifacts(stage);
      }
    });
    el.addEventListener("change", () => {
      state.filters[el.dataset.filter] = el.value;
      renderArtifacts(stage);
    });
  });
  stage.querySelectorAll("[data-artifact]").forEach((el) => {
    el.addEventListener("click", () => openViewer(el.dataset.artifact));
  });
}

function renderTimeline(stage) {
  const items = state.archive.timeline.filter((item) => state.timelineMode === "all" || item.kind === "story");
  const years = [...new Set(items.map((item) => item.year).filter(Boolean))];
  stage.innerHTML = `
    <section class="view timeline-layout">
      <aside class="year-rail">${years.map((year) => `<button type="button" data-year="${year}">${year}</button>`).join("")}</aside>
      <div>
        ${items.map((item) => `
          <article class="story-card" id="year-${item.year || "story"}-${item.id}">
            <div class="meta">${item.date || (item.kind === "story" ? "Family story" : "Undated")}</div>
            <h2>${item.title}</h2>
            ${confidencePill(item.confidence)}
            <p>${renderMarkdown(item.text)}</p>
            <div class="person-pills">${item.people.map((id) => {
              const person = peopleById()[id];
              return person ? `<button type="button" data-person="${id}">${shortName(person)}</button>` : "";
            }).join("")}</div>
          </article>`).join("")}
      </div>
    </section>`;
  stage.querySelectorAll("[data-person]").forEach((btn) => btn.addEventListener("click", () => openPerson(btn.dataset.person)));
  stage.querySelectorAll("[data-year]").forEach((btn) => btn.addEventListener("click", () => {
    const target = stage.querySelector(`[id^="year-${btn.dataset.year}-"]`);
    target?.scrollIntoView({ behavior: "smooth", block: "start" });
  }));
}

function renderPlaces(stage) {
  stage.innerHTML = `<section class="view"><div id="map"></div></section>`;
  if (state.map) {
    state.map.remove();
    state.map = null;
  }
  const map = L.map("map", { scrollWheelZoom: true }).setView([41.5, -30], 3);
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: "&copy; OpenStreetMap",
    maxZoom: 18,
  }).addTo(map);
  const bounds = [];
  const skipPins = new Set(["Palermo", "Italy"]);
  state.archive.places.filter((place) => !skipPins.has(place.name)).forEach((place) => {
    const lat = place.lat;
    const lng = place.lng;
    const marker = L.circleMarker([lat, lng], {
      radius: 9,
      color: "#1c1917",
      weight: 1,
      fillColor: "#b56a4a",
      fillOpacity: 0.85,
    }).addTo(map);
    marker.bindTooltip(place.name);
    marker.on("click", () => openPlace(place.id));
    bounds.push([lat, lng]);
  });
  if (bounds.length) map.fitBounds(bounds, { padding: [40, 40] });
  state.map = map;
  setTimeout(() => map.invalidateSize(), 50);
}

function renderSummary(stage) {
  const byId = peopleById();
  const sources = sourcesById();
  const footnotes = [];
  const note = (sourceId) => {
    const source = sources[sourceId];
    if (!source) return "";
    let idx = footnotes.findIndex((item) => item.id === sourceId);
    if (idx === -1) {
      footnotes.push(source);
      idx = footnotes.length - 1;
    }
    return `<button class="fn" data-fn="${idx + 1}">${idx + 1}</button>`;
  };
  const chapter = (title, ids) => {
    const blocks = ids.map((id) => byId[id]).filter(Boolean).map((person) => {
      if (person.living) {
        return `<p><strong>${person.name}</strong> — living relative, name and family links only.</p>`;
      }
      const cites = `<span class="fn-group">${(person.sources || []).slice(0, 3).map(note).join("")}</span>`;
      const nee = person.married_names?.length && person.birth_name && person.birth_name !== person.name.replace(/\s*\([^)]*\)\s*$/, "")
        ? ` née ${person.birth_name}`
        : "";
      return `<p><strong>${person.name}</strong>${nee}. ${person.summary || ""} ${cites}</p>`;
    }).join("");
    return `<h2>${title}</h2>${blocks}`;
  };
  stage.innerHTML = `
    <article class="view book">
      <p class="quiet">A digital family history book. Every chapter cites records or family stories already in this archive.</p>
      <h1>The Borgese family archive</h1>
      <p>Four lines meet in this book: Borgese of Misilmeri, Farinella of New York, Saracco of Castelnuovo Belbo, and Mariotti of Pesaro. Confirmed facts rest on records. Family stories are marked as such.</p>
      ${chapter("Borgese", ["tommaso-borgese-misilmeri", "angela-portanova", "giovanni-borgese-1886", "paul-borgese-1895", "borgese-brother-of-paul", "thomas-borgese-1915", "thomas-borgese-1929"])}
      ${chapter("Farinella", ["francesco-farinella", "rosa-leone", "josephine-farinella-1904", "peter-farinella-1907", "anthony-farinella", "charlie-farinella"])}
      ${chapter("Saracco", ["angelo-saracco", "palmerina-soave", "saracco-sister-oldest", "pierino-saracco", "pasqualina-saracco", "giovanni-saracco-1903", "dina-saracco"])}
      ${chapter("Mariotti", ["lucia-cherry", "maria-della-costanza", "enrico-mariotti-1878", "guido-mariotti-1904", "elisa-mariotti-1907", "tersilla-mariotti", "raphael-mariotti-1911"])}
      <h2>Open Research Leads</h2>
      <p>These leads are kept separate from confirmed tree facts. A lead is not a biography.</p>
      ${leads().map((lead) => renderLeadCard(lead)).join("")}
      <ol class="footnotes">${footnotes.map((source, i) => `<li id="fn-${i + 1}">${source.title}${source.url ? ` · <a href="${source.url}" target="_blank" rel="noreferrer">source</a>` : ""}</li>`).join("")}</ol>
    </article>`;
  stage.querySelectorAll("[data-fn]").forEach((btn) => btn.addEventListener("click", () => {
    document.getElementById(`fn-${btn.dataset.fn}`)?.scrollIntoView({ behavior: "smooth" });
  }));
  stage.querySelectorAll("[data-person]").forEach((btn) => btn.addEventListener("click", () => openPerson(btn.dataset.person)));
}

function openPerson(id) {
  const person = peopleById()[id];
  if (!person) return;
  const drawer = $("#person-drawer");
  drawer.hidden = false;
  const artifacts = state.archive.artifacts.filter((item) => item.people.includes(id));
  const family = [
    ...(person.parents || []).map((pid) => ["Parent", pid]),
    ...(person.spouses || []).map((pid) => ["Spouse", pid]),
    ...(person.children || []).map((pid) => ["Child", pid]),
  ];
  const tabs = {
    story: person.living
      ? `<p>Living relative. Name and family links only.</p>`
      : `<p>${person.summary || ""}</p>${confidencePill(person.confidence)}
         <ul class="life-list">
           ${person.birth_date ? `<li>Born ${person.birth_date}${person.birth_place ? ` · ${person.birth_place}` : ""}</li>` : ""}
           ${person.death_date ? `<li>Died ${person.death_date}${person.death_place ? ` · ${person.death_place}` : ""}</li>` : ""}
         </ul>`,
    family: `<ul class="life-list">${family.map(([rel, pid]) => {
      const other = peopleById()[pid];
      return other ? `<li>${rel}: <button type="button" class="chip" data-person="${pid}">${shortName(other)}</button></li>` : "";
    }).join("")}</ul>`,
    sources: `<ul class="life-list">${(person.sources || []).map((sid) => {
      const source = sourcesById()[sid];
      return source ? `<li>${source.title}${source.url ? ` · <a href="${source.url}" target="_blank" rel="noreferrer">link</a>` : ""}</li>` : "";
    }).join("")}</ul>`,
    notes: `${person.living
      ? `<p>No private notes are published for living relatives.</p>`
      : `<p>Birth name: ${person.birth_name || "—"}</p>
         <p>Married names: ${(person.married_names || []).join(", ") || "—"}</p>
         <p>Also known as: ${(person.also_known_as || []).join(", ") || "—"}</p>`}
      ${leadsForPerson(id).length ? `<h3>Research leads</h3>${leadsForPerson(id).map((lead) => renderLeadCard(lead)).join("")}` : `<p class="quiet">No research leads are linked to this person.</p>`}`,
  };
  drawer.innerHTML = `
    <button class="drawer-close" type="button" aria-label="Close">×</button>
    <p class="quiet">${state.archive.branches[person.branch]?.label || "Family"}</p>
    <h2>${displayName(person)}</h2>
    ${!person.living && person.married_names?.length && person.birth_name ? `<p class="quiet">née ${person.birth_name}</p>` : ""}
    <div class="tabs">
      ${["story", "family", "sources", "notes"].map((tab) => `<button class="tab" data-tab="${tab}" aria-selected="${state.personTab === tab}">${tab[0].toUpperCase() + tab.slice(1)}</button>`).join("")}
    </div>
    <div>${tabs[state.personTab]}</div>
    ${artifacts.length ? `<h3>Artifacts</h3><div class="thumbs">${artifacts.map((item) => `<button type="button" data-artifact="${item.id}"><img src="${asset(item.file)}" alt="${item.caption}"></button>`).join("")}</div>` : ""}
  `;
  drawer.querySelector(".drawer-close").onclick = () => { drawer.hidden = true; };
  drawer.querySelectorAll("[data-tab]").forEach((btn) => btn.onclick = () => {
    state.personTab = btn.dataset.tab;
    openPerson(id);
  });
  drawer.querySelectorAll("[data-person]").forEach((btn) => btn.onclick = () => openPerson(btn.dataset.person));
  drawer.querySelectorAll("[data-artifact]").forEach((btn) => btn.onclick = () => openViewer(btn.dataset.artifact));
}

function openPlace(id) {
  const place = state.archive.places.find((item) => item.id === id);
  if (!place) return;
  const drawer = $("#place-drawer");
  drawer.hidden = false;
  drawer.innerHTML = `
    <button class="drawer-close" type="button" aria-label="Close">×</button>
    <p class="quiet">${place.region || "Place"}</p>
    <h2>${place.name}</h2>
    <h3>Relatives</h3>
    <div class="person-pills">${place.people.map((pid) => {
      const person = peopleById()[pid];
      return person ? `<button type="button" data-person="${pid}">${shortName(person)}</button>` : "";
    }).join("") || "<p class='quiet'>No named relatives on this pin yet.</p>"}</div>
    <h3>Events</h3>
    <ul class="life-list">${place.events.map((ev) => `<li>${shortName(peopleById()[ev.personId])}: ${ev.label} ${confidencePill(ev.confidence)}</li>`).join("") || "<li class='quiet'>No dated events listed.</li>"}</ul>
    <h3>Records</h3>
    <div class="thumbs">${place.artifacts.map((aid) => {
      const item = artifactsById()[aid];
      return item ? `<button type="button" data-artifact="${aid}"><img src="${asset(item.file)}" alt="${item.caption}"></button>` : "";
    }).join("")}</div>
    ${leadsForPlace(place.name).length ? `<h3>Research leads</h3>${leadsForPlace(place.name).map((lead) => renderLeadCard(lead, { compact: true })).join("")}` : ""}`;
  drawer.querySelector(".drawer-close").onclick = () => { drawer.hidden = true; };
  drawer.querySelectorAll("[data-person]").forEach((btn) => btn.onclick = () => openPerson(btn.dataset.person));
  drawer.querySelectorAll("[data-artifact]").forEach((btn) => btn.onclick = () => openViewer(btn.dataset.artifact));
}

function openViewer(id) {
  const item = artifactsById()[id];
  if (!item) return;
  state.viewer = id;
  state.viewerZoom = 1;
  const viewer = $("#viewer");
  viewer.hidden = false;
  viewer.classList.toggle("solo", !state.showInfo);
  viewer.classList.toggle("show-info", state.showInfo);
  viewer.style.gridTemplateColumns = state.showInfo ? "1fr min(380px, 38vw)" : "1fr";
  const sources = (item.sources || []).map((sid) => sourcesById()[sid]).filter(Boolean);
  viewer.innerHTML = `
    <button class="icon-btn" style="left:1rem" data-close>Close</button>
    <button class="icon-btn" style="left:6rem" data-info>${state.showInfo ? "Hide info" : "Show info"}</button>
    <div class="viewer-stage"><img id="viewer-image" src="${asset(item.file)}" alt="${item.caption}"></div>
    <aside class="viewer-info">
      <p class="quiet">${item.kind} · ${item.date || "Undated"}</p>
      <h2>${item.caption}</h2>
      ${confidencePill(item.confidence)}
      <p>${item.people.map((pid) => shortName(peopleById()[pid])).filter(Boolean).join(", ")}</p>
      <h3>Citation</h3>
      <ul>${sources.map((source) => `<li>${source.title}${source.url ? ` · <a href="${source.url}" target="_blank" rel="noreferrer">link</a>` : ""}</li>`).join("") || "<li>Archive scan</li>"}</ul>
    </aside>`;
  const img = $("#viewer-image");
  img.onclick = () => {
    state.viewerZoom = state.viewerZoom === 1 ? 2 : 1;
    img.style.transform = `scale(${state.viewerZoom})`;
  };
  viewer.querySelector("[data-close]").onclick = () => { viewer.hidden = true; };
  viewer.querySelector("[data-info]").onclick = () => {
    state.showInfo = !state.showInfo;
    openViewer(id);
  };
}

function openSearch() {
  const modal = $("#search-modal");
  modal.hidden = false;
  const input = $("#search-input");
  input.value = "";
  $("#search-results").innerHTML = "";
  input.focus();
}

function closeSearch() {
  $("#search-modal").hidden = true;
}

function runSearch(query) {
  const q = query.trim().toLowerCase();
  const hits = [];
  if (!q) {
    $("#search-results").innerHTML = "";
    return;
  }
  state.archive.people.forEach((person) => {
    const blob = `${person.name} ${person.birth_name} ${(person.also_known_as || []).join(" ")} ${person.living ? "" : person.summary || ""}`.toLowerCase();
    if (blob.includes(q)) hits.push({ type: "Person", title: shortName(person), action: () => { setView("tree"); openPerson(person.id); } });
  });
  state.archive.stories.forEach((story) => {
    if (`${story.title} ${story.body}`.toLowerCase().includes(q)) {
      hits.push({ type: "Story", title: story.title, action: () => { state.timelineMode = "stories"; setView("timeline"); } });
    }
  });
  state.archive.places.forEach((place) => {
    if (place.name.toLowerCase().includes(q)) hits.push({ type: "Place", title: place.name, action: () => { setView("places"); setTimeout(() => openPlace(place.id), 200); } });
  });
  state.archive.artifacts.forEach((item) => {
    if (`${item.caption} ${item.kind}`.toLowerCase().includes(q)) hits.push({ type: "Artifact", title: item.caption, action: () => { setView("artifacts"); openViewer(item.id); } });
  });
  leads().forEach((lead) => {
    const pieceText = (lead.puzzle_pieces || []).map((piece) => `${piece.what_to_look_for} ${piece.where_to_look} ${piece.what_it_proves}`).join(" ");
    const blob = `${lead.title} ${lead.status} ${lead.confidence} ${(lead.places || []).join(" ")} ${(lead.supporting_evidence || []).join(" ")} ${pieceText}`.toLowerCase();
    if (blob.includes(q)) {
      hits.push({
        type: "Research lead",
        title: lead.title,
        action: () => {
          setView("summary");
          setTimeout(() => document.getElementById(lead.id)?.scrollIntoView({ behavior: "smooth", block: "start" }), 50);
        },
      });
    }
  });
  $("#search-results").innerHTML = hits.slice(0, 20).map((hit, i) => `<button class="search-hit" data-hit="${i}"><small>${hit.type}</small>${hit.title}</button>`).join("") || `<div class="search-hit">No matches</div>`;
  $("#search-results").querySelectorAll("[data-hit]").forEach((btn) => {
    btn.onclick = () => {
      hits[Number(btn.dataset.hit)].action();
      closeSearch();
    };
  });
}

function bindChrome() {
  document.querySelectorAll(".pill-nav button").forEach((btn) => {
    btn.addEventListener("click", () => setView(btn.dataset.view));
  });
  $("#context-bar").addEventListener("click", (ev) => {
    const act = ev.target.dataset.act;
    if (!act) return;
    if (act === "mode-tree" || act === "mode-fan") {
      state.treeMode = act === "mode-fan" ? "fan" : "tree";
      state.fan = { x: 0, y: 0, k: 1 };
    }
    if (act === "zoom-in") state.fan.k = Math.min(2.8, state.fan.k + 0.15);
    if (act === "zoom-out") state.fan.k = Math.max(0.45, state.fan.k - 0.15);
    if (act === "zoom-reset") state.fan = { x: 0, y: 0, k: 1 };
    if (act === "gallery" || act === "index") state.artifactsMode = act;
    if (act === "stories" || act === "all") state.timelineMode = act;
    if (act === "fit-map" && state.map) state.map.fitBounds(state.archive.places.filter((p) => p.name !== "Palermo" && p.name !== "Italy").map((p) => [p.lat, p.lng]), { padding: [40, 40] });
    if (act === "top") window.scrollTo({ top: 0, behavior: "smooth" });
    render();
  });
  $("#search-launch").onclick = openSearch;
  $("#search-modal").addEventListener("click", (ev) => {
    if (ev.target.id === "search-modal") closeSearch();
  });
  $("#search-input").addEventListener("input", (ev) => runSearch(ev.target.value));
  window.addEventListener("keydown", (ev) => {
    if ((ev.metaKey || ev.ctrlKey) && ev.key.toLowerCase() === "k") {
      ev.preventDefault();
      openSearch();
    }
    if (ev.key === "Escape") {
      closeSearch();
      $("#viewer").hidden = true;
      $("#person-drawer").hidden = true;
      $("#place-drawer").hidden = true;
    }
  });
  window.addEventListener("hashchange", () => {
    const view = location.hash.replace("#", "") || "tree";
    if (view !== state.view) setView(view);
  });
}

async function main() {
  try {
    await loadArchive();
    bindChrome();
    const view = location.hash.replace("#", "") || "tree";
    setView(view);
  } catch (err) {
    $("#stage").innerHTML = `<p style="padding:2rem">${err.message}. Serve the folder with a local server.</p>`;
  }
}

main();
