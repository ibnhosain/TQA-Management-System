/* Full-screen in-app player for a lecture's .pptx: click / tap / → to go on, ← to go back, Esc to close.
   Entrance animations and slide transitions play as in PowerPoint (fade, pop, zoom, fly, bounce, spin, wipe, wheel, float). */
import { useEffect, useMemo, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { NotebookText, PenLine, PictureInPicture2, RotateCw } from "lucide-react";
import { loadPptx } from "./pptx";
import { Ico } from "../icons";
import { InkLayer, InkToolbar } from "./Annotate.jsx";
import { createInk, INK_CSS, INK_KEYS } from "./ink.js";

/* 🔝 ভাসমান পর্দা (Document Picture-in-Picture, Chrome/Edge) — সবসময় সবার উপরে ভাসে, ভেতরে শুধু স্লাইড।
   উস্তাদ জুমে শুধু এই পর্দাটা শেয়ার করেন → শিক্ষার্থীরা কেবল স্লাইড দেখে, উস্তাদের স্ক্রিনের আর কিছু না;
   জুম শিক্ষার্থীর পর্দা অনুযায়ী নিজেই বড়-ছোট করে। ঢাকা পড়ে না বলে শেয়ার জমেও যায় না (আগের দারস-ব্যবস্থার মতো)।
   পর্দা যত ছোট-বড় করা হোক, স্লাইড পুরোটা মাপমতো বসে। এটি এই প্লেয়ারেরই অংশ (portal) — নেক্সট চাপলে সাথে সাথে বদলায়। */
const pipReady = () => typeof window !== "undefined" && "documentPictureInPicture" in window;

const CSS = `
@keyframes dk-fade{from{opacity:0}to{opacity:1}}
@keyframes dk-pop{0%{transform:scale(0);opacity:0}70%{transform:scale(1.18);opacity:1}100%{transform:scale(1)}}
@keyframes dk-zoom{from{transform:scale(0);opacity:0}to{transform:scale(1);opacity:1}}
@keyframes dk-flyB{from{transform:translateY(110vh)}to{transform:none}}
@keyframes dk-flyT{from{transform:translateY(-110vh)}to{transform:none}}
@keyframes dk-flyL{from{transform:translateX(-110vw)}to{transform:none}}
@keyframes dk-flyR{from{transform:translateX(110vw)}to{transform:none}}
@keyframes dk-bounce{0%{transform:translateY(-60%);opacity:0}45%{transform:translateY(0);opacity:1}62%{transform:translateY(-12%)}78%{transform:translateY(0)}90%{transform:translateY(-3%)}100%{transform:none}}
@keyframes dk-spin{from{transform:scale(0) rotate(-360deg);opacity:0}to{transform:scale(1) rotate(0);opacity:1}}
@keyframes dk-wipe{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}
@keyframes dk-wheel{from{clip-path:circle(0% at 50% 50%);transform:rotate(-90deg)}to{clip-path:circle(75% at 50% 50%);transform:none}}
@keyframes dk-float{from{transform:translateY(25%);opacity:0}to{transform:none;opacity:1}}
@keyframes dk-out{from{opacity:1}to{opacity:0}}
@keyframes dk-t-fade{from{opacity:0}to{opacity:1}}
@keyframes dk-t-push{from{transform:translateY(100%)}to{transform:none}}
@keyframes dk-t-pushl{from{transform:translateX(100%)}to{transform:none}}
@keyframes dk-t-cover{from{transform:translateX(-100%)}to{transform:none}}
@keyframes dk-t-zoom{from{transform:scale(.3);opacity:0}to{transform:none;opacity:1}}
@keyframes dk-t-circle{from{clip-path:circle(0% at 50% 50%)}to{clip-path:circle(75% at 50% 50%)}}
@keyframes dk-t-split{from{clip-path:inset(0 50% 0 50%)}to{clip-path:inset(0 0 0 0)}}
@keyframes dk-t-wipe{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}
.dk-stage *{box-sizing:border-box}
.dk-bar{overflow-x:auto;overflow-y:hidden;scrollbar-width:none}
.dk-bar::-webkit-scrollbar{display:none}
.dk-bar>*{flex-shrink:0;white-space:nowrap}
.dk-bar>b{flex-shrink:1;min-width:0}
/* 📱 সব পর্দায় (পরিচালকের চাওয়া): ওপরের সারি জায়গা না পেলে দ্বিতীয় লাইনে যায় — কোনো বোতাম
   পর্দার বাইরে লুকায় না। ছোট পর্দায় (ফোন, ট্যাব, ছোট ল্যাপটপ বা আড়াআড়ি ফোন) বোতামে শুধু
   আইকন, সারির ‹ › লুকায় (স্লাইডের পাশের বড় তীর থাকে)। ভাসমান পর্দা শুধু কম্পিউটারে চলে —
   আঙুলের যন্ত্রে বোতামটাই নেই। */
.dk-top{flex-wrap:wrap;row-gap:6px;padding:6px 12px!important;min-height:52px;box-sizing:border-box}
.dk-top>b{flex:1 1 120px;min-width:min(42%,240px)} /* শিরোনাম অন্তত এটুকু — বাকিরা পরের লাইনে যায় */
@media (max-width:1100px),(max-height:500px){.dk-top .dk-l{display:none}.dk-top .dk-nav{display:none}
  .dk-top .dk-ib{padding:6px 11px!important}}
@media (max-width:480px){.dk-top .dk-pct{display:none}}
@media (hover:none) and (pointer:coarse){.dk-top .dk-float{display:none}.dk-top button{min-height:38px}}
${INK_CSS}`;
const DUR = { fade: 500, pop: 600, zoom: 500, fly: 650, bounce: 900, spin: 700, wipe: 600, wheel: 700, float: 800, appear: 1 };
/* ⚠️ স্লাইডের আরবি (PowerPoint-এ Traditional Arabic) ব্রাউজারে Noto Naskh Arabic দিয়ে আঁকা হয়।
   Windows ল্যাপটপে Traditional Arabic থাকে, কিন্তু ব্রাউজারে বড় মাপে তার হরকত (যবর, সুকুন, খাড়া যবর ٰ, নিচের ٖ)
   জায়গা থেকে সরে যায় — ঘরের বাইরে, অন্য লাইনে পড়ে লেখা এলোমেলো দেখাত। Amiri-তে (Google Fonts) হরকত আরও উপরে
   উঠে যায়। Noto Naskh-এ হরকত সব যন্ত্রে ঠিক জায়গায় বসে — প্লেয়ার নিজেই লোড করে।
   Noto Naskh একই মাপে Traditional Arabic-এর চেয়ে বেশ চওড়া ও বড়, তাই AR_K দিয়ে ছোট করা — স্লাইডের ঘরে আগের মতোই ধরে। */
const AR_FACE = "'Noto Naskh Arabic','Traditional Arabic','Amiri',serif";
const AR_K = 0.72;
const FONT_FALLBACK = { "Traditional Arabic": AR_FACE, Cambria: "Cambria,'Caladea',Georgia,serif",
  Calibri: "Calibri,'Carlito','Segoe UI',Arial,sans-serif", Arial: "Arial,Helvetica,sans-serif" };
const fam = (f) => (f ? FONT_FALLBACK[f] || `'${f}',Calibri,Arial,sans-serif` : "Calibri,'Carlito','Segoe UI',Arial,sans-serif");

function animFor(e) {
  if (e.cls === "exit") return `dk-out ${DUR.fade}ms ease both`;
  let k = e.effect;
  if (k === "fly") k = { 4: "flyB", 1: "flyT", 8: "flyL", 2: "flyR" }[e.dir] || "flyB";
  if (k === "appear") return "none";
  return `dk-${k} ${DUR[e.effect] || 600}ms cubic-bezier(.2,.8,.3,1) ${e.delay || 0}ms both`;
}
function transitionCss(t) {
  if (!t) return "dk-t-fade 400ms ease both";
  const k = { fade: "fade", push: t.dir === "l" ? "pushl" : "push", cover: "cover", zoom: "zoom", circle: "circle", split: "split", wipe: "wipe", randomBar: "wipe" }[t.kind] || "fade";
  return `dk-t-${k} 600ms ease both`;
}

/* tz = ব্যবহারকারীর বেছে নেওয়া লেখার মাপ (১ = স্লাইডের নিজের মাপ) — কেবল লেখা বড়-ছোট হয়, ঘর/ছবি নয় */
function Text({ tx, s, tz = 1 }) {
  if (!tx) return null;
  const f = s * 12700 * tz;
  const v = { t: "flex-start", ctr: "center", b: "flex-end" }[tx.anchor] || "flex-start";
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", justifyContent: v,
      padding: `${tx.pad[0] * s}px ${tx.pad[1] * s}px ${tx.pad[2] * s}px ${tx.pad[3] * s}px`, overflow: "visible" }}>
      {tx.paras.map((p, i) => {
        const rtl = p.rtl || p.runs.some((r) => /[؀-ۿ]/.test(r.t || ""));
        const align = { l: rtl ? "right" : "left", ctr: "center", r: "right", just: "justify" }[p.algn] || "left";
        const align2 = p.algn === "l" && rtl ? "left" : align;
        const empty = !p.runs.some((r) => r.t);
        return (
          <div key={i} dir={rtl ? "rtl" : "ltr"} style={{ textAlign: p.algn === "ctr" ? "center" : align2, marginTop: p.bef * f, marginBottom: p.aft * f,
            paddingLeft: p.marL * s, lineHeight: 1.15, whiteSpace: tx.wrap || tz > 1 ? "pre-wrap" : "pre", wordBreak: "normal", minHeight: empty ? p.endSz * f * 1.15 : undefined }}>
            {p.bullet ? <span>{p.bullet} </span> : null}
            {p.runs.map((r, k) => {
              if (r.br) return <br key={k} />;
              const ar = /[؀-ۿ]/.test(r.t || "");
              const face = ar ? r.cs || r.font : r.font;
              // আরবি লেখা Noto Naskh-এ (উপরের নোট) — Traditional Arabic-এর মাপে মেলাতে ছোট করা
              const arK = ar && (!face || face === "Traditional Arabic" || /^\+/.test(face)) ? AR_K : 1;
              return (
                <span key={k} style={{ fontSize: r.sz * f * arK, fontWeight: r.b ? 700 : 400, fontStyle: r.i ? "italic" : "normal",
                  textDecoration: r.u ? "underline" : "none", color: r.col || "#000",
                  fontFamily: ar && arK !== 1 ? AR_FACE : fam(face) }}>{r.t}</span>
              );
            })}
          </div>
        );
      })}
    </div>
  );
}

