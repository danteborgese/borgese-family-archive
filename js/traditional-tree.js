const CARD_W = 124;
const CARD_H = 54;
const COUPLE_GAP = 22;
const ROW = [28, 150, 272, 394, 516];

const EXCLUDE = new Set([
  "carlo-mirto",
  "anna-borgese-early-1900s",
  "anna-borgese-misilmeri",
  "antonino-borgese",
  "delia-mariotti",
  "joanne-farinella-side",
  "rosalia-farinella-1877",
  "fortunato-mariotti",
  "filomena-mariotti",
  "enrico-mariotti-sister",
  "lucci",
  "joe-cousin",
  "fran-cousin",
  "jesse",
]);

const DIRECT = new Set([
  "dante-borgese",
  "gio-borgese",
  "andrew-borgese",
  "jeanne-collins",
  "thomas-borgese-1929",
  "gloria-borgese",
  "paul-borgese-1895",
  "josephine-farinella-1904",
  "giovanni-saracco-1903",
  "elisa-mariotti-1907",
  "tommaso-borgese-misilmeri",
  "angela-portanova",
  "francesco-farinella",
  "rosa-leone",
  "angelo-saracco",
  "palmerina-soave",
  "francesco-saracco",
  "enrico-mariotti-1878",
  "maria-della-costanza",
  "lucia-cherry",
  "della-costanza-husband",
  "joan-ripple",
  "paul-borgese",
]);

const MARRIAGE_YEAR = {
  "paul-borgese-1895|josephine-farinella-1904": "1927",
  "giovanni-saracco-1903|elisa-mariotti-1907": "1925",
  "thomas-borgese-1929|gloria-borgese": "1958",
  "tersilla-mariotti|giovanni-alerot": "1934",
};

function cardName(person) {
  if (!person) return "";
  if (person.living) return person.name;
  if (person.id === "borgese-brother-of-paul") return "Paolo's brother";
  if (person.id === "paul-sibling-unknown") return "Unnamed sibling";
  if (person.id === "saracco-sister-oldest") return "Saracco sister";
  if (person.married_names?.length && person.birth_name) return person.birth_name;
  return person.name.replace(/\s*\([^)]*\)\s*$/, "");
}

function cardYears(person) {
  if (!person || person.living) return "";
  const match = person.name.match(/\(([^)]+)\)/);
  return match ? match[1] : "";
}

export function unlinkedPeople(people) {
  return people.filter((person) => EXCLUDE.has(person.id));
}

