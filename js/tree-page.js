import { loadFamily, pill, showError } from "./common.js";

const panels = {
  fan: document.querySelector("#panel-fan"),
  full: document.querySelector("#panel-full"),
  list: document.querySelector("#panel-list")
};

document.querySelectorAll("[data-panel]").forEach((button) => {
  button.addEventListener("click", () => {
    for (const other of document.querySelectorAll("[data-panel]")) {
      other.setAttribute("aria-pressed", other === button ? "true" : "false");
    }
    for (const [name, panel] of Object.entries(panels)) {
      if (panel) panel.hidden = name !== button.dataset.panel;
    }
  });
});

loadFamily().then((data) => {
  const select = document.querySelector("#find-person");
  const list = document.querySelector("#tree-list");
  const people = data.people.slice().sort((a, b) => a.displayName.localeCompare(b.displayName));
  for (const person of people) {
    const opt = document.createElement("option");
    opt.value = person.id;
    opt.textContent = person.displayName + (person.living ? " (living)" : "");
    select.appendChild(opt);
    const row = document.createElement("a");
    row.className = "list-row";
    row.href = `person.html?id=${encodeURIComponent(person.id)}`;
    const name = document.createElement("span");
    name.textContent = person.displayName;
    row.append(name, pill(person.living ? "living" : person.confidence));
    list.appendChild(row);
  }
  select.addEventListener("change", () => {
    if (select.value) location.href = `person.html?id=${encodeURIComponent(select.value)}`;
  });
}).catch(showError);