function star(n, inner = 0.38) {
  const pts = [];
  for (let i = 0; i < n * 2; i++) {
    const a = -Math.PI / 2 + (i * Math.PI) / n, r = i % 2 ? inner * 0.5 : 0.5;
    pts.push(`${50 + r * 100 * Math.cos(a)},${50 + r * 100 * Math.sin(a)}`);
  }
  return pts.join(" ");
}

function Item({ it, s, anim, hidden, tz }) {
  const box = { position: "absolute", left: it.x * s, top: it.y * s, width: it.w * s, height: it.h * s,
    transform: `${it.rot ? `rotate(${it.rot}deg)` : ""}${it.flipH ? " scaleX(-1)" : ""}${it.flipV ? " scaleY(-1)" : ""}` || undefined,
    visibility: hidden ? "hidden" : "visible", animation: anim || undefined };
  if (it.kind === "pic") {
    if (!it.src) return null;
    if (it.crop) {
      const [l, t, r, b] = it.crop, iw = (it.w * s) / (1 - l - r), ih = (it.h * s) / (1 - t - b);
      return <div style={{ ...box, overflow: "hidden" }}><img alt="" draggable={false} src={it.src} style={{ position: "absolute", left: -l * iw, top: -t * ih, width: iw, height: ih }} /></div>;
    }
    return <img alt="" draggable={false} src={it.src} style={{ ...box, objectFit: "fill" }} />;
  }
  if (it.kind === "tbl") {
    const tw = it.cols.reduce((a, b) => a + b, 0);
    return (
      <table style={{ ...box, height: "auto", borderCollapse: "collapse", tableLayout: "fixed" }}>
        <colgroup>{it.cols.map((c, i) => <col key={i} style={{ width: `${(c / tw) * 100}%` }} />)}</colgroup>
        <tbody>{it.rows.map((r, i) => (
          <tr key={i} style={{ height: r.h * s }}>{r.cells.filter((c) => !c.hm).map((c, k) => (
            <td key={k} colSpan={c.span} style={{ position: "relative", background: c.fill || "transparent", verticalAlign: { t: "top", ctr: "middle", b: "bottom" }[c.anchor] || "top",
              border: c.border ? `${Math.max(1, c.border.w * s)}px solid ${c.border.c}` : "1px solid #d7e7dc", padding: 0 }}>
              <div style={{ position: "relative", minHeight: r.h * s }}><Text tx={{ ...c.text, pad: c.pad, anchor: c.anchor }} s={s} tz={tz} /></div>
            </td>))}</tr>))}</tbody>
      </table>
    );
  }
  const g = it.geom;
  const border = it.line ? `${Math.max(1, it.line.w * s)}px solid ${it.line.c}` : "none";
  let shapeEl = null;
  if (g === "star5" || g === "star4" || g === "star6" || g === "triangle" || g === "rightArrow" || g === "leftArrow" || g === "heart") {
    const poly = { star5: star(5), star4: star(4, 0.2), star6: star(6), triangle: "50,0 100,100 0,100",
      rightArrow: "0,30 60,30 60,0 100,50 60,100 60,70 0,70", leftArrow: "100,30 40,30 40,0 0,50 40,100 40,70 100,70" }[g];
    shapeEl = g === "heart"
      ? <svg viewBox="0 0 100 100" preserveAspectRatio="none" style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }}><path d="M50 90 C10 60 0 35 20 18 C35 5 50 18 50 28 C50 18 65 5 80 18 C100 35 90 60 50 90Z" fill={it.fill || "none"} /></svg>
      : <svg viewBox="0 0 100 100" preserveAspectRatio="none" style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }}><polygon points={poly} fill={it.fill || "none"} stroke={it.line?.c || "none"} strokeWidth={it.line ? 1 : 0} /></svg>;
  } else if (it.fill || it.line) {
    const radius = g === "ellipse" ? "50%" : g === "roundRect" ? Math.min(it.w, it.h) * s * (it.adj / 100000) : 0;
    shapeEl = <div style={{ position: "absolute", inset: 0, background: it.fill || "transparent", border, borderRadius: radius }} />;
  }
  return <div style={box}>{shapeEl}<Text tx={it.text} s={s} tz={tz} /></div>;
}

