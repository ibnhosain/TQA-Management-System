/* ═══════════════ ব্যবহারকারী সক্রিয় আছেন কিনা — polling থামানোর জন্য ═══════════════
   কেন: ডেটাবেস (Neon) বিল হয় যত ঘণ্টা জেগে থাকে তার ওপর — ৫ মিনিট কোনো
   ডাক না এলে ঘুমায়। অ্যাপ খোলা রেখে কেউ চলে গেলে মিনিটে মিনিটে খবর আনা
   (নোটিফিকেশন, ক্লাস ইত্যাদি) ডেটাবেসকে সারাদিন জাগিয়ে রাখত।

   নিয়ম (CLAUDE.md-তেও লেখা):
   • ১৫ মিনিট পর্দা না ছুঁলে (pointerdown/keydown/touchstart/scroll/wheel —
     কিছুই না) userIsIdle() সত্য — খোঁজ থামে।
   • অ্যাপ পেছনে থাকলে (document.hidden) খোঁজ চলে না।
   • আবার ছুঁলে বা অ্যাপ সামনে এলে onUserBack()-এর শ্রোতারা সাথে সাথে ডাকা হয়।
   নতুন polling লিখলে canPoll() দিয়ে আটকাতে হবে — সবচেয়ে সহজ পথ
   tqa-management-system.jsx-এর visiblePoll(), যেটা এসব নিজেই করে।

   পুরনো ফোনের কথা ভেবে: শুধু addEventListener আর Date.now() — নতুন কোনো
   ব্রাউজার-সুবিধা নেই। pointerdown না থাকলে (পুরনো Safari) touchstart/mousedown
   কাজটা সারে। */
export const IDLE_MS = 15 * 60 * 1000;

let lastActive = Date.now();
const backListeners = [];

export const pageHidden = () => {
  try {
    return !!document.hidden;
  } catch (e) {
    return false;
  }
};

export const userIsIdle = () => Date.now() - lastActive > IDLE_MS;

// খোঁজ চালানো যাবে কি — পাতা সামনে আর ব্যবহারকারী সক্রিয়
export const canPoll = () => !pageHidden() && !userIsIdle();

// অলস অবস্থা থেকে ফিরলে (ছুঁলে বা অ্যাপ সামনে এলে) ডাকা হবে; থামাতে ফেরত ফাংশন
export const onUserBack = (fn) => {
  backListeners.push(fn);
  return () => {
    const i = backListeners.indexOf(fn);
    if (i >= 0) backListeners.splice(i, 1);
  };
};

const markActive = () => {
  const wasIdle = userIsIdle();
  lastActive = Date.now();
  if (!wasIdle) return;
  backListeners.slice().forEach((fn) => {
    try {
      fn();
    } catch (e) {
      /* একটির ভুলে বাকিরা যেন না আটকায় */
    }
  });
};

if (typeof window !== "undefined") {
  // capture — ভেতরের স্ক্রল-বাক্সের scroll (যা bubble করে না) সহ সব ধরা পড়ে
  ["pointerdown", "mousedown", "keydown", "touchstart", "scroll", "wheel"].forEach((ev) => {
    try {
      window.addEventListener(ev, markActive, { capture: true, passive: true });
    } catch (e) {
      window.addEventListener(ev, markActive, true);
    }
  });
  try {
    document.addEventListener("visibilitychange", () => {
      if (!pageHidden()) markActive();
    });
  } catch (e) {
    /* উপেক্ষা */
  }
}
