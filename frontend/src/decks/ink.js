/* ✏️ আঁকাআঁকির store ও নিয়ম — Annotate.jsx-এর স্তর ও সারি এটাই ব্যবহার করে। বিস্তারিত সেখানে। */
import { useSyncExternalStore } from "react";
import {
  Circle, Eraser, Flashlight, Focus, Highlighter, MousePointer2, MoveUpRight, Pen, Sparkles, Square,
} from "lucide-react";

export const VW = 1600; // স্লাইডের আঁকার মাপ (চওড়া); উচ্চতা স্লাইডের অনুপাতে

export const INK_CSS = `
@keyframes ink-fade{from{opacity:.95}to{opacity:0}}
.ink-trail{animation:ink-fade 650ms linear forwards}
.ink-bar{overflow-x:auto;overflow-y:hidden;scrollbar-width:none;-webkit-overflow-scrolling:touch}
.ink-bar::-webkit-scrollbar{display:none}
.ink-bar>*{flex-shrink:0;white-space:nowrap}
/* পর্দা যত চওড়া: ছোট ল্যাপটপে টুলের নাম লুকিয়ে শুধু আইকন (নাম title-এ থাকে),
   ট্যাব/ফোনে কয়েক সারিতে ভাঙে (পাশে সরাতে হয় না, সব বোতাম চোখে পড়ে);
   আঙুলের পর্দায় (ট্যাব/ফোন) বোতাম বড় */
@media (max-width:1560px){.ink-bar .ink-t .ink-l{display:none}.ink-bar .ink-t{padding:6px 9px!important}}
@media (max-width:1080px){.ink-bar{flex-wrap:wrap;justify-content:center;row-gap:6px}.ink-bar .ink-sep{display:none}}
@media (max-width:1100px){.ink-bar .ink-a .ink-l{display:none}}
@media (pointer:coarse){.ink-bar .ink-t,.ink-bar .ink-s,.ink-bar .ink-a{min-height:40px;min-width:40px;justify-content:center}
  .ink-bar .ink-c{width:30px!important;height:30px!important}}
`;

export const INK_COLORS = ["#ef4444", "#facc15", "#22c55e", "#3b82f6", "#f97316", "#ec4899", "#ffffff", "#111827"];
export const WIDTH = {
  pen: [3, 6, 11],
  hl: [18, 30, 46],
  shape: [3, 6, 10],
  laser: [7, 11, 16],
  torch: [120, 180, 250],
  eraser: [14, 26, 44],
};
// কোন টুলের রঙ কোন দলে — হাইলাইটার নিজের হলুদ রাখে, কলম লাল
export const GROUP = { laser: "laser", pen: "pen", hl: "hl", rect: "shape", ellipse: "shape", arrow: "shape" };
export const DRAW = new Set(["pen", "hl", "rect", "ellipse", "arrow", "spot", "eraser"]);

export const INK_TOOLS = [
  { id: "off", label: "Click", icon: MousePointer2, key: "Esc", tip: "Normal — click to go to the next slide" },
  { id: "laser", label: "Laser", icon: Sparkles, key: "L", tip: "A light that follows the mouse" },
  { id: "torch", label: "Torch", icon: Flashlight, key: "T", tip: "Darkens the slide — light only around the mouse" },
  { id: "pen", label: "Pen", icon: Pen, key: "P", tip: "Draw freely" },
  { id: "hl", label: "Highlight", icon: Highlighter, key: "H", tip: "See-through marker" },
  { id: "rect", label: "Box", icon: Square, key: "R", tip: "Drag to draw a box around a part" },
  { id: "ellipse", label: "Circle", icon: Circle, key: "O", tip: "Drag to circle a part" },
  { id: "arrow", label: "Arrow", icon: MoveUpRight, key: "A", tip: "Drag to point with an arrow" },
  { id: "spot", label: "Focus", icon: Focus, key: "F", tip: "Drag over a part — the rest of the slide goes dark" },
  { id: "eraser", label: "Eraser", icon: Eraser, key: "E", tip: "Touch a drawing to remove it" },
];
export const INK_KEYS = Object.fromEntries(INK_TOOLS.filter((t) => t.key.length === 1).map((t) => [t.key.toLowerCase(), t.id]));

