// Kjører Python-spillet i nettleseren: tegner lista fra pygame_web.py, spiller lyd og sender taster.
import { loadPyodide } from "./py/pyodide.mjs";

const $ = id => document.getElementById(id), files = await (await fetch("game.json")).json();
const screen = $("screen"), surfaces = { 0: screen.getContext("2d") }, images = {};
const EM = 0.6875;                       // pygame sin standardfont: størrelse 100 er 68.75 px
const step = t => { $("status").textContent = t; };
const KEYS = { KeyA: 97, KeyD: 100, KeyS: 115, ArrowDown: 1073741905, KeyW: 119, KeyE: 101, KeyM: 109, KeyQ: 113, KeyR: 114, Space: 32, Enter: 13, NumpadEnter: 13,
  Escape: 27, ArrowLeft: 1073741904, ArrowRight: 1073741903, ArrowUp: 1073741906, ShiftLeft: 1073742049, ShiftRight: 1073742053,
  F1: 1073741882, F11: 1073741892 };

// ------------------------------------------------------------------ lyd
let audio, song, songName, songVol = 0.4, songGain;
const buffers = {};
async function startAudio() {
  try {
    audio = new AudioContext();
    songGain = audio.createGain();
    songGain.connect(audio.destination);
    audio.resume();
    await Promise.all(files.sounds.map(async f => {
      buffers[f.split(".")[0]] = await audio.decodeAudioData(await (await fetch("snd/" + f)).arrayBuffer());
    }));
    const n = songName; songName = null; playSong(n);
  } catch (e) { console.warn("Ingen lyd", e); audio = null; }
}
function playSong(name) {
  if (name === songName) return;
  songName = name;
  if (!audio) return;
  song?.stop(); song = null;
  if (!name || !buffers[name]) return;
  song = audio.createBufferSource();
  song.buffer = buffers[name]; song.loop = true;
  songGain.gain.value = songVol;
  song.connect(songGain); song.start();
}
function playSound(name, vol) {
  if (!audio || !buffers[name]) return;
  const s = audio.createBufferSource(), g = audio.createGain();
  s.buffer = buffers[name]; g.gain.value = vol;
  s.connect(g).connect(audio.destination); s.start();
}

// -------------------------------------------------------------- tegning
const src = id => typeof id === "string" ? images[id] : surfaces[id]?.canvas;
const setFont = (c, size) => { c.font = `${size * EM}px PigFont, Arial, sans-serif`; };
const path = (c, p) => { c.beginPath(); for (let i = 0; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); };
const DO = {
  new(id, w, h, black) {
    const cv = document.createElement("canvas"); cv.width = Math.max(1, w); cv.height = Math.max(1, h);
    const c = surfaces[id] = cv.getContext("2d");
    if (black) c.fillRect(0, 0, w, h);
  },
  free(id) { delete surfaces[id]; },
  rect(id, col, x, y, w, h, line) {
    const c = surfaces[id];
    if (line) { c.strokeStyle = col; c.lineWidth = line; c.strokeRect(x + line / 2, y + line / 2, w - line, h - line); }
    else { c.fillStyle = col; c.fillRect(x, y, w, h); }
  },
  poly(id, col, p) { const c = surfaces[id]; c.fillStyle = col; path(c, p); c.fill(); },
  lines(id, col, p, w) { const c = surfaces[id]; c.strokeStyle = col; c.lineWidth = w; path(c, p); c.stroke(); },
  circle(id, col, x, y, r) { const c = surfaces[id]; c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); },
  arc(id, col, x, y, w, h, a, b, line) {
    const c = surfaces[id]; c.strokeStyle = col; c.lineWidth = line; c.beginPath();
    c.ellipse(x + w / 2, y + h / 2, w / 2 - line / 2, h / 2 - line / 2, 0, -a, -b, true); c.stroke();
  },
  text(id, col, s, x, y, size) { const c = surfaces[id]; setFont(c, size); c.fillStyle = col; c.fillText(s, x, y + size * .55); },
  blit(id, from, x, y, alpha, add) {
    const c = surfaces[id], s = src(from);
    c.globalAlpha = alpha; if (add) c.globalCompositeOperation = "lighter";
    c.drawImage(s, x, y);
    c.globalAlpha = 1; c.globalCompositeOperation = "source-over";
  },
  rotate(id, from, a) {
    const c = surfaces[id], s = src(from);
    c.translate(c.canvas.width / 2, c.canvas.height / 2); c.rotate(-a); c.drawImage(s, -s.width / 2, -s.height / 2); c.resetTransform();
  },
  scale(id, from) { const c = surfaces[id]; c.imageSmoothingEnabled = false; c.drawImage(src(from), 0, 0, c.canvas.width, c.canvas.height); },
  sound: playSound, song: playSong,
  songvol(v) { songVol = v; if (songGain) songGain.gain.value = v; },
};