/* বাংলা স্লাইডের PowerPoint section-এর নাম → টপিকের চাবি (ইংরেজি স্লাইডের নামের মতো),
   যাতে একই টপিক দুই ভাষার স্লাইডেই নিজের অংশ খোলে */
const SECTION_ALIAS = { "শুরু": "Start", "কায়দা": "Qaida", "দুআ": "Duas", "সালাত": "Salah", "মাসআলা": "Masail", "শেষ": "Closing" };

function rangeOf(deck, part) {
  const all = [0, deck.slides.length];
  const secs = (deck.sections || []).map((s) => ({ ...s, name: SECTION_ALIAS[s.name] || s.name }));
  if (!part?.key) return all;
  const me = secs.find((s) => s.name === part.key);
  if (!me) return all;
  const mine = secs.filter((s) => (part.keys || []).includes(s.name)).sort((a, b) => a.start - b.start);
  const from = mine[0] === me ? 0 : me.start;
  const nxt = mine.find((s) => s.start > me.start);
  return [from, nxt ? nxt.start : deck.slides.length];
}

/* একটি স্লাইড, `scale` মাপে — প্লেয়ারের পর্দা আর ভাসমান পর্দা দুটোই এটাই আঁকে */
function Stage({ deck, slide, state, scale, shadow = true, tz = 1 }) {
  return (
    <div className="dk-stage" style={{ position: "relative", flexShrink: 0, width: deck.W * scale, height: deck.H * scale, background: slide.bg, overflow: "hidden",
      boxShadow: shadow ? "0 8px 40px rgba(0,0,0,.5)" : "none", animation: transitionCss(slide.transition) }}>
      {slide.items.map((it, i) => {
        const sst = !it.under ? state[it.id] : null;
        return <Item key={i} it={it} s={scale} anim={sst?.anim} hidden={sst?.hidden} tz={tz} />;
      })}
    </div>
  );
}

