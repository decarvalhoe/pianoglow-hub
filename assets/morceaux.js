// Base de morceaux : charge data/morceaux.json, filtre et affiche (français ou anglais selon <html lang>).
const EN = document.documentElement.lang === "en";
const ROOT = document.body.dataset.root || "";
const T = EN ? {
  levels: { Beginner: "Beginner", Normal: "Normal", Intermediate: "Intermediate", Hard: "Hard" },
  packs: { "echauffement": "Warm-up", "tonalites-majeures": "Major keys", "tonalites-mineures": "Minor keys", "jazz": "Jazz", "bossa-nova": "Bossa nova" },
  keys: "keys", measures: "bars", download: "Download", original: "Original tune by", chords: "Chords: ",
  count: (n, total) => `${n} song${n > 1 ? "s" : ""} of ${total}`,
  error: "Could not load the song database. Open the site through a web server (see README).",
} : {
  levels: { Beginner: "Débutant", Normal: "Normal", Intermediate: "Intermédiaire", Hard: "Difficile" },
  packs: {},
  keys: "touches", measures: "mesures", download: "Télécharger", original: "Morceau original :", chords: "Accords : ",
  count: (n, total) => `${n} morceau${n > 1 ? "x" : ""} sur ${total}`,
  error: "Impossible de charger la base. Ouvre le site via un serveur web (voir README).",
};
const NOTE = ["C", "C♯", "D", "E♭", "E", "F", "F♯", "G", "A♭", "A", "B♭", "B"];
const $ = (id) => document.getElementById(id);

// Notation scientifique : MIDI 60 = C4 (do central).
const noteName = (m) => NOTE[m % 12] + (Math.floor(m / 12) - 1);

const norm = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
const title = (s) => (EN && s.titleEn) || s.title;
const packName = (s) => T.packs[s.pack] || s.packName;

function card(s) {
  const el = document.createElement("article");
  el.className = "song";
  const tags = [
    packName(s),
    s.difficulty && `<span class="tag level-${s.difficulty}">${T.levels[s.difficulty] || s.difficulty}</span>`,
    `${s.keysNeeded} ${T.keys} · ${noteName(s.low)}–${noteName(s.high)}`,
    `${s.time}`,
    s.tempo && `♩ = ${s.tempo}`,
    `${s.measures} ${T.measures}`,
    s.format === "MIDI" && "MIDI",
  ].filter(Boolean).map((t) => (t.startsWith("<") ? t : `<span class="tag">${t}</span>`)).join("");
  el.innerHTML = `
    <header>
      <div>
        <h3></h3>
        ${s.credit ? `<div class="credit"></div>` : ""}
      </div>
      <a class="btn ghost dl" download>${T.download}</a>
    </header>
    <div class="tags">${tags}</div>
    ${s.chords.length ? `<div class="chords"></div>` : ""}`;
  el.querySelector("h3").textContent = title(s);
  if (s.credit) el.querySelector(".credit").textContent = `${T.original} ${s.credit}`;
  if (s.chords.length) {
    const shown = s.chords.slice(0, 16).join("  ");
    el.querySelector(".chords").textContent = `${T.chords}${shown}${s.chords.length > 16 ? "  …" : ""}`;
  }
  el.querySelector("a.dl").href = ROOT + encodeURI(s.file);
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
    (!q || norm([s.title, s.titleEn || "", s.name, s.credit || "", s.chords.join(" ")].join(" ")).includes(q)));
  $("songs").replaceChildren(...list.map(card));
  $("count").textContent = T.count(list.length, songs.length);
}

fetch(ROOT + "data/morceaux.json")
  .then((r) => r.json())
  .then((songs) => {
    const packs = [...new Map(songs.map((s) => [s.pack, packName(s)])).entries()];
    for (const [id, name] of packs) $("pack").add(new Option(name, id));
    const params = new URLSearchParams(location.search);
    for (const k of ["q", "pack", "level", "keys"]) if (params.has(k)) $(k).value = params.get(k);
    for (const k of ["q", "pack", "level", "keys"]) $(k).addEventListener("input", () => render(songs));
    render(songs);
  })
  .catch(() => {
    $("count").textContent = T.error;
  });