// -------------------------------------------------------------- oppstart
// Python vil ha standardbiblioteket som zip. Dette pakker tekstfilene ukomprimert, med fast dato.
function zip(entries) {
  const table = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
  const crc = d => { let c = ~0; for (const b of d) c = table[(c ^ b) & 255] ^ (c >>> 8); return ~c >>> 0; };
  const enc = new TextEncoder(), parts = [], dir = []; let at = 0;
  const head = (sig, size, fields) => { const v = new DataView(new ArrayBuffer(size)); v.setUint32(0, sig, true); for (const [o, x, b] of fields) b === 2 ? v.setUint16(o, x, true) : v.setUint32(o, x, true); return new Uint8Array(v.buffer); };
  for (const [name, text] of Object.entries(entries)) {
    const n = enc.encode(name), d = enc.encode(text), c = crc(d), z = d.length;
    const local = head(0x04034b50, 30, [[4, 20, 2], [12, 33, 2], [14, c], [18, z], [22, z], [26, n.length, 2]]);
    dir.push(head(0x02014b50, 46, [[4, 20, 2], [6, 20, 2], [14, 33, 2], [16, c], [20, z], [24, z], [28, n.length, 2], [42, at]]), n);
    parts.push(local, n, d); at += 30 + n.length + z;
  }
  const size = dir.reduce((s, a) => s + a.length, 0), count = dir.length / 2;
  return new Blob([...parts, ...dir, head(0x06054b50, 22, [[8, count, 2], [10, count, 2], [12, size], [16, at]])]);
}
async function start() {
  step("Henter bilder …");
  const font = new FontFace("PigFont", "url(font.ttf)");
  await font.load().then(() => document.fonts.add(font), () => {});
  await Promise.all(files.images.map(async f => {
    const i = new Image(); i.src = "img/" + f; await i.decode(); images[f.split(".")[0]] = i;
  }));
  step("Starter Python (ca. 15 MB første gang) …");
  const stdLibURL = URL.createObjectURL(zip(await (await fetch("py/stdlib.json")).json()));
  const py = await loadPyodide({ indexURL: new URL("./py/", import.meta.url).href, stdLibURL });
  const m = document.createElement("canvas").getContext("2d");
  py.registerJsModule("host", {
    sizes: JSON.stringify(Object.fromEntries(Object.entries(images).map(([k, i]) => [k, [i.width, i.height]]))),
    measure(s, size) { setFont(m, size); return Math.round(m.measureText(s).width); },
    fullscreen() { document.fullscreenElement ? document.exitFullscreen() : $("stage").requestFullscreen?.().catch(() => {}); },
  });
  const write = (p, t) => { py.FS.mkdirTree("/game/" + p.split("/").slice(0, -1).join("/")); py.FS.writeFile("/game/" + p, t); };
  for (const [p, t] of Object.entries(files.python)) write(p, t);
  for (const f of files.images) write("assets/img/" + f, "");
  for (const f of files.sounds) write("assets/snd/" + f, "");
  let old = ""; try { old = localStorage.getItem("pigfather2") || ""; } catch {}
  py.globals.set("old_records", old);
  py.runPython(`import sys; sys.path.insert(0, "/game")
from pathlib import Path
if old_records: (Path.home() / ".pig_father_2.json").write_text(old_records)
import pygame_web, boot`);
  const game = py.pyimport("boot");
  window.pig = game;

  const press = (code, down) => game.key(code, down);
  addEventListener("keydown", e => { if (KEYS[e.code] && !e.ctrlKey && !e.metaKey) { e.preventDefault(); if (!e.repeat) press(KEYS[e.code], true); } });
  addEventListener("keyup", e => { if (KEYS[e.code]) press(KEYS[e.code], false); });
  addEventListener("blur", () => game.blur());
  document.addEventListener("visibilitychange", () => { if (document.hidden) { game.blur(); audio?.suspend(); } else audio?.resume(); });
  for (const b of document.querySelectorAll("[data-key]")) {
    const code = KEYS[b.dataset.key];
    b.onpointerdown = e => { e.preventDefault(); b.setPointerCapture(e.pointerId); press(code, true); };
    b.onpointerup = b.onpointercancel = () => press(code, false);
    b.oncontextmenu = e => e.preventDefault();
  }

  let last = performance.now(), owed = 0, n = 0;
  function loop(now) {
    owed = Math.min(owed + (now - last) * 60 / 1000, 4); last = now;     // alltid 60 bilder i sekundet, også på 144 Hz
    const steps = Math.floor(owed + 0.02);
    if (steps > 0) {
      owed -= steps;
      for (const [op, ...a] of JSON.parse(game.frame(steps))) DO[op](...a);
      if (++n % 60 === 0) { const s = game.saved(); if (s && s !== old) { old = s; try { localStorage.setItem("pigfather2", s); } catch {} } }
    }
    requestAnimationFrame(loop);
  }
  $("go").textContent = "Start spillet"; $("go").disabled = false; step("Skru på lyden.");
  $("go").onclick = () => { $("cover").hidden = true; screen.focus(); startAudio(); last = performance.now(); requestAnimationFrame(loop); };
}
start().catch(e => { step("Spillet kunne ikke starte: " + e.message); console.error(e); });
