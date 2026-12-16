import { loadFamily, showError } from "./common.js";
import { setTheme } from "./shell.js";

const state = { items: [], index: 0, show: "restored", manifest: {}, faces: {} };

Promise.all([
  loadFamily(),
  fetch("assets/previews/manifest.json").then((r) => (r.ok ? r.json() : { items: {} })).catch(() => ({ items: {} })),
  fetch("data/faces.json").then((r) => (r.ok ? r.json() : { photos: [] })).catch(() => ({ photos: [] }))
]).then(([data, manifest, faces]) => {
  state.manifest = manifest.items || {};
  for (const photo of faces.photos || []) state.faces[photo.imageId] = photo.faces || [];
  state.items = data.images.slice();
  const years = new Set();
  for (const image of state.items) {
    const year = (String(image.date).match(/\d{4}/) || [])[0];
    if (year) years.add(year.slice(0, 3) + "0");
  }
  const scrub = document.querySelector("#year-scrub");
  const decades = ["All", ...[...years].sort()];
  for (const label of decades) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = label;
    button.setAttribute("aria-pressed", label === "All" ? "true" : "false");
    button.addEventListener("click", () => {
      for (const other of scrub.querySelectorAll("button")) other.setAttribute("aria-pressed", "false");
      button.setAttribute("aria-pressed", "true");
      draw(label === "All" ? null : label);
    });
    scrub.appendChild(button);
  }
  draw(null);
  wireViewer();
}).catch(showError);

function draw(decade) {
  const grid = document.querySelector("#masonry");
  grid.textContent = "";
  state.visible = state.items.filter((image) => {
    if (!decade) return true;
    return String(image.date).includes(decade.slice(0, 3));
  });
  state.visible.forEach((image, index) => {
    const figure = document.createElement("figure");
    const button = document.createElement("button");
    button.type = "button";
    button.className = "shot";
    const img = document.createElement("img");
    const preview = state.manifest[image.file];
    img.alt = image.alt || image.title;
    img.src = preview?.thumb || image.file;
    if (preview?.sheet != null && preview.sprite) {
      img.style.backgroundImage = `url(${preview.sprite})`;
      const col = preview.index % (preview.cols || 4);
      const row = Math.floor(preview.index / (preview.cols || 4));
      const size = preview.cell || 96;
      img.style.backgroundPosition = `-${col * size}px -${row * size}px`;
    }
    img.addEventListener("load", () => { img.style.backgroundImage = ""; });
    button.appendChild(img);
    button.addEventListener("click", () => openViewer(index));
    const cap = document.createElement("figcaption");
    cap.textContent = image.title;
    const small = document.createElement("div");
    small.className = "quiet";
    small.textContent = image.date;
    cap.appendChild(small);
    figure.append(button, cap);
    grid.appendChild(figure);
  });
}

function wireViewer() {
  const viewer = document.querySelector("#viewer");
  viewer.querySelector("[data-close]").addEventListener("click", closeViewer);
  viewer.querySelector("[data-prev]").addEventListener("click", () => step(-1));
  viewer.querySelector("[data-next]").addEventListener("click", () => step(1));
  viewer.querySelector("[data-fit]").addEventListener("click", () => {
    const img = viewer.querySelector(".frame");
    img.style.maxHeight = img.style.maxHeight ? "" : "92vh";
  });
  viewer.querySelector("[data-zoom]").addEventListener("click", () => {
    const img = viewer.querySelector(".frame");
    const next = img.dataset.zoom === "1" ? "1.4" : "1";
    img.dataset.zoom = next;
    img.style.transform = `scale(${next})`;
  });
  viewer.querySelector("[data-details]").addEventListener("click", () => {
    document.querySelector("#detail-sheet").hidden = false;
    document.querySelector("#detail-back").hidden = false;
    setTheme("#2a2825");
  });
  document.querySelector("#detail-back").addEventListener("click", () => {
    document.querySelector("#detail-sheet").hidden = true;
    document.querySelector("#detail-back").hidden = true;
    setTheme("#0d0d0d");
  });
  for (const button of viewer.querySelectorAll("[data-show]")) {
    button.addEventListener("click", () => {
      state.show = button.dataset.show;
      renderSlide();
    });
  }
  document.addEventListener("keydown", (event) => {
    if (viewer.hidden) return;
    if (event.key === "Escape") closeViewer();
    if (event.key === "ArrowRight") step(1);
    if (event.key === "ArrowLeft") step(-1);
  });
  const stage = viewer.querySelector(".viewer-stage");
  let startX = 0;
  let startY = 0;
  stage.addEventListener("pointerdown", (event) => {
    startX = event.clientX;
    startY = event.clientY;
  });
  stage.addEventListener("pointerup", (event) => {
    const dx = event.clientX - startX;
    const dy = event.clientY - startY;
    if (dy > 80 && Math.abs(dy) > Math.abs(dx)) closeViewer();
    else if (dx > 50) step(-1);
    else if (dx < -50) step(1);
  });
}

