/* ✏️ স্লাইডের ওপর আঁকাআঁকি — জুমের annotation-এর মতো (পরিচালকের চাওয়া)।

   টুল: লেজার (মাউসের সাথে আলো, পেছনে মিলিয়ে যাওয়া রেখা), টর্চ (চারপাশ অন্ধকার,
   মাউসের চারদিকে আলো), কলম, হাইলাইটার, বাক্স, গোল দাগ, তীর, ফোকাস (একটি অংশ
   রেখে বাকিটা অন্ধকার), রাবার। প্রতিটি স্লাইডের আঁকা আলাদা থাকে; কোথাও সেভ হয় না।

   ⚠️ একই আঁকা দুই জায়গায় দেখাতে হয় — প্লেয়ারের পর্দা আর ভাসমান পর্দা (যেটি
   জুমে শেয়ার হয়)। তাই আঁকার তথ্য একটি ছোট store-এ (createInk), আর দুটো
   InkLayer সেটাই আঁকে। বিন্দুগুলো স্লাইডের নিজস্ব মাপে (VW চওড়া) রাখা, তাই
   পর্দা যত বড়-ছোটই হোক, দাগ ঠিক জায়গায় বসে।
   ⚠️ মাউস নাড়ালে শুধু এই স্তরটাই নতুন করে আঁকা হয় — পুরো স্লাইড নয়
   (useSyncExternalStore), নইলে লেজার নাড়াতেই স্লাইড আটকে আটকে চলত।
   ⚠️ লেজারের রেখা মিলিয়ে যায় CSS animation-এ, টাইমারে নয় — জুমে থাকার সময়
   মূল জানালা ঢাকা পড়লে ব্রাউজার টাইমার/rAF থামিয়ে দেয়, ভাসমান পর্দা নয়। */
import { useId } from "react";
import { Trash2, Undo2 } from "lucide-react";
import { DRAW, GROUP, INK_COLORS, INK_TOOLS, VW, WIDTH, useInk, useInkPage } from "./ink.js";

/* ─────────── আঁকা ─────────── */
const smooth = (pts) => {
  if (!pts.length) return "";
  if (pts.length < 3) return `M${pts[0][0]} ${pts[0][1]}` + pts.slice(1).map((p) => ` L${p[0]} ${p[1]}`).join("") +
    (pts.length === 1 ? ` l0.01 0` : "");
  let d = `M${pts[0][0]} ${pts[0][1]}`;
  for (let i = 1; i < pts.length - 1; i++) {
    const [x, y] = pts[i];
    const [nx, ny] = pts[i + 1];
    d += ` Q${x} ${y} ${(x + nx) / 2} ${(y + ny) / 2}`;
  }
  const last = pts[pts.length - 1];
  return d + ` L${last[0]} ${last[1]}`;
};

function Shape({ a, vh }) {
  const common = { fill: "none", stroke: a.color, strokeWidth: a.w, strokeLinecap: "round", strokeLinejoin: "round" };
  if (a.type === "pen") return <path d={smooth(a.pts)} {...common} />;
  if (a.type === "hl")
    return <path d={smooth(a.pts)} {...common} strokeLinecap="butt" style={{ opacity: 0.4 }} />;
  const x = Math.min(a.x1, a.x2), y = Math.min(a.y1, a.y2), w = Math.abs(a.x2 - a.x1), h = Math.abs(a.y2 - a.y1);
  if (a.type === "rect") return <rect x={x} y={y} width={w} height={h} rx={a.w * 1.5} {...common} />;
  if (a.type === "ellipse") return <ellipse cx={x + w / 2} cy={y + h / 2} rx={w / 2} ry={h / 2} {...common} />;
  if (a.type === "arrow") {
    const ang = Math.atan2(a.y2 - a.y1, a.x2 - a.x1);
    const len = Math.hypot(a.x2 - a.x1, a.y2 - a.y1);
    const head = Math.min(len * 0.45, a.w * 4 + 18);
    const p = (o) => [a.x2 - head * Math.cos(ang + o), a.y2 - head * Math.sin(ang + o)];
    const [l1, l2] = [p(0.45), p(-0.45)];
    return (
      <g>
        <line x1={a.x1} y1={a.y1} x2={a.x2 - Math.cos(ang) * head * 0.6} y2={a.y2 - Math.sin(ang) * head * 0.6} {...common} />
        <polygon points={`${a.x2},${a.y2} ${l1[0]},${l1[1]} ${l2[0]},${l2[1]}`} fill={a.color} stroke={a.color}
          strokeWidth={a.w * 0.6} strokeLinejoin="round" />
      </g>
    );
  }
  if (a.type === "spot")
    return (
      <path fillRule="evenodd" fill="rgba(0,0,0,0.66)"
        d={`M0 0 H${VW} V${vh} H0 Z M${x} ${y} H${x + w} V${y + h} H${x} Z`} />
    );
  return null;
}

