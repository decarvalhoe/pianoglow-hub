// Base de morceaux : charge data/morceaux.json, filtre et affiche.
const LEVELS = { Beginner: "Débutant", Normal: "Normal", Intermediate: "Intermédiaire", Hard: "Difficile" };
const NOTE = ["C", "C♯", "D", "E♭", "E", "F", "F♯", "G", "A♭", "A", "B♭", "B"];
const $ = (id) => document.getElementById(id);

// Notation scientifique : MIDI 60 = C4 (do central).
const noteName = (m) => NOTE[m % 12] + (Math.floor(m / 12) - 1);

const norm = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();

function card(s) {
  const el = document.createElement("article");
  el.className = "song";
  const tags = [
    s.packName,
    s.difficulty && `<span class="tag level-${s.difficulty}">${LEVELS[s.difficulty] || s.difficulty}</span>`,
    `${s.keysNeeded} touches · ${noteName(s.low)}–${noteName(s.high)}`,
    `${s.time}`,
    s.tempo && `♩ = ${s.tempo}`,
    `${s.measures} mesures`,
  ].filter(Boolean).map((t) => (t.startsWith("<") ? t : `<span class="tag">${t}</span>`)).join("");
  el.innerHTML = `
    <header>
      <div>
        <h3></h3>
        ${s.credit ? `<div class="credit"></div>` : ""}
      </div>
      <a class="btn ghost dl" download>Télécharger</a>
    </header>
    <div class="tags">${tags}</div>
    ${s.chords.length ? `<div class="chords"></div>` : ""}`;
  el.querySelector("h3").textContent = s.title;
  if (s.credit) el.querySelector(".credit").textContent = `Morceau original : ${s.credit}`;
  if (s.chords.length) {
    const shown = s.chords.slice(0, 16).join("  ");
    el.querySelector(".chords").textContent = `Accords : ${shown}${s.chords.length > 16 ? "  …" : ""}`;
  }
  el.querySelector("a.dl").href = encodeURI(s.file);
  return el;
}

function render(songs) {
  const q = norm($("q").value.trim());
  const pack = $("pack").value;
  const level = $("level").value;
  const keys = Number($("keys").value) || Infinity;
  const list = songs.filter((s) =>
    (!pack || s.pack === pack) &&
    (!level || s.difficulty === level) &&
    s.keysNeeded <= keys &&
    (!q || norm([s.title, s.name, s.credit || "", s.chords.join(" ")].join(" ")).includes(q)));
  $("songs").replaceChildren(...list.map(card));
  $("count").textContent = `${list.length} morceau${list.length > 1 ? "x" : ""} sur ${songs.length}`;
}

fetch("data/morceaux.json")
  .then((r) => r.json())
  .then((songs) => {
    const packs = [...new Map(songs.map((s) => [s.pack, s.packName])).entries()];
    for (const [id, name] of packs) $("pack").add(new Option(name, id));
    const params = new URLSearchParams(location.search);
    for (const k of ["q", "pack", "level", "keys"]) if (params.has(k)) $(k).value = params.get(k);
    for (const k of ["q", "pack", "level", "keys"]) $(k).addEventListener("input", () => render(songs));
    render(songs);
  })
  .catch(() => {
    $("count").textContent = "Impossible de charger la base. Ouvre le site via un serveur web (voir README).";
  });
