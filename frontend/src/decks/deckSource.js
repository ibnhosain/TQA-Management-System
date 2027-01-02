/* স্লাইডের ফাইল কোথা থেকে আসবে — Drive লিংক থাকলে আগে Google Drive-এর কপি (একই ফাইল Drive-এ
   বদলালে অ্যাপে নতুনটা আসে, Deploy লাগে না), না পেলে অ্যাপে রাখা কপি।
   Drive-এর ফাইল আসে নিজের ঠিকানা দিয়ে (/gdrive/<id>, vercel.json) — সরাসরি ডাকলে Google আটকায়। */
import { fetchBinary } from "../api";

export const driveIdOf = (link) => {
  const u = String(link || "");
  if (!/(drive|docs)\.google\.com/.test(u) || /\/folders\//.test(u)) return "";
  const m = u.match(/\/d\/([\w-]{10,})/) || u.match(/[?&]id=([\w-]{10,})/);
  return m ? m[1] : "";
};

export async function deckBuffer(deck) {
  const id = driveIdOf(deck?.link);
  if (id) {
    const ctl = new AbortController();
    const t = setTimeout(() => ctl.abort(), 20000);
    try {
      const r = await fetch(`/gdrive/${id}`, { signal: ctl.signal, cache: "no-store" });
      if (r.ok) {
        const b = await r.arrayBuffer();
        const h = new Uint8Array(b, 0, Math.min(2, b.byteLength));
        if (h[0] === 0x50 && h[1] === 0x4b) return b; // .pptx = zip ("PK")
      }
    } catch { /* Drive না পেলে অ্যাপের কপি */ } finally { clearTimeout(t); }
  }
  return fetchBinary(`/decks/${deck.id}/`);
}