/* রাবার — কোনো আঁকার গায়ে লাগল কিনা */
const segDist = (px, py, x1, y1, x2, y2) => {
  const dx = x2 - x1, dy = y2 - y1;
  const L = dx * dx + dy * dy;
  const t = L ? Math.max(0, Math.min(1, ((px - x1) * dx + (py - y1) * dy) / L)) : 0;
  return Math.hypot(px - (x1 + t * dx), py - (y1 + t * dy));
};
function hits(a, px, py, r) {
  const tol = r + (a.w || 0) / 2;
  if (a.type === "pen" || a.type === "hl") {
    for (let i = 0; i < a.pts.length; i++) {
      const p = a.pts[i], q = a.pts[i + 1] || p;
      if (segDist(px, py, p[0], p[1], q[0], q[1]) <= tol) return true;
    }
    return false;
  }
  const x = Math.min(a.x1, a.x2), y = Math.min(a.y1, a.y2), X = Math.max(a.x1, a.x2), Y = Math.max(a.y1, a.y2);
  if (a.type === "arrow") return segDist(px, py, a.x1, a.y1, a.x2, a.y2) <= tol + 6;
  if (a.type === "rect")
    return [[x, y, X, y], [X, y, X, Y], [X, Y, x, Y], [x, Y, x, y]].some((s) => segDist(px, py, ...s) <= tol);
  if (a.type === "ellipse") {
    const cx = (x + X) / 2, cy = (y + Y) / 2, rx = Math.max(1, (X - x) / 2), ry = Math.max(1, (Y - y) / 2);
    const k = Math.hypot((px - cx) / rx, (py - cy) / ry);
    return Math.abs(k - 1) * Math.min(rx, ry) <= tol;
  }
  if (a.type === "spot") return px >= x && px <= X && py >= y && py <= Y; // ফোকাসের ভেতরে ছুঁলে সরে
  return false;
}