export function layoutTraditionalTree(people) {
  const byId = Object.fromEntries(people.map((person) => [person.id, person]));
  const nodes = [];
  const links = [];
  const placed = new Set();

  function addPerson(id, x, y) {
    const person = byId[id];
    if (!person || EXCLUDE.has(id) || placed.has(id)) return null;
    placed.add(id);
    const node = { id, person, x, y, w: CARD_W, h: CARD_H, direct: DIRECT.has(id) };
    nodes.push(node);
    return node;
  }

  function addCouple(leftId, rightId, x, y, year) {
    const left = addPerson(leftId, x, y);
    const right = rightId ? addPerson(rightId, x + CARD_W + COUPLE_GAP, y) : null;
    if (left && right) {
      const key = [leftId, rightId].sort().join("|");
      links.push({
        type: "marriage",
        x1: left.x + CARD_W,
        y1: y + CARD_H / 2,
        x2: right.x,
        y2: y + CARD_H / 2,
        label: year || MARRIAGE_YEAR[key] || MARRIAGE_YEAR[[rightId, leftId].sort().join("|")] || "",
      });
    }
    const mid = right ? (left.x + CARD_W + right.x) / 2 : left ? left.x + CARD_W / 2 : x;
    return { left, right, mid, width: right ? CARD_W * 2 + COUPLE_GAP : CARD_W };
  }

  function dropToChildren(parentMid, parentY, children) {
    if (!children.length) return;
    const top = parentY + CARD_H;
    const barY = parentY + CARD_H + 28;
    links.push({ type: "stem", x1: parentMid, y1: top, x2: parentMid, y2: barY });
    const xs = children.map((child) => child.mid);
    const left = Math.min(...xs);
    const right = Math.max(...xs);
    if (children.length > 1) links.push({ type: "bar", x1: left, y1: barY, x2: right, y2: barY });
    children.forEach((child) => {
      const childY = child.left?.y ?? child.y;
      links.push({ type: "drop", x1: child.mid, y1: barY, x2: child.mid, y2: childY });
    });
  }

  // Row 0: oldest couples, paternal left, maternal right.
  const tommaso = addCouple("tommaso-borgese-misilmeri", "angela-portanova", 24, ROW[0]);
  const farinella = addCouple("francesco-farinella", "rosa-leone", 340, ROW[0]);
  const lucia = addCouple("lucia-cherry", "della-costanza-husband", 1480, ROW[0]);
  const saraccoFounder = addCouple("francesco-saracco", null, 1800, ROW[0]);

  // Row 1: siblings in birth order. Blood marriages are drawn once.
  const giovanniB = addCouple("giovanni-borgese-1886", null, 24, ROW[1]);
  const brother = addCouple("borgese-brother-of-paul", null, 164, ROW[1]);
  const unknownSib = addCouple("paul-sibling-unknown", null, 304, ROW[1]);
  const florence = addCouple("florence-farinella", null, 470, ROW[1]);
  const paulJosephine = addCouple("paul-borgese-1895", "josephine-farinella-1904", 610, ROW[1], "1927");
  const mary = addCouple("mary-farinella", null, 896, ROW[1]);
  const peterF = addCouple("peter-farinella-1907", "josephine-citta-farinella-1911", 1036, ROW[1]);
  const anthony = addCouple("anthony-farinella", null, 1322, ROW[1]);
  const charlie = addCouple("charlie-farinella", null, 1462, ROW[1]);
  const nympha = addCouple("nympha-farinella", null, 1602, ROW[1]);
  const francis = addCouple("francis-farinella", null, 1742, ROW[1]);

  const mariaEnrico = addCouple("maria-della-costanza", "enrico-mariotti-1878", 1960, ROW[1]);
  const angelo = addCouple("angelo-saracco", "palmerina-soave", 2260, ROW[1]);

  dropToChildren(tommaso.mid, ROW[0], [giovanniB, paulJosephine, brother, unknownSib]);
  dropToChildren(farinella.mid, ROW[0], [florence, paulJosephine, mary, peterF, anthony, charlie, nympha, francis]);
  dropToChildren(lucia.mid, ROW[0], [mariaEnrico]);
  dropToChildren(saraccoFounder.mid, ROW[0], [angelo]);

  // Row 2: next generation. Elisa and Giovanni sit once, between their sibling groups.
  const thomas1915 = addCouple("thomas-borgese-1915", "rosalia-borgese-hackensack", 120, ROW[2]);
  const ocello = addCouple("borgese-ocello", "giuseppe-ocello", 420, ROW[2]);
  const roseP = addCouple("rose-farinella-peter", null, 1036, ROW[2]);
  const frankP = addCouple("frank-farinella-peter", null, 1176, ROW[2]);
  const thomas1929Gloria = addCouple("thomas-borgese-1929", "gloria-borgese", 1360, ROW[2], "1958");

  const guido = addCouple("guido-mariotti-1904", null, 1760, ROW[2]);
  const elisaGiovanni = addCouple("elisa-mariotti-1907", "giovanni-saracco-1903", 1900, ROW[2], "1925");
  const tersilla = addCouple("tersilla-mariotti", "giovanni-alerot", 2186, ROW[2], "1934");
  const ralph = addCouple("raphael-mariotti-1911", null, 2472, ROW[2]);
  const sister = addCouple("saracco-sister-oldest", null, 2620, ROW[2]);
  const pierino = addCouple("pierino-saracco", null, 2760, ROW[2]);
  const pasqualina = addCouple("pasqualina-saracco", "mario-lovisolo", 2900, ROW[2]);
  const dina = addCouple("dina-saracco", "danielle-ronga", 3186, ROW[2]);

  dropToChildren(brother.mid, ROW[1], [thomas1915]);
  dropToChildren(unknownSib.mid, ROW[1], [ocello]);
  dropToChildren(peterF.mid, ROW[1], [roseP, frankP]);
  dropToChildren(paulJosephine.mid, ROW[1], [thomas1929Gloria]);
  dropToChildren(mariaEnrico.mid, ROW[1], [guido, elisaGiovanni, tersilla, ralph]);
  dropToChildren(angelo.mid, ROW[1], [sister, pierino, pasqualina, elisaGiovanni, dina]);

  // Row 3: collateral children and the direct-line children of Thomas and Gloria.
  const joseph = addCouple("joseph-borgese", null, 80, ROW[3]);
  const peterA = addCouple("peter-anthony-borgese", null, 220, ROW[3]);
  const rosaliaO = addCouple("rosalia-ocello", "mimmo-tubiolo", 420, ROW[3]);
  const joan = addCouple("joan-ripple", "john-ripple", 1180, ROW[3]);
  const paulSon = addCouple("paul-borgese", null, 1466, ROW[3]);
  const andrew = addCouple("andrew-borgese", "jeanne-collins", 1606, ROW[3]);
  const annaL = addCouple("anna-lovisolo", null, 2900, ROW[3]);
  const lindaL = addCouple("linda-lovisolo", null, 3040, ROW[3]);
  const theresa = addCouple("theresa-ronga-clutz", null, 3186, ROW[3]);
  const palma = addCouple("palma-ronga", null, 3326, ROW[3]);

  dropToChildren(thomas1915.mid, ROW[2], [joseph, peterA]);
  dropToChildren(ocello.mid, ROW[2], [rosaliaO]);
  dropToChildren(thomas1929Gloria.mid, ROW[2], [joan, paulSon, andrew]);
  dropToChildren(elisaGiovanni.mid, ROW[2], [thomas1929Gloria]);
  dropToChildren(pasqualina.mid, ROW[2], [annaL, lindaL]);
  dropToChildren(dina.mid, ROW[2], [theresa, palma]);

  // Row 4: youngest generation.
  const gio = addCouple("gio-borgese", null, 1580, ROW[4]);
  const dante = addCouple("dante-borgese", null, 1720, ROW[4]);
  dropToChildren(andrew.mid, ROW[3], [gio, dante]);

  const width = 3480;
  const height = 620;
  return { nodes, links, width, height, placed };
}