/* একটি স্লাইডের ওপরের আঁকার স্তর। প্লেয়ার ও ভাসমান পর্দা — দুটোতেই একই ink। */
export function InkLayer({ ink, page, ratio }) {
  const s = useInkPage(ink, page);
  const uid = useId().replace(/[^a-zA-Z0-9_-]/g, "");
  const vh = Math.round(VW * ratio);
  const tool = s.tool;
  const active = tool !== "off";
  const drawing = DRAW.has(tool);
  const mine = s.pages.get(page) || [];
  const draft = s.draft && s.draft.page === page ? s.draft : null;
  const ptr = s.pointer && s.pointer.page === page ? s.pointer : null;

  const at = (e) => {
    const r = e.currentTarget.getBoundingClientRect();
    return [
      Math.round(((e.clientX - r.left) / Math.max(1, r.width)) * VW * 10) / 10,
      Math.round(((e.clientY - r.top) / Math.max(1, r.height)) * vh * 10) / 10,
    ];
  };
  const down = (e) => {
    if (!drawing || (e.button !== undefined && e.button !== 0)) return;
    e.preventDefault();
    e.stopPropagation();
    try {
      e.currentTarget.setPointerCapture(e.pointerId);
    } catch {
      /* পুরনো ব্রাউজার */
    }
    ink.start(page, ...at(e));
  };
  const move = (e) => ink.drag(page, ...at(e));
  const up = () => ink.end(page);
  const leave = () => ink.leave(page);

  const laserColor = ink.color("laser");
  const lr = WIDTH.laser[s.size];
  const torchR = WIDTH.torch[s.size];
  return (
    <svg
      viewBox={`0 0 ${VW} ${vh}`}
      preserveAspectRatio="none"
      onPointerDown={down}
      onPointerMove={active ? move : undefined}
      onPointerUp={up}
      onPointerCancel={up}
      onPointerLeave={leave}
      onClick={(e) => drawing && e.stopPropagation()}
      style={{
        position: "absolute", inset: 0, width: "100%", height: "100%", overflow: "hidden", zIndex: 2,
        pointerEvents: active ? "auto" : "none", touchAction: drawing ? "none" : "auto",
        cursor: tool === "laser" || tool === "torch" ? "none" : tool === "eraser" ? "cell" : drawing ? "crosshair" : "default",
      }}
    >
      {/* ফোকাসের অন্ধকার আগে — দাগগুলো তার ওপরে, যাতে অন্ধকারেও চিহ্ন দেখা যায় */}
      {mine.map((a, i) => a.type === "spot" && <Shape key={`s${i}`} a={a} vh={vh} />)}
      {mine.map((a, i) => a.type !== "spot" && <Shape key={i} a={a} vh={vh} />)}
      {draft && draft.type !== "eraser" && <Shape a={draft} vh={vh} />}
      {tool === "torch" && ptr && (
        <>
          <defs>
            <radialGradient id={`g${uid}`} cx={ptr.x} cy={ptr.y} r={torchR} gradientUnits="userSpaceOnUse">
              <stop offset="0.72" stopColor="black" />
              <stop offset="1" stopColor="white" />
            </radialGradient>
            <mask id={`m${uid}`}>
              <rect width={VW} height={vh} fill={`url(#g${uid})`} />
            </mask>
          </defs>
          <rect width={VW} height={vh} fill="rgba(0,0,0,0.72)" mask={`url(#m${uid})`} />
        </>
      )}
      {tool === "laser" && ptr && (
        <g style={{ pointerEvents: "none" }}>
          {s.trail.map((p) => (
            <line key={p.id} className="ink-trail" x1={p.x1} y1={p.y1} x2={p.x2} y2={p.y2}
              stroke={laserColor} strokeWidth={lr * 0.9} strokeLinecap="round" />
          ))}
          <circle cx={ptr.x} cy={ptr.y} r={lr * 2.6} fill={laserColor} opacity="0.18" />
          <circle cx={ptr.x} cy={ptr.y} r={lr * 1.6} fill={laserColor} opacity="0.4" />
          <circle cx={ptr.x} cy={ptr.y} r={lr} fill={laserColor} />
          <circle cx={ptr.x} cy={ptr.y} r={lr * 0.45} fill="#fff" opacity="0.85" />
        </g>
      )}
    </svg>
  );
}