export default function DeckPlayer({ buffer, title, onClose, finish, part, autoFinish = true, floating = false, extra = null }) {
  const [done, setDone] = useState(false);   // শেষ স্লাইডের পর — কভার-টিকের প্যানেল নিজে থেকে আসে
  const [deck, setDeck] = useState(null);
  const [err, setErr] = useState("");
  const [n, setN] = useState(0);
  const [step, setStep] = useState(0);
  const [notes, setNotes] = useState(false);
  const [size, setSize] = useState({ w: window.innerWidth, h: window.innerHeight });
  const wrap = useRef(null);
  // ✏️ আঁকাআঁকি (Annotate.jsx) — প্লেয়ার আর ভাসমান পর্দা একই আঁকা দেখায়
  const [ink] = useState(createInk);
  const [drawBar, setDrawBar] = useState(false);
  const closeDraw = () => { ink.setTool("off"); setDrawBar(false); };
  // অ্যাপের "AA" লেখা-বড় পুরো পাতায় CSS zoom বসায় (<html>) — স্লাইডেও লাগত, ফলে স্লাইড স্ক্রিনের চেয়ে বড় হয়ে
  // ডান ও নিচের অংশ কেটে যেত। প্লেয়ারে উল্টো zoom দিয়ে স্লাইড সবসময় স্বাভাবিক মাপে, পুরো স্ক্রিনে ধরে।
  const [unzoom] = useState(() => 1 / (parseFloat(document.documentElement.style.zoom) || 1));
  /* লেখা বড়-ছোট (A− / A+) — ল্যাপটপ, ফোন, প্রজেক্টর যার যেমন দরকার। এই যন্ত্রে মনে থাকে। */
  const TZ_KEY = "tqa_deck_text_size";
  const [tz, setTzRaw] = useState(() => {
    try {
      const v = parseFloat(window.localStorage.getItem(TZ_KEY));
      return v >= 0.6 && v <= 1.6 ? v : 1;
    } catch (e) {
      return 1;
    }
  });
  const setTz = (fn) =>
    setTzRaw((old) => {
      const v = Math.round(Math.min(1.6, Math.max(0.6, typeof fn === "function" ? fn(old) : fn)) * 10) / 10;
      try {
        window.localStorage.setItem(TZ_KEY, String(v));
      } catch (e) {
        /* প্রাইভেট মোড — শুধু এবারের জন্য */
      }
      return v;
    });

  useEffect(() => {
    let d;
    loadPptx(buffer).then((x) => { d = x; setDeck(x); setN(rangeOf(x, part)[0]); setStep(0); }).catch((e) => setErr(String(e?.message || e)));
    if (!document.getElementById("dk-css")) { const st = document.createElement("style"); st.id = "dk-css"; st.textContent = CSS; document.head.appendChild(st); }
    if (!document.getElementById("dk-arabic")) { const l = document.createElement("link"); l.id = "dk-arabic"; l.rel = "stylesheet";
      l.href = "https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;700&family=Amiri:wght@400;700&display=swap"; document.head.appendChild(l); }
    const r = () => setSize({ w: window.innerWidth, h: window.innerHeight });
    window.addEventListener("resize", r);
    return () => { window.removeEventListener("resize", r); d && d.dispose(); };
  }, [buffer]);

  // part = { key, keys }: শুধু এই টপিকের বইয়ের অংশ (PowerPoint section) চলে, পরের টপিকের অংশ এলে থামে
  const [from, to] = deck ? rangeOf(deck, part) : [0, 0];
  const slide = deck?.slides[n];
  const clicks = slide?.steps.clicks.length || 0;
  const next = () => { if (!deck) return; if (step < clicks) setStep(step + 1); else if (n < to - 1) { setN(n + 1); setStep(0); } else if (finish && autoFinish) setDone(true); };
  const prev = () => { if (!deck) return; if (step > 0) setStep(step - 1); else if (n > from) { const p = deck.slides[n - 1]; setN(n - 1); setStep(p.steps.clicks.length); } };

  // 🔝 ভাসমান পর্দা — উইন্ডো আর তার ভেতরের মাপ
  const [floatWin, setFloatWin] = useState(null);
  const [fsz, setFsz] = useState({ w: 960, h: 540 });
  const [floatMsg, setFloatMsg] = useState("");
  // ⚠️ requestWindow ডাকতে হয় ক্লিকের ভেতর থেকেই, নইলে ব্রাউজার আটকে দেয়
  const openFloat = async () => {
    if (floatWin) { try { floatWin.focus(); } catch { /* আগেই বন্ধ */ } return; }
    if (!pipReady()) { setFloatMsg("This browser has no floating screen — please use Chrome or Edge on a computer."); return; }
    try {
      const W = 960, H = Math.round(960 * (deck ? deck.H / deck.W : 9 / 16));
      const w = await window.documentPictureInPicture.requestWindow({ width: W, height: H });
      const d = w.document;
      d.title = "TQA Slides";
      const st = d.createElement("style");
      st.textContent = CSS + "html,body{margin:0;padding:0;height:100%;overflow:hidden;background:#000;user-select:none}";
      d.head.appendChild(st);
      // ফন্ট (Amiri ইত্যাদি) — নতুন উইন্ডোর নিজের document, তাই সাথে নিতে হয়
      document.querySelectorAll('link[rel="stylesheet"]').forEach((l) => {
        const c = d.createElement("link"); c.rel = "stylesheet"; c.href = l.href; d.head.appendChild(c);
      });
      const r = () => setFsz({ w: w.innerWidth, h: w.innerHeight });
      r();
      w.addEventListener("resize", r);
      w.addEventListener("pagehide", () => setFloatWin(null));   // উস্তাদ নিজে বন্ধ করলে
      setFloatMsg("");
      setFloatWin(w);
    } catch (e) { setFloatMsg("Could not open the floating screen — " + (e?.message || "")); }
  };
  // প্লেয়ার বন্ধ হলে ভাসমান পর্দাও যায়
  useEffect(() => () => { try { floatWin && floatWin.close(); } catch { /* আগেই বন্ধ */ } }, [floatWin]);

  useEffect(() => {
    const k = (e, inFloat) => {
      if (done) return;
      if (/^(INPUT|TEXTAREA|SELECT)$/.test(e.target?.tagName || "")) return;
      // ✏️ আঁকার চাবি — Ctrl+Z সবসময়; অক্ষর-চাবি কেবল আঁকার সারি খোলা থাকলে (ভুলে চাপলে যেন টুল না বদলায়)
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "z") { e.preventDefault(); ink.undo(n); return; }
      if (e.key === "Escape" && ink.s.tool !== "off") { e.preventDefault(); ink.setTool("off"); return; }
      if (drawBar && !e.ctrlKey && !e.metaKey && !e.altKey && INK_KEYS[e.key.toLowerCase()]) {
        e.preventDefault(); ink.setTool(INK_KEYS[e.key.toLowerCase()]); return;
      }
      if (["ArrowRight", "ArrowDown", "PageDown", " ", "Enter"].includes(e.key)) { e.preventDefault(); next(); }
      else if (["ArrowLeft", "ArrowUp", "PageUp", "Backspace"].includes(e.key)) { e.preventDefault(); prev(); }
      else if (e.key === "Escape" && !inFloat) onClose && onClose();
      else if (e.key === "+" || e.key === "=") setTz((v) => v + 0.1);
      else if (e.key === "-" || e.key === "_") setTz((v) => v - 0.1);
    };
    const kf = (e) => k(e, true);
    window.addEventListener("keydown", k);
    floatWin?.addEventListener("keydown", kf);   // ভাসমান পর্দায় ক্লিক করে রাখলেও তীর-চাবি চলে
    return () => { window.removeEventListener("keydown", k); floatWin?.removeEventListener("keydown", kf); };
  });

  const notesH = notes ? Math.min(220, size.h * 0.28) : 0;
  const barH = 52;
  // স্লাইডের জায়গা যতটুকু আসলে খালি (উপরের পট্টি, নির্দেশনা, নোট বাদে) — সেটাই মেপে বসানো
  const area = useRef(null);
  const [box, setBox] = useState(null);
  useEffect(() => {
    const el = area.current;
    if (!el || typeof ResizeObserver === "undefined") return undefined;
    const ro = new ResizeObserver(() => setBox({ w: el.clientWidth, h: el.clientHeight }));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);
  const avail = box || { w: size.w, h: size.h - barH - notesH };
  /* বড় তীর দুটো কোথায়: পাশে (দুই পাশে ৭৮px) নাকি স্লাইডের নিচে (৮৪px) — যেভাবে স্লাইড বড় হয়।
     খাড়া ফোন/ট্যাবে নিচে (নইলে ফোনে স্লাইড পর্দার অর্ধেক হয়ে যেত), ল্যাপটপ ও আড়াআড়িতে পাশে।
     মাপ EMU-তে, তাই খুব ছোট সংখ্যা। */
  const fit = (w, h) => (deck ? Math.max(1e-6, Math.min(w / deck.W, h / deck.H)) : 1);
  const sideScale = fit(avail.w - 156, avail.h);
  const lowScale = fit(avail.w - 16, avail.h - 84);
  const below = !!deck && lowScale > sideScale * 1.04;
  const scale = below ? lowScale : sideScale;
  const arrowD = Math.min(avail.w, avail.h) < 480 ? 56 : 64;
  /* 📱 খাড়া ফোনে মনে করিয়ে দেওয়া — আড়াআড়ি ধরলে স্লাইড অনেক বড় হয়। এই যন্ত্রে প্রথম ৩ বার,
     ৭ সেকেন্ড; আঙুলে বাধা দেয় না (pointer-events নেই), ফোন ঘোরালেই সরে যায়। */
  const [turnHint, setTurnHint] = useState(() => {
    if (!(window.innerWidth < 600 && window.innerHeight > window.innerWidth)) return false;
    try {
      const k = "tqa_deck_turn_hint";
      const c = +window.localStorage.getItem(k) || 0;
      if (c >= 3) return false;
      window.localStorage.setItem(k, String(c + 1));
    } catch {
      /* প্রাইভেট মোড — তবুও দেখাই */
    }
    return true;
  });
  const slideReady = !!slide;   // ৭ সেকেন্ড গোনা শুরু স্লাইড আসার পর (ধীর নেটে খুলতেই সময় লাগে)
  useEffect(() => {
    if (!turnHint || !slideReady) return undefined;
    const t = setTimeout(() => setTurnHint(false), 7000);
    return () => clearTimeout(t);
  }, [turnHint, slideReady]);

  // which items are hidden/animating at this step
  const state = useMemo(() => {
    if (!slide) return {};
    const st = {};
    const entr = new Set();
    for (const g of slide.steps.clicks) for (const e of g) if (e.cls === "entr") entr.add(e.id);
    for (const e of slide.steps.auto) if (e.cls === "entr") st[e.id] = { anim: animFor(e) };
    for (const id of entr) if (!st[id]) st[id] = { hidden: true };
    for (let k = 0; k < step; k++) for (const e of slide.steps.clicks[k]) {
      st[e.id] = e.cls === "exit" ? { hidden: k < step - 1, anim: k === step - 1 ? animFor(e) : undefined } : { anim: k === step - 1 ? animFor(e) : undefined };
    }
    return st;
  }, [slide, step]);

  // iPhone-এর Safari-তে পুরো-পর্দা (Fullscreen API) নেই — সেখানে বোতামটাই দেখানো হয় না
  const fsOk = typeof document !== "undefined" && !!document.fullscreenEnabled;
  const btn = { background: "rgba(255,255,255,.12)", color: "#fff", border: "1px solid rgba(255,255,255,.25)", borderRadius: 999, padding: "6px 14px", cursor: "pointer", font: "inherit", fontSize: 14 };
  return (
    <div ref={wrap} onContextMenu={(e) => e.preventDefault()} style={{ position: "fixed", inset: 0, zoom: unzoom, background: "#0d1f16", zIndex: 2000, display: "flex", flexDirection: "column", userSelect: "none" }}>
      {/* ফোনে বোতাম না ধরলে সারিটা পাশে টেনে সরানো যায় */}
      <div className="dk-bar dk-top" style={{ display: "flex", alignItems: "center", gap: 8, color: "#fff" }}>
        <b style={{ flex: 1, overflow: "hidden", whiteSpace: "nowrap", textOverflow: "ellipsis" }}>{title}</b>
        {extra}
        {deck && <span style={{ opacity: 0.8, fontSize: 14 }}>{n - from + 1} / {to - from}</span>}
        <button className="dk-nav" aria-label="Previous" style={btn} onClick={prev}>‹</button>
        <button className="dk-nav" aria-label="Next" style={btn} onClick={next}>›</button>
        <span role="group" aria-label="Text size" style={{ display: "inline-flex", alignItems: "center", border: "1px solid rgba(255,255,255,.25)", borderRadius: 999, overflow: "hidden" }}>
          <button title="Smaller text  ( − )" aria-label="Smaller text" disabled={tz <= 0.6} onClick={() => setTz((v) => v - 0.1)}
            style={{ ...btn, border: "none", borderRadius: 0, padding: "6px 11px", opacity: tz <= 0.6 ? 0.4 : 1, fontWeight: 700 }}>A−</button>
          <button className="dk-pct" title="Back to the normal size" aria-label="Normal text size" onClick={() => setTz(1)}
            style={{ ...btn, border: "none", borderRadius: 0, padding: "6px 4px", minWidth: 46, fontSize: 12.5, background: "rgba(255,255,255,.06)" }}>{Math.round(tz * 100)}%</button>
          <button title="Bigger text  ( + )" aria-label="Bigger text" disabled={tz >= 1.6} onClick={() => setTz((v) => v + 0.1)}
            style={{ ...btn, border: "none", borderRadius: 0, padding: "6px 11px", opacity: tz >= 1.6 ? 0.4 : 1, fontWeight: 700, fontSize: 16 }}>A+</button>
        </span>
        <button className="dk-ib" title={notes ? "Hide the teacher's notes" : "Show the teacher's notes"} aria-label={notes ? "Hide notes" : "Notes"}
          aria-pressed={notes} onClick={() => setNotes((v) => !v)}
          style={{ ...btn, display: "inline-flex", alignItems: "center", gap: 6, ...(notes ? { background: "rgba(255,255,255,.26)" } : {}) }}>
          <NotebookText size={16} strokeWidth={2.3} aria-hidden="true" /><span className="dk-l">{notes ? "Hide notes" : "Notes"}</span>
        </button>
        <button className="dk-ib" title="Draw on the slide — laser, torch, pen, highlighter, box, circle, arrow, focus" aria-label="Draw"
          aria-pressed={drawBar} onClick={() => (drawBar ? closeDraw() : setDrawBar(true))}
          style={{ ...btn, display: "inline-flex", alignItems: "center", gap: 6, fontWeight: 700,
            ...(drawBar ? { background: "#facc15", color: "#0d1f16", borderColor: "#facc15" } : {}) }}>
          <PenLine size={16} strokeWidth={2.4} aria-hidden="true" /><span className="dk-l">Draw</span>
        </button>
        {floating && (
          <button className="dk-ib dk-float" title="A slide-only window that stays on top — share just this window in Zoom" onClick={openFloat}
            aria-label={floatWin ? "Floating screen on" : "Floating screen"}
            style={{ ...btn, display: "inline-flex", alignItems: "center", gap: 6, fontWeight: 700,
              ...(floatWin ? { background: "#1a7a44", borderColor: "#4ade80" } : { background: "#c9962a", borderColor: "#e9c46a" }) }}>
            <PictureInPicture2 size={16} strokeWidth={2.4} aria-hidden="true" /><span className="dk-l">{floatWin ? "Floating screen on" : "Floating screen"}</span>
          </button>
        )}
        {fsOk && (
          <button title="Full screen" aria-label="Full screen" style={btn}
            onClick={() => (document.fullscreenElement ? document.exitFullscreen() : wrap.current.requestFullscreen?.())}><Ico e="⛶" /></button>
        )}
        {finish && (
          <button className="dk-ib" title="Topics" aria-label="Topics" style={{ ...btn, display: "inline-flex", alignItems: "center", gap: 6 }}
            onClick={() => setDone(true)}><Ico e="✓" /><span className="dk-l">Topics</span></button>
        )}
        <button title="Close" aria-label="Close" style={btn} onClick={onClose}><Ico e="✕" /></button>
      </div>
      {drawBar && slide && <InkToolbar ink={ink} page={n} onClose={closeDraw} />}
      {floating && (floatWin || floatMsg) && (
        <div style={{ padding: "7px 14px", fontSize: 13.5, lineHeight: 1.5, color: floatWin ? "#d9f7e4" : "#ffe1a8",
          background: floatWin ? "rgba(26,122,68,.35)" : "rgba(201,150,42,.25)", borderTop: "1px solid rgba(255,255,255,.12)" }}>
          {floatWin
            ? <>The floating screen is on. In Zoom: <b>Share Screen → choose the “TQA Slides” window</b> (not your whole screen) — students will see only the slide. Drag its corner to any size; the slide always fits. Change slides here or in the floating screen.</>
            : floatMsg}
        </div>
      )}
      <div ref={area} onClick={next} style={{ flex: 1, minHeight: 0, display: "grid", placeItems: "center", overflow: "hidden", cursor: "pointer", position: "relative",
        boxSizing: "border-box", paddingBottom: below ? 84 : 0 }}>
        {/* iPad/ফোনে আঙুল দিয়ে চালানোর বড় তীর — বামে আগের, ডানে পরের; খাড়া পর্দায় স্লাইডের নিচে */}
        {deck && [["‹", prev, { left: below ? "max(12px, calc(50% - 150px))" : 10 }], ["›", next, { right: below ? "max(12px, calc(50% - 150px))" : 10 }]].map(([t, fn, side]) => (
          <button key={t} aria-label={t === "‹" ? "Previous" : "Next"} onClick={(e) => { e.stopPropagation(); fn(); }}
            style={{ position: "absolute", ...(below ? { bottom: 14 } : { top: "50%", transform: "translateY(-50%)" }), ...side, zIndex: 3,
              width: arrowD, height: arrowD, borderRadius: "50%",
              border: "2px solid rgba(255,255,255,.55)", background: "rgba(26,92,58,.78)", color: "#fff", fontSize: arrowD * 0.62, lineHeight: `${arrowD - 8}px`,
              padding: 0, cursor: "pointer", boxShadow: "0 4px 14px rgba(0,0,0,.35)", touchAction: "manipulation" }}>{t}</button>
        ))}
        {turnHint && below && slide && (
          <div role="status" style={{ position: "absolute", top: 12, left: "50%", transform: "translateX(-50%)", zIndex: 3, pointerEvents: "none",
            display: "flex", alignItems: "center", gap: 8, padding: "8px 14px", borderRadius: 999, whiteSpace: "nowrap", maxWidth: "calc(100% - 24px)",
            background: "rgba(255,255,255,.14)", border: "1px solid rgba(255,255,255,.25)", color: "#fff", fontSize: 13.5, fontWeight: 600 }}>
            <RotateCw size={16} strokeWidth={2.4} aria-hidden="true" /> Turn your phone sideways for a bigger slide
          </div>
        )}
        {err && <div style={{ color: "#fff", padding: 20 }}>Could not open this file: {err}</div>}
        {!deck && !err && <div style={{ color: "#fff" }}>Opening…</div>}
        {slide && (
          <div style={{ position: "relative", flexShrink: 0, width: deck.W * scale, height: deck.H * scale }}>
            <Stage key={n} deck={deck} slide={slide} state={state} scale={scale} tz={tz} />
            <InkLayer ink={ink} page={n} ratio={deck.H / deck.W} />
          </div>
        )}
      </div>
      {/* ভাসমান পর্দা — শুধু স্লাইড, পর্দার মাপে পুরোটা; ক্লিক = পরের, ডান-ক্লিক = আগের */}
      {floatWin && slide && createPortal(
        <div onClick={next} onContextMenu={(e) => { e.preventDefault(); prev(); }}
          style={{ width: "100vw", height: "100vh", display: "flex", alignItems: "center", justifyContent: "center", overflow: "hidden", background: "#000", cursor: "pointer" }}>
          <div style={{ position: "relative", flexShrink: 0, width: deck.W * Math.min(fsz.w / deck.W, fsz.h / deck.H), height: deck.H * Math.min(fsz.w / deck.W, fsz.h / deck.H) }}>
            <Stage key={n} deck={deck} slide={slide} state={state} shadow={false} scale={Math.min(fsz.w / deck.W, fsz.h / deck.H)} tz={tz} />
            <InkLayer ink={ink} page={n} ratio={deck.H / deck.W} />
          </div>
        </div>,
        floatWin.document.body,
      )}
      {done && finish && finish(() => setDone(false))}
      {notes && slide && (
        <div style={{ height: notesH, overflow: "auto", background: "#fff8e6", color: "#1f2a24", padding: "10px 16px", whiteSpace: "pre-wrap", fontSize: 15, borderTop: "3px solid #c9962a" }}>
          {slide.notes || "—"}
        </div>
      )}
    </div>
  );
}