export function renderTraditionalTreeSvg(layout, helpers) {
  const { cardName: nameOf, cardYears: yearsOf } = helpers;
  const cards = layout.nodes.map((node) => {
    const years = yearsOf(node.person);
    return `
      <g class="tree-card ${node.direct ? "direct" : "collateral"}" data-person="${node.id}" tabindex="0" role="button" transform="translate(${node.x} ${node.y})">
        <rect width="${node.w}" height="${node.h}" rx="8"></rect>
        <clipPath id="clip-${node.id}"><rect width="${node.w - 8}" height="${node.h}" rx="8"></rect></clipPath>
        <text class="tree-card-name" x="10" y="23" clip-path="url(#clip-${node.id})">${escapeXml(nameOf(node.person))}</text>
        ${years ? `<text class="tree-card-years" x="10" y="40" clip-path="url(#clip-${node.id})">${escapeXml(years)}</text>` : ""}
      </g>`;
  }).join("");

  const lines = layout.links.map((link) => {
    if (link.type === "marriage") {
      const midX = (link.x1 + link.x2) / 2;
      return `
        <line class="tree-marriage" x1="${link.x1}" y1="${link.y1}" x2="${link.x2}" y2="${link.y2}"></line>
        <circle class="tree-marriage-dot" cx="${midX}" cy="${link.y1}" r="3.2"></circle>
        ${link.label ? `<text class="tree-marriage-year" x="${midX}" y="${link.y1 - 8}" text-anchor="middle">${link.label}</text>` : ""}`;
    }
    return `<line class="tree-line" x1="${link.x1}" y1="${link.y1}" x2="${link.x2}" y2="${link.y2}"></line>`;
  }).join("");

  return `<svg class="traditional-tree" width="${layout.width}" height="${layout.height}" viewBox="0 0 ${layout.width} ${layout.height}">
    <g class="tree-links">${lines}</g>
    <g class="tree-cards">${cards}</g>
  </svg>`;
}

function escapeXml(value) {
  return String(value || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

export { cardName, cardYears };