/* প্লেয়ারের ওপরের সারির নিচে টুলের সারি।
   বইয়ে: noun="page", page=null — Undo যেকোনো পাতার সবশেষ আঁকা, Clear পুরো বইয়ের;
   offTip — "Click" টুলের ব্যাখ্যা (বইয়ে ক্লিকে পাতা বদলায় না, স্ক্রল হয়)। */
export function InkToolbar({ ink, page, onClose, noun = "slide", offTip }) {
  const s = useInk(ink);
  const tool = s.tool;
  const hasColor = !!GROUP[tool];
  const cur = ink.color(tool);
  const n = ink.count(page);
  const b = (on) => ({
    display: "inline-flex", alignItems: "center", gap: 6, padding: "6px 11px", borderRadius: 999, cursor: "pointer",
    font: "inherit", fontSize: 13.5, fontWeight: 600, color: on ? "#0d1f16" : "#fff",
    background: on ? "#facc15" : "rgba(255,255,255,.1)", border: `1px solid ${on ? "#facc15" : "rgba(255,255,255,.22)"}`,
  });
  const sep = <span className="ink-sep" style={{ width: 1, alignSelf: "stretch", margin: "6px 2px", background: "rgba(255,255,255,.18)" }} />;
  return (
    <div className="dk-bar ink-bar" role="toolbar" aria-label={`Draw on the ${noun}`}
      style={{ display: "flex", alignItems: "center", gap: 6, padding: "7px 12px", color: "#fff",
        background: "rgba(0,0,0,.28)", borderTop: "1px solid rgba(255,255,255,.1)" }}>
      {INK_TOOLS.map((t) => {
        const I = t.icon;
        const tip = t.id === "off" && offTip ? offTip : t.tip.replace(/slide/g, noun);
        return (
          <button key={t.id} title={`${tip}  (${t.key})`} aria-label={t.label} aria-pressed={tool === t.id}
            onClick={() => ink.setTool(t.id)} className="ink-t" style={b(tool === t.id)}>
            <I size={16} strokeWidth={2.3} aria-hidden="true" /> <span className="ink-l">{t.label}</span>
          </button>
        );
      })}
      {sep}
      {INK_COLORS.map((c) => (
        <button key={c} title={hasColor ? "Colour" : "Choose a pen, marker, shape or laser to pick its colour"} aria-label={`Colour ${c}`}
          disabled={!hasColor} onClick={() => ink.setColor(c)} className="ink-c"
          style={{ width: 24, height: 24, borderRadius: "50%", background: c, cursor: hasColor ? "pointer" : "default", padding: 0,
            opacity: hasColor ? 1 : 0.35, border: hasColor && cur === c ? "3px solid #fff" : "2px solid rgba(255,255,255,.35)",
            boxShadow: hasColor && cur === c ? "0 0 0 2px #facc15" : "none" }} />
      ))}
      {sep}
      {[0, 1, 2].map((i) => (
        <button key={i} title={["Thin", "Medium", "Thick"][i]} aria-label={["Thin", "Medium", "Thick"][i]} aria-pressed={s.size === i}
          onClick={() => ink.setSize(i)} className="ink-s" style={{ ...b(s.size === i), width: 34, height: 32, padding: 0, justifyContent: "center" }}>
          <span style={{ width: [5, 9, 14][i], height: [5, 9, 14][i], borderRadius: "50%", background: s.size === i ? "#0d1f16" : "#fff" }} />
        </button>
      ))}
      {sep}
      <button title="Undo the last drawing  (Ctrl+Z)" aria-label="Undo" disabled={!n} onClick={() => ink.undo(page)} className="ink-a" style={{ ...b(false), opacity: n ? 1 : 0.45 }}>
        <Undo2 size={16} strokeWidth={2.3} aria-hidden="true" /> <span className="ink-l">Undo</span>
      </button>
      <button title={page == null ? `Clear every drawing in this book` : `Clear this ${noun}'s drawings`} aria-label="Clear" disabled={!n} onClick={() => ink.clear(page)} className="ink-a" style={{ ...b(false), opacity: n ? 1 : 0.45 }}>
        <Trash2 size={16} strokeWidth={2.3} aria-hidden="true" /> <span className="ink-l">Clear</span>
      </button>
      <button title={`Hide the drawing tools — drawings stay on the ${noun}`} onClick={onClose} className="ink-a" style={b(false)}>Done</button>
    </div>
  );
}