function openViewer(index) {
  state.index = index;
  const viewer = document.querySelector("#viewer");
  viewer.hidden = false;
  document.body.style.overflow = "hidden";
  setTheme("#0d0d0d");
  renderSlide();
  renderFilm();
}

function closeViewer() {
  document.querySelector("#viewer").hidden = true;
  document.querySelector("#detail-sheet").hidden = true;
  document.querySelector("#detail-back").hidden = true;
  document.body.style.overflow = "";
  setTheme("#fbf9f6");
}

function step(delta) {
  const count = state.visible.length;
  state.index = (state.index + delta + count) % count;
  renderSlide();
  renderFilm();
}

function fileFor(image) {
  const preview = state.manifest[image.file];
  if (state.show === "original") return image.file;
  if (state.show === "restored" && preview?.restored) return preview.restored;
  return image.file;
}

function renderSlide() {
  const image = state.visible[state.index];
  const viewer = document.querySelector("#viewer");
  viewer.querySelector("[data-count]").textContent = `${state.index + 1} of ${state.visible.length}`;
  const frame = viewer.querySelector(".frame");
  const compare = document.querySelector("#compare");
  const preview = state.manifest[image.file];
  if (state.show === "both" && preview?.restored) {
    frame.hidden = true;
    compare.hidden = false;
    compare.textContent = "";
    for (const [label, src] of [["Before", image.file], ["After", preview.restored]]) {
      const figure = document.createElement("figure");
      const img = document.createElement("img");
      img.src = src;
      img.alt = label + ". " + (image.alt || image.title);
      const cap = document.createElement("figcaption");
      cap.textContent = label;
      figure.append(img, cap);
      compare.appendChild(figure);
    }
  } else {
    frame.hidden = false;
    compare.hidden = true;
    frame.src = fileFor(image);
    frame.alt = image.alt || image.title;
  }
  viewer.querySelector(".viewer-cap").textContent = image.title;
  const box = viewer.querySelector(".tag-layer");
  box.textContent = "";
  box.style.position = "absolute";
  const faces = state.faces[image.id] || [];
  for (const face of faces) {
    const tag = document.createElement("a");
    tag.className = "tag";
    tag.href = `person.html?id=${encodeURIComponent(face.personId)}`;
    tag.style.left = `${face.x}%`;
    tag.style.top = `${face.y}%`;
    tag.style.width = `${face.w}%`;
    tag.style.height = `${face.h}%`;
    const label = document.createElement("span");
    label.textContent = face.name;
    tag.appendChild(label);
    box.appendChild(tag);
  }
  const detail = document.querySelector("#detail-body");
  detail.textContent = "";
  const p = document.createElement("p");
  p.textContent = image.caption || "";
  detail.appendChild(p);
  const meta = document.createElement("p");
  meta.className = "quiet";
  meta.textContent = image.date;
  detail.appendChild(meta);
  if (state.manifest[image.file]?.restored) {
    const note = document.createElement("p");
    note.textContent = "Restored means contrast and color only. Scratches stay. The original file is unchanged.";
    detail.appendChild(note);
  }
}

function renderFilm() {
  const film = document.querySelector("#film");
  film.textContent = "";
  state.visible.forEach((image, index) => {
    const button = document.createElement("button");
    button.type = "button";
    if (index === state.index) button.setAttribute("aria-current", "true");
    const img = document.createElement("img");
    img.src = state.manifest[image.file]?.thumb || image.file;
    img.alt = "";
    button.appendChild(img);
    button.addEventListener("click", () => { state.index = index; renderSlide(); renderFilm(); });
    film.appendChild(button);
  });
}