export function createInk() {
  const subs = new Set();
  const s = {
    tool: "off",
    size: 1, // 0, 1, 2
    colors: { laser: "#ef4444", pen: "#ef4444", hl: "#facc15", shape: "#ef4444" },
    pages: new Map(), // স্লাইড/পাতা → [আঁকা]
    draft: null,
    pointer: null, // { page, x, y } — লেজার/টর্চ
    trail: [], // [{ x1, y1, x2, y2, t, id }]
    seq: 0,
    ver: 0, // যেকোনো বদল — টুলের সারি এটা দেখে
    gver: 0, // সব পাতার বদল (টুল, রঙ, মাপ)
    pver: new Map(), // এক পাতার বদল
  };
  /* emit(page…) — শুধু সেই পাতার স্তর নতুন করে আঁকা হয়; emit() — সব পাতার।
     বইয়ে ১০০ পাতা থাকলেও লেজার নাড়ালে কেবল মাউসের নিচের পাতাটা আঁকা হয়। */
  const emit = (...pages) => {
    s.ver += 1;
    if (pages.length) pages.forEach((p) => s.pver.set(p, (s.pver.get(p) || 0) + 1));
    else s.gver += 1;
    subs.forEach((f) => f());
  };
  const list = (page) => {
    if (!s.pages.has(page)) s.pages.set(page, []);
    return s.pages.get(page);
  };
  const colorOf = (tool) => s.colors[GROUP[tool]] || "#ef4444";
  const erase = (page, x, y) => {
    const l = list(page);
    const r = WIDTH.eraser[s.size];
    const keep = l.filter((a) => !hits(a, x, y, r));
    if (keep.length !== l.length) {
      s.pages.set(page, keep);
      emit(page);
    }
  };
  return {
    s,
    subscribe(f) {
      subs.add(f);
      return () => subs.delete(f);
    },
    emit,
    list,
    color(tool = s.tool) {
      return colorOf(tool);
    },
    setTool(t) {
      s.tool = t;
      s.draft = null;
      if (t !== "laser" && t !== "torch") {
        s.pointer = null;
        s.trail = [];
      }
      emit();
    },
    setColor(c) {
      const g = GROUP[s.tool] || "pen";
      s.colors[g] = c;
      emit();
    },
    setSize(i) {
      s.size = i;
      emit();
    },
    /* page না দিলে (বইয়ে) — যেকোনো পাতার সবশেষ আঁকাটা মোছে */
    undo(page) {
      if (page == null) {
        let at = null;
        let best = -1;
        s.pages.forEach((l, p) => {
          const id = l.length ? l[l.length - 1].id || 0 : -1;
          if (l.length && id > best) [at, best] = [p, id];
        });
        if (at == null) return;
        page = at;
      }
      const l = list(page);
      if (l.length) {
        l.pop();
        emit(page);
      }
    },
    // page না দিলে — সব পাতার আঁকা
    clear(page) {
      if (page == null) {
        if ([...s.pages.values()].some((l) => l.length)) {
          s.pages.clear();
          emit();
        }
        return;
      }
      if (list(page).length) {
        s.pages.set(page, []);
        emit(page);
      }
    },
    count(page) {
      if (page == null) return [...s.pages.values()].reduce((n, l) => n + l.length, 0);
      return (s.pages.get(page) || []).length;
    },
    // ── আঁকার স্তরের মাউস/আঙুল — সব বদল store-এর ভেতরেই
    start(page, x, y) {
      const tool = s.tool;
      if (tool === "eraser") {
        s.draft = { page, type: "eraser" };
        erase(page, x, y);
        return;
      }
      const c = colorOf(tool);
      if (tool === "pen" || tool === "hl") s.draft = { page, type: tool, color: c, w: WIDTH[tool][s.size], pts: [[x, y]] };
      else s.draft = { page, type: tool, color: c, w: WIDTH.shape[s.size], x1: x, y1: y, x2: x, y2: y };
      emit(page);
    },
    drag(page, x, y) {
      const tool = s.tool;
      if (tool === "laser" || tool === "torch") {
        const last = s.pointer && s.pointer.page === page ? s.pointer : null;
        const t = Date.now();
        if (tool === "laser" && last) {
          s.seq += 1;
          s.trail = [...s.trail.filter((p) => t - p.t < 700).slice(-40), { x1: last.x, y1: last.y, x2: x, y2: y, t, id: s.seq }];
        }
        const was = s.pointer && s.pointer.page !== page ? [s.pointer.page] : [];
        if (was.length) s.trail = [];
        s.pointer = { page, x, y };
        emit(page, ...was);
        return;
      }
      const d = s.draft;
      if (!d || d.page !== page) return;
      if (d.type === "eraser") {
        erase(page, x, y);
        return;
      }
      if (d.pts) {
        const p = d.pts[d.pts.length - 1];
        if (Math.hypot(p[0] - x, p[1] - y) < 2) return;
        d.pts = [...d.pts, [x, y]];
      } else {
        d.x2 = x;
        d.y2 = y;
      }
      emit(page);
    },
    end(page) {
      const d = s.draft;
      if (!d || d.page !== page) return;
      s.draft = null;
      if (d.type !== "eraser") {
        s.seq += 1;
        const a = { ...d, id: s.seq };
        delete a.page;
        const tiny = a.pts ? false : Math.hypot(a.x2 - a.x1, a.y2 - a.y1) < 8;
        if (!tiny) {
          const l = list(page);
          if (a.type === "spot") s.pages.set(page, [...l.filter((x) => x.type !== "spot"), a]); // ফোকাস একটিই
          else l.push(a);
        }
      }
      emit(page);
    },
    leave(page) {
      if (s.pointer && s.pointer.page === page) {
        s.pointer = null;
        s.trail = [];
        emit(page);
      }
    },
  };
}

export function useInk(ink) {
  useSyncExternalStore(ink.subscribe, () => ink.s.ver);
  return ink.s;
}

/* একটি পাতার স্তরের জন্য — অন্য পাতার বদলে এটি নতুন করে আঁকা হয় না */
export function useInkPage(ink, page) {
  useSyncExternalStore(ink.subscribe, () => `${ink.s.gver}:${ink.s.pver.get(page) || 0}`);
  return ink.s;
}

