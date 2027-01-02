/* Lesson Plan-এ টপিকে ক্লিক → সেদিনের লেকচারের স্লাইড। উস্তাদ/এডমিন/পরিচালক পান উস্তাদের স্লাইড (শেষে টপিক-টিক),
   শিক্ষার্থী পায় তার পড়া ও প্র্যাকটিসের স্লাইড। কোনো সফটওয়্যার লাগে না — অ্যাপের ভেতরেই চলে। */
import { useEffect, useRef, useState } from "react";
import { deckApi, deckPlayApi, settingsApi } from "../api";
import { deckBuffer } from "./deckSource";
import DeckPlayer from "./DeckPlayer.jsx";
import { userIsIdle } from "../activity";
import CoverPanel from "./CoverPanel.jsx";

/* স্লাইডের ভাষা — একই লেকচারে বাংলা ও ইংরেজি থাকলে (যেমন মহিলাদের কোর্স) শেষবার যেটা বাছা হয়েছিল সেটাই খোলে */
const LANG_KEY = "tqa-deck-lang";
const savedLang = () => { try { return localStorage.getItem(LANG_KEY) || ""; } catch { return ""; } };
const LANG_NAME = { bn: "বাংলা", en: "English" };

export default function PlanPlayer({ course, no, part, topicId, student, forStudent, onClose }) {
  const [play, setPlay] = useState(null);
  const [err, setErr] = useState("");
  const [lang, setLang] = useState(savedLang);
  const pickLang = (l) => {
    if (l === play?.deck?.lang) return;
    try { localStorage.setItem(LANG_KEY, l); } catch { /* প্রাইভেট উইন্ডো: শুধু এবারের জন্য */ }
    setPlay(null);
    setLang(l);
  };
  useEffect(() => {
    let live = true;
    (async () => {
      try {
        const d = await deckApi.find(course, no, forStudent, lang);
        const buffer = await deckBuffer(d); // Drive লিংক থাকলে Drive-এর কপি, নইলে অ্যাপের
        let auto = true;
        try { auto = (await settingsApi.get()).flags.auto_cover_panel !== false; } catch { /* ডিফল্ট চালু */ }
        if (live) setPlay({ deck: d, buffer, auto });
      } catch (e) { if (live) setErr(e?.data?.error || e?.message || "Could not open the slides"); }
    })();
    return () => { live = false; };
  }, [course, no, lang]);
  // উস্তাদ/এডমিন স্লাইড চালালে সময় রাখা (এডমিন অনুমোদনের আগে দেখেন) — প্রতি ৩০ সেকেন্ডে ও বন্ধ করলে
  const playRef = useRef({ id: null, t0: 0 });
  const tick = () => { const p = playRef.current; if (p.id) deckPlayApi.playTick(p.id, Math.round((Date.now() - p.t0) / 1000)).catch(() => {}); };
  useEffect(() => {
    if (!play || student) return undefined;
    let live = true;
    deckPlayApi.playStart(course, no, part?.key || "", forStudent).then((r) => { if (live && r?.id) playRef.current = { id: r.id, t0: Date.now() }; }).catch(() => {});
    // ১৫ মিনিট কিছু না ছুঁলে মাঝের ডাকগুলো বাদ (ডেটাবেস যেন ঘুমাতে পারে) — মোট
    // সময় শুরু থেকে গোনা, বন্ধ করার শেষ ডাকে পুরোটাই যায়, তাই কিছু হারায় না
    const iv = setInterval(() => { if (!userIsIdle()) tick(); }, 30000);
    return () => { live = false; clearInterval(iv); tick(); };
  }, [play]); // eslint-disable-line
  const close = () => { if (document.fullscreenElement) document.exitFullscreen(); onClose(); };

  if (!play)
    return (
      <div onClick={err ? close : undefined} style={{ position: "fixed", inset: 0, background: "rgba(5,20,12,.75)", zIndex: 2000, display: "grid", placeItems: "center" }}>
        <div style={{ background: "#fff", borderRadius: 16, padding: "18px 22px", maxWidth: 420, textAlign: "center", color: "#123F28" }}>
          {err ? <>{err}<div style={{ marginTop: 12 }}><button onClick={close} style={{ border: "1px solid #CFE0D5", background: "#fff", borderRadius: 10, padding: "8px 16px", cursor: "pointer" }}>Close</button></div></> : `Opening Lecture ${no}…`}
        </div>
      </div>
    );
  return (
    <DeckPlayer key={play.deck.id} buffer={play.buffer} part={part} autoFinish={play.auto} floating={!student}
      extra={(play.deck.langs || []).length > 1 && (
        <span role="group" aria-label="Slide language" style={{ display: "inline-flex", border: "1px solid rgba(255,255,255,.25)", borderRadius: 999, overflow: "hidden", flexShrink: 0 }}>
          {play.deck.langs.map((l) => (
            <button key={l} onClick={() => pickLang(l)} aria-pressed={l === play.deck.lang}
              style={{ border: "none", padding: "6px 12px", cursor: "pointer", font: "inherit", fontSize: 13.5, fontWeight: 700,
                color: l === play.deck.lang ? "#0d1f16" : "#fff", background: l === play.deck.lang ? "#e9c46a" : "rgba(255,255,255,.08)" }}>
              {LANG_NAME[l] || l}
            </button>
          ))}
        </span>
      )}
      title={`Lecture ${no}${part?.label ? " · " + part.label : ""}${student ? " · My Practice" : ""}`} onClose={close}
      finish={student ? undefined : (back) => <CoverPanel deck={play.deck} preselect={topicId} onBack={back} onDone={close} />} />
  );
}
