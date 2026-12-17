"""Build choisir/index.html: a local page to pick the final photos among the 149 unique shots.

Click photos to select them (in order), then copy the list of numbers and send it back.
Already-edited photos from gallery_selection.json are preselected. Offline, nothing uploaded.
"""
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "choisir"; IMG = OUT / "img"
IMG.mkdir(parents=True, exist_ok=True)
inv = [r for r in json.loads((ROOT / "work/inventory.json").read_text(encoding="utf-8"))
       if "n" in r and r.get("work") and not r.get("dup_of")]
sel = json.loads((ROOT / "gallery_selection.json").read_text(encoding="utf-8"))
current = [p["n"] for c in sel["chapters"] for p in c["photos"]]

items = []
for r in inv:
    t = IMG / f"{r['n']:03d}.jpg"
    if not t.exists():
        im = Image.open(ROOT / "work" / r["work"]); im.thumbnail((520, 520), Image.LANCZOS)
        im.convert("RGB").save(t, quality=80)
    d = r.get("date") or ""
    items.append(dict(n=r["n"], day=d[8:10] + "/" + d[5:7] if d else "?", time=d[11:16], cam=r.get("model") or "",
                      w=Image.open(t).width, h=Image.open(t).height))

html = """<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Choisir les photos</title>
<style>
:root { --ink:#121518; --fog:#e4e6e3; --mist:#858e93; --lamp:#e3ad62; }
* { box-sizing: border-box; }
body { margin:0; background:var(--ink); color:var(--fog); font:15px/1.45 "Segoe UI", -apple-system, Arial, sans-serif; }
header { position:sticky; top:0; z-index:5; background:rgba(18,21,24,.94); backdrop-filter:blur(8px); padding:1rem 1.5rem; display:flex; flex-wrap:wrap; gap:.6rem 1.2rem; align-items:center; border-bottom:1px solid rgba(228,230,227,.12); }
h1 { margin:0; font:400 1.5rem "Palatino Linotype", Palatino, Georgia, serif; }
.count { color:var(--lamp); font-variant-numeric:tabular-nums; }
.days { display:flex; gap:.4rem; }
button { font:inherit; color:inherit; background:none; border:1px solid rgba(228,230,227,.25); border-radius:2rem; padding:.35rem .9rem; cursor:pointer; }
button:hover, button[aria-pressed="true"] { border-color:var(--fog); }
.primary { background:var(--fog); color:var(--ink); border-color:var(--fog); }
.list { flex-basis:100%; margin:0; color:var(--mist); font-size:.85rem; word-break:break-word; }
main { padding:1.5rem; columns: 15rem; column-gap:1rem; }
.it { break-inside:avoid; margin:0 0 1rem; position:relative; cursor:pointer; border-radius:14px; overflow:hidden; outline:2px solid transparent; transition:outline-color .15s, opacity .15s; }
.it img { width:100%; height:auto; display:block; }
.it .meta { position:absolute; left:0; right:0; bottom:0; padding:1.4rem .6rem .45rem; font-size:.78rem; background:linear-gradient(transparent, rgba(0,0,0,.7)); }
.it .badge { position:absolute; top:.5rem; right:.5rem; min-width:1.9rem; height:1.9rem; border-radius:1rem; display:none; place-items:center; background:var(--lamp); color:var(--ink); font-weight:600; font-size:.85rem; padding:0 .4rem; }
.it.on { outline-color:var(--lamp); }
.it.on .badge { display:grid; }
.it.edited::after { content:"retouchée"; position:absolute; top:.5rem; left:.5rem; font-size:.72rem; padding:.05rem .5rem; border-radius:1rem; background:rgba(18,21,24,.7); }
.only-on .it:not(.on) { display:none; }
.hide { display:none !important; }
.toast { position:fixed; bottom:1.5rem; left:50%; transform:translateX(-50%); background:var(--fog); color:var(--ink); padding:.6rem 1.1rem; border-radius:2rem; opacity:0; transition:opacity .3s; pointer-events:none; }
.toast.show { opacity:1; }
</style></head><body>
<header>
  <h1>Choisir les photos</h1>
  <span class="count" id="count"></span>
  <div class="days" id="days"></div>
  <button type="button" id="only" aria-pressed="false">Voir seulement la sélection</button>
  <button type="button" id="clear">Tout désélectionner</button>
  <button type="button" class="primary" id="copy">Copier la liste</button>
  <p class="list" id="list"></p>
</header>
<main id="grid"></main>
<div class="toast" id="toast">Liste copiée. Collez-la dans la conversation.</div>
<script>
var ITEMS = __ITEMS__, EDITED = __EDITED__;
var KEY = "lumiere-choix";
var chosen = JSON.parse(localStorage.getItem(KEY) || "null") || EDITED.slice();
var grid = document.getElementById("grid"), days = {};
ITEMS.forEach(function (it) {
  days[it.day] = (days[it.day] || 0) + 1;
  var f = document.createElement("figure"); f.className = "it"; f.dataset.n = it.n; f.dataset.day = it.day;
  if (EDITED.indexOf(it.n) > -1) f.classList.add("edited");
  f.innerHTML = '<img loading="lazy" width="' + it.w + '" height="' + it.h + '" src="img/' + String(it.n).padStart(3, "0") + '.jpg" alt="Photo ' + it.n + '">' +
    '<span class="badge"></span><figcaption class="meta">n° ' + it.n + ', ' + it.day + ' ' + it.time + ', ' + it.cam + '</figcaption>';
  f.addEventListener("click", function () {
    var i = chosen.indexOf(it.n);
    if (i > -1) chosen.splice(i, 1); else chosen.push(it.n);
    render();
  });
  grid.appendChild(f);
});
var dayBox = document.getElementById("days"), dayOn = null;
Object.keys(days).sort().forEach(function (d) {
  var b = document.createElement("button"); b.type = "button"; b.textContent = d + " (" + days[d] + ")"; b.setAttribute("aria-pressed", "false");
  b.addEventListener("click", function () {
    dayOn = dayOn === d ? null : d;
    Array.prototype.forEach.call(dayBox.children, function (x) { x.setAttribute("aria-pressed", String(x === b && dayOn === d)); });
    Array.prototype.forEach.call(grid.children, function (f) { f.classList.toggle("hide", !!dayOn && f.dataset.day !== dayOn); });
  });
  dayBox.appendChild(b);
});
function render() {
  localStorage.setItem(KEY, JSON.stringify(chosen));
  Array.prototype.forEach.call(grid.children, function (f) {
    var i = chosen.indexOf(+f.dataset.n);
    f.classList.toggle("on", i > -1);
    f.querySelector(".badge").textContent = i > -1 ? i + 1 : "";
  });
  document.getElementById("count").textContent = chosen.length + " choisie" + (chosen.length > 1 ? "s" : "");
  document.getElementById("list").textContent = chosen.length ? "Ordre : " + chosen.join(", ") : "Aucune photo choisie.";
}
document.getElementById("only").addEventListener("click", function () {
  var on = document.body.classList.toggle("only-on"); this.setAttribute("aria-pressed", String(on));
});
document.getElementById("clear").addEventListener("click", function () { chosen = []; render(); });
document.getElementById("copy").addEventListener("click", function () {
  var txt = "Photos choisies (" + chosen.length + ") : " + chosen.join(", ");
  var done = function () { var t = document.getElementById("toast"); t.classList.add("show"); setTimeout(function () { t.classList.remove("show"); }, 2200); };
  if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(txt).then(done, fallback); else fallback();
  function fallback() { var a = document.createElement("textarea"); a.value = txt; document.body.appendChild(a); a.select(); document.execCommand("copy"); a.remove(); done(); }
});
render();
</script></body></html>"""
html = html.replace("__ITEMS__", json.dumps(items, ensure_ascii=False)).replace("__EDITED__", json.dumps(current))
(OUT / "index.html").write_text(html, encoding="utf-8")
print(f"{len(items)} photos in choisir/index.html, {len(current)} preselected")
