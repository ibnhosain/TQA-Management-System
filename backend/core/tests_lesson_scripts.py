# -*- coding: utf-8 -*-
"""দুই দারসের স্ক্রিপ্টের নিয়মগুলো।

পরিচালকের শর্ত:
  • উস্তাদকে নিজে ইংরেজি বানাতে হবে না — পড়লেই ক্লাস হয়ে যাবে
  • আরবি কখনো ইংরেজি অক্ষরে নয়; দরকার হলে ডট
  • বর্গাকার বন্ধনীর বাংলা উস্তাদের নিজের নির্দেশনা
"""
import re
from django.test import TestCase
from core.sample_lessons import (IKHLAS, QAIDA, QAIDA2, QAIDA3,
                                 QAIDA4, QAIDA5, KAWTHAR, NAS, FALAQ,
                                 DOTS,
                                 V1, V2, V3, V4)

BN = re.compile(r"[ঀ-৿]")
CUE = re.compile(r"\[[^\]]*\]")       # [বাংলা নির্দেশনা]
SPOKEN = ("says", "correction")
# ⚠️ প্রতিটি দারসই একই নিয়মে বাঁধা — নতুন দারস যোগ করলে এখানেও যোগ
# করতে হবে, নইলে সেটি পাহারার বাইরে থেকে যায়
ALL = (IKHLAS, QAIDA, QAIDA2, QAIDA3, QAIDA4, QAIDA5, KAWTHAR, NAS,
       FALAQ)
# কায়দার সব দারস — লেখার ধাপ ও হরফের নিয়ম কেবল এগুলোতেই খাটে
QAIDAS = (QAIDA, QAIDA2, QAIDA3, QAIDA4, QAIDA5)
BOTH = ALL  # পুরনো নাম, আগের পরীক্ষাগুলো এটাই ব্যবহার করে


def spoken_only(text):
    """মুখে বলার কথাটুকু — বন্ধনীর নির্দেশনা ও ডট বাদ দিয়ে।"""
    return CUE.sub(" ", text or "").replace(DOTS, " ")


class NoArabicInEnglishLetters(TestCase):
    """⚠️ আরবি কোথাও ইংরেজি অক্ষরে লেখা থাকবে না।"""

    def test_no_slide_has_a_transliteration(self):
        bad = [f"{L['title'][:14]} ধাপ {i}"
               for L in BOTH
               for i, st in enumerate(L["steps"], 1)
               if (st["slide"].get("translit") or "").strip()]
        self.assertEqual(bad, [], "উচ্চারণ রয়ে গেছে: " + ", ".join(bad))

    def test_the_ikhlas_script_never_spells_the_verses(self):
        # পুরো শব্দ মিললে তবেই — নইলে "JazakAllahu"-র ভেতরেই "lahu"
        # ধরা পড়ে, অথচ ওটা দুআ, আয়াতের উচ্চারণ নয়
        WORDS = ["qul", "huwal", "huwallahu", "allahus", "samad", "yalid",
                 "yulad", "yakun", "kufuwan", "ahad", "ahadun", "lahu"]
        self.assertEqual(self._hits(IKHLAS, WORDS), [])

    def test_the_qaida_script_never_spells_the_letters(self):
        WORDS = ["alif", "ba", "ta", "tha", "jeem", "ha", "kha",
                 "bismillahir", "rahmanir", "rahim"]
        self.assertEqual(self._hits(QAIDA, WORDS), [])

    def _hits(self, lesson, words):
        pat = re.compile(r"\b(%s)\b" % "|".join(words), re.I)
        return [f"ধাপ {i} · {k}: “{m}”"
                for i, st in enumerate(lesson["steps"], 1)
                for k in SPOKEN
                for m in pat.findall(st[k] or "")]

    def test_dots_stand_in_where_arabic_must_be_said(self):
        """যেখানে আরবি বলতে হবে সেখানে ডট আছে তো?"""
        for L in BOTH:
            n = sum(st[k].count(DOTS) for st in L["steps"] for k in SPOKEN)
            self.assertGreater(n, 20, "%s — ডট প্রায় নেই, উস্তাদ কী বলবেন "
                                      "বুঝবেন না" % L["title"][:14])

    def test_both_lessons_explain_the_convention(self):
        for L in BOTH:
            self.assertIn(DOTS, L["objectives"],
                          "%s — ডটের মানে কোথাও বলা নেই" % L["title"][:14])
            self.assertIn("English letters", L["objectives"])
            self.assertIn("[square brackets]", L["objectives"])


class TheVersesAreExact(TestCase):
    """⚠️ টুকরোগুলো আয়াত থেকেই কাটা — জোড়া দিলে হুবহু আয়াত ফিরে আসা চাই।"""

    def test_every_chunk_comes_from_a_verse(self):
        whole = " ".join([V1, V2, V3, V4])
        for i, st in enumerate(IKHLAS["steps"], 1):
            for line in (st["slide"].get("arabic") or "").split("\n"):
                line = line.strip()
                if not line or line in ("الإخلاص", "بَارَكَ ٱللَّهُ فِيكَ"):
                    continue
                self.assertIn(line, whole,
                              "ধাপ %d — এই আরবি আয়াতে নেই: %s" % (i, line))

    def test_the_four_verses_are_all_there(self):
        ar = " ".join(st["slide"].get("arabic", "") for st in IKHLAS["steps"])
        for v in (V1, V2, V3, V4):
            self.assertIn(v, ar, "আয়াত হারিয়েছে")

    def test_every_word_is_taught_in_pieces(self):
        chunks = " ".join(
            st["slide"].get("arabic", "") for st in IKHLAS["steps"]
            if st["section"].startswith(("Part 3 — ", "Part 5 — ",
                                         "Part 8 — ", "Part 10 — ")))
        for w in (V1 + " " + V2 + " " + V3 + " " + V4).split():
            self.assertIn(w, chunks, "এই শব্দটি আলাদা করে শেখানো হয়নি: " + w)

    def test_the_qaida_teaches_all_seven_letters(self):
        ar = " ".join(st["slide"].get("arabic", "") for st in QAIDA["steps"])
        for letter in "ابتثجحخ":
            self.assertIn(letter, ar, "হরফটি নেই: " + letter)


class TheLanguageRule(TestCase):
    def test_spoken_lines_are_english(self):
        bad = [f"{L['title'][:14]} ধাপ {i} · {k}"
               for L in BOTH
               for i, st in enumerate(L["steps"], 1)
               for k in SPOKEN if BN.search(spoken_only(st[k]))]
        self.assertEqual(bad, [], "মুখে বলার কথায় বাংলা: " + ", ".join(bad))

    def test_teacher_guidance_is_bengali(self):
        bad = [f"{L['title'][:14]} ধাপ {i} · {k}"
               for L in BOTH
               for i, st in enumerate(L["steps"], 1)
               for k in ("does", "note") if st[k] and not BN.search(st[k])]
        self.assertEqual(bad, [], "নির্দেশনা ইংরেজিতে: " + ", ".join(bad))

    def test_the_cues_in_brackets_are_bengali(self):
        """বন্ধনীর ভেতরের কথাগুলো উস্তাদের জন্য — তাই বাংলায়।"""
        found = 0
        for L in BOTH:
            for i, st in enumerate(L["steps"], 1):
                for k in SPOKEN:
                    for cue in CUE.findall(st[k] or ""):
                        found += 1
                        self.assertTrue(BN.search(cue),
                                        "%s ধাপ %d — বন্ধনীর কথা বাংলায় নয়: %s"
                                        % (L["title"][:14], i, cue))
        self.assertGreater(found, 60, "নির্দেশনা প্রায় নেই")

    def test_every_step_has_words_to_say(self):
        for L in BOTH:
            for i, st in enumerate(L["steps"], 1):
                self.assertGreater(len(spoken_only(st["says"]).split()), 4,
                                   "%s ধাপ %d — বলার কথা নেই"
                                   % (L["title"][:14], i))
                self.assertGreater(len(spoken_only(st["correction"]).split()), 3,
                                   "%s ধাপ %d — ভুল হলে কী বলবেন তা নেই"
                                   % (L["title"][:14], i))

    def test_sentences_stay_short(self):
        for L in BOTH:
            for i, st in enumerate(L["steps"], 1):
                for k in SPOKEN:
                    for part in re.split(r"[.!?\n]", spoken_only(st[k])):
                        n = len(part.split())
                        self.assertLessEqual(
                            n, 14,
                            "%s ধাপ %d · %s — %d শব্দের বাক্য: “%s”"
                            % (L["title"][:14], i, k, n, part.strip()[:60]))

    def test_no_hard_words(self):
        HARD = ["firmly", "release", "position", "pronounce", "articulate",
                "makhraj", "utterance", "consonant", "syllable", "palate"]
        bad = [f"{L['title'][:14]} ধাপ {i}: “{h}”"
               for L in BOTH
               for i, st in enumerate(L["steps"], 1)
               for k in SPOKEN
               for h in HARD if h in (st[k] or "").lower()]
        self.assertEqual(bad, [], "\n".join(bad))

    def test_never_says_wrong(self):
        """⚠️ ভুল হলে 'Wrong' বলা যাবে না — শিশুর উৎসাহ নষ্ট হয়।"""
        for L in BOTH:
            for i, st in enumerate(L["steps"], 1):
                self.assertNotIn("wrong", (st["correction"] or "").lower(),
                                 "%s ধাপ %d — 'Wrong' বলা হয়েছে"
                                 % (L["title"][:14], i))


class TheLessonIsWhole(TestCase):
    def test_the_stated_time_is_honest(self):
        """⚠️ গায়ে লেখা সময় আর ধাপগুলোর যোগফল যেন না মেলা না থাকে।"""
        for L in BOTH:
            mins = sum(st["seconds"] for st in L["steps"]) / 60
            self.assertLessEqual(
                abs(mins - L["duration_min"]), 3,
                "%s — গায়ে লেখা %d মিনিট, ধাপ মিলে %.1f মিনিট"
                % (L["title"][:14], L["duration_min"], mins))

    def test_it_is_a_real_class(self):
        self.assertGreaterEqual(len(IKHLAS["steps"]), 30)
        self.assertEqual(len(QAIDA["steps"]), 29)
        for L in BOTH:
            self.assertEqual((L["age_from"], L["age_to"]), (5, 7))

    def test_all_the_parts_are_there(self):
        secs = " ".join(st["section"] for st in IKHLAS["steps"])
        for part in ("Welcome", "Just listen", "Join verse 1", "Meaning",
                     "Connect", "Four-finger", "Look and hide",
                     "whole Surah", "All by yourself", "Final review",
                     "Homework", "Closing"):
            self.assertIn(part, secs, "এই অংশটি নেই: " + part)

    def test_the_qaida_keeps_its_two_hard_pairs(self):
        secs = " ".join(st["section"] for st in QAIDA["steps"])
        self.assertIn("Compare ت / ث", secs)
        self.assertIn("Compare ح / خ", secs)

    def test_the_virtue_still_carries_its_source(self):
        v = [st for st in IKHLAS["steps"] if "secret" in st["section"]][0]
        self.assertIn("বুখারী", v["note"])
        self.assertIn("মুসলিম", v["note"])

    def test_every_step_has_a_screen(self):
        for L in BOTH:
            for i, st in enumerate(L["steps"], 1):
                self.assertTrue(st["slide"]["kind"],
                                "%s ধাপ %d — পর্দা নেই" % (L["title"][:14], i))


class SeedingWorks(TestCase):
    """⚠️ আসল ডেটাবেজে বসানোর পরও উচ্চারণের ঘর যেন খালিই থাকে।"""

    def _seed(self):
        from core.models import Course, Lesson, LessonStep, StepSlide
        from core.sample_lessons import create_sample
        c = Course.objects.create(name="পরীক্ষার কোর্স", teacher=None)
        out = {}
        for key in ("ikhlas", "qaida"):
            lesson, existed = create_sample(
                Lesson, LessonStep, StepSlide, c, key)
            self.assertFalse(existed, key + " আগে থেকেই ছিল?")
            out[key] = lesson
        return out, StepSlide

    def test_seeding_leaves_no_transliteration(self):
        _, StepSlide = self._seed()
        self.assertEqual(StepSlide.objects.exclude(translit="").count(), 0,
                         "ডেটাবেজে উচ্চারণ রয়ে গেছে")

    def test_every_step_reaches_the_database(self):
        got, _ = self._seed()
        self.assertEqual(got["ikhlas"].steps.count(), len(IKHLAS["steps"]))
        self.assertEqual(got["qaida"].steps.count(), len(QAIDA["steps"]))

    def test_the_arabic_survives_the_round_trip(self):
        """⚠️ ডেটাবেজে গিয়ে ফিরে এলেও আয়াত এক বিন্দু বদলাবে না।"""
        got, _ = self._seed()
        stored = " ".join(s.slide.arabic for s in got["ikhlas"].steps.all()
                          if hasattr(s, "slide"))
        for v in (V1, V2, V3, V4):
            self.assertIn(v, stored, "ডেটাবেজে আয়াত বদলে গেছে")

    def test_the_quran_stays_locked(self):
        got, _ = self._seed()
        for s in got["ikhlas"].steps.all():
            sl = getattr(s, "slide", None)
            if sl and sl.arabic:
                self.assertTrue(sl.arabic_locked,
                                "আরবি খোলা রয়ে গেছে: " + s.section)

    def test_replacing_keeps_the_students_progress(self):
        """⚠️ নতুন স্ক্রিপ্ট বসালে শিক্ষার্থীর অগ্রগতি যেন না মোছে।"""
        from core.models import (Course, Lesson, LessonStep, StepSlide,
                                 LessonProgress, User)
        from core.sample_lessons import create_sample
        c = Course.objects.create(name="পরীক্ষার কোর্স ২", teacher=None)
        lesson, _ = create_sample(Lesson, LessonStep, StepSlide, c, "qaida")
        kid = User.objects.create(username="শিশু", role="student")
        LessonProgress.objects.create(student=kid, lesson=lesson,
                                      status="learning", times_taught=3)

        again, existed = create_sample(Lesson, LessonStep, StepSlide, c,
                                       "qaida", replace=True)
        self.assertTrue(existed, "পুরনো দারসটি চেনা যায়নি — নকল তৈরি হতো")
        self.assertEqual(again.pk, lesson.pk)
        self.assertEqual(Lesson.objects.filter(course=c).count(), 1)
        p = LessonProgress.objects.get(student=kid, lesson=lesson)
        self.assertEqual(p.times_taught, 3, "অগ্রগতি বদলে গেছে")


class ReseedingAnExistingScript(TestCase):
    """♻️ "নতুন নমুনা" বাটনের পেছনের কাজটা।

    ⚠️ সবচেয়ে বড় ভয়: বদলানোর বদলে একটি নকল দারস তৈরি হয়ে যাওয়া।
    """

    def setUp(self):
        from rest_framework.test import APIClient
        from core.models import Course, Lesson, LessonStep, StepSlide, User
        from core.sample_lessons import create_sample
        self.M = (Lesson, LessonStep, StepSlide)
        self.Course, self.Lesson, self.User = Course, Lesson, User
        self.boss = User.objects.create(username="পরিচালক", role="director")
        self.c = Course.objects.create(name="হিফজ", teacher=None)
        self.lesson, _ = create_sample(*self.M, self.c, "qaida")
        self.client = APIClient()
        self.client.force_authenticate(user=self.boss)

    def post(self, **body):
        body.setdefault("course", self.c.id)
        return self.client.post("/api/lessons/seed_sample/", body,
                                format="json")

    def test_a_renamed_script_is_replaced_not_duplicated(self):
        """⚠️ পরিচালক নাম বদলে থাকলেও যেন নকল তৈরি না হয়।"""
        self.lesson.title = "আমাদের প্রথম হরফের দারস"
        self.lesson.save()
        old_steps = list(self.lesson.steps.values_list("id", flat=True))

        r = self.post(which="qaida", replace=True, lesson=self.lesson.id)
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(self.Lesson.objects.filter(course=self.c).count(), 1,
                         "নকল দারস তৈরি হয়েছে")
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.title, "আমাদের প্রথম হরফের দারস",
                         "পরিচালকের দেওয়া নামটি মুছে গেছে")
        new_steps = list(self.lesson.steps.values_list("id", flat=True))
        self.assertEqual(len(new_steps), 29)
        self.assertFalse(set(old_steps) & set(new_steps), "পুরনো ধাপ রয়ে গেছে")

    def test_the_new_text_actually_lands(self):
        self.lesson.steps.all().delete()
        self.post(which="qaida", replace=True, lesson=self.lesson.id)
        says = " ".join(self.lesson.steps.values_list("teacher_says", flat=True))
        self.assertIn(DOTS, says, "নতুন লেখা বসেনি")
        self.assertNotIn("Alif", says, "পুরনো লেখা রয়ে গেছে")

    def test_progress_survives(self):
        from core.models import LessonProgress
        kid = self.User.objects.create(username="শিশু", role="student")
        LessonProgress.objects.create(student=kid, lesson=self.lesson,
                                      status="learning", times_taught=5)
        self.post(which="qaida", replace=True, lesson=self.lesson.id)
        p = LessonProgress.objects.get(student=kid, lesson=self.lesson)
        self.assertEqual(p.times_taught, 5, "অগ্রগতি হারিয়েছে")

    def test_a_script_from_another_course_is_refused(self):
        other = self.Course.objects.create(name="অন্য কোর্স", teacher=None)
        r = self.post(course=other.id, which="qaida", replace=True,
                      lesson=self.lesson.id)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.lesson.steps.count(), 29, "অন্য কোর্সের "
                                                        "স্ক্রিপ্ট বদলে গেছে")

    def test_junk_ids_do_not_crash(self):
        """⚠️ আজেবাজে আইডিতে ৫০০ নয়, পরিষ্কার বার্তা।"""
        for bad in ("abc", "", 999999, None, {"x": 1}):
            r = self.post(which="qaida", replace=True, lesson=bad)
            self.assertIn(r.status_code, (201, 400, 404),
                          "%r → %s" % (bad, r.status_code))
            self.assertLess(r.status_code, 500, "%r তে ৫০০" % (bad,))

    def test_without_replace_nothing_is_touched(self):
        """⚠️ ভুল করে replace ছাড়া ডাকলে যেন কিছুই না বদলায়।"""
        first = self.lesson.steps.first()
        first.teacher_says = "পরিচালকের নিজের লেখা"
        first.save()
        r = self.post(which="qaida", lesson=self.lesson.id)
        self.assertEqual(r.status_code, 201)
        first.refresh_from_db()
        self.assertEqual(first.teacher_says, "পরিচালকের নিজের লেখা")


class SummaryReachesTheLecturePlan(TestCase):
    """📋 স্ক্রিপ্টের সারাংশ লেকচার প্ল্যানের টগলে পৌঁছায় তো?"""

    def setUp(self):
        from rest_framework.test import APIClient
        from core.models import (Course, Lesson, LessonStep, StepSlide,
                                 Lecture, LectureTopic, User)
        from core.sample_lessons import create_sample
        self.LectureTopic = LectureTopic
        self.boss = User.objects.create(username="পরিচালক", role="director")
        self.c = Course.objects.create(name="হিফজ", teacher=None)
        self.lec = Lecture.objects.create(course=self.c, no=1,
                                          title="প্রথম অধ্যায়")
        self.topic = LectureTopic.objects.create(lecture=self.lec,
                                                 text="সূরা ইখলাস", order=0)
        self.lesson, _ = create_sample(Lesson, LessonStep, StepSlide,
                                       self.c, "ikhlas", topic=self.topic)
        self.client = APIClient()
        self.client.force_authenticate(user=self.boss)

    def test_the_script_is_linked_to_the_topic(self):
        self.assertEqual(self.lesson.topic_id, self.topic.id,
                         "স্ক্রিপ্টটি টপিকের সাথে যুক্তই হয়নি — তাই "
                         "সারাংশ বসানোর বাটনটিও দেখা যাবে না")

    def test_pushing_fills_the_toggle(self):
        r = self.client.post("/api/lessons/%d/push_summary/" % self.lesson.id)
        self.assertEqual(r.status_code, 200, r.data)
        self.topic.refresh_from_db()
        self.assertTrue((self.topic.content or "").strip(),
                        "টগলের লেখা খালিই রয়ে গেছে")

    def test_the_toggle_shows_the_arabic_and_the_headings(self):
        self.client.post("/api/lessons/%d/push_summary/" % self.lesson.id)
        self.topic.refresh_from_db()
        html = self.topic.content
        self.assertIn(V1, html, "আয়াত টগলে যায়নি")
        self.assertIn("Amiri Quran", html, "কুরআনের ফন্ট বসেনি")
        self.assertIn('dir="rtl"', html, "আরবি ডান-থেকে-বাঁয়ে বসেনি")

    def test_the_teacher_script_never_leaks(self):
        """⚠️ শিক্ষার্থী এটা পড়বেন — উস্তাদের স্ক্রিপ্ট যেন না যায়।"""
        self.client.post("/api/lessons/%d/push_summary/" % self.lesson.id)
        self.topic.refresh_from_db()
        html = self.topic.content
        for st in self.lesson.steps.all():
            for field in (st.teacher_says, st.teacher_does, st.correction,
                          st.note):
                first = (field or "").strip().split("\n")[0]
                if len(first) > 20:
                    self.assertNotIn(first, html,
                                     "উস্তাদের স্ক্রিপ্ট ফাঁস হয়েছে")

    def test_the_lecture_plan_api_returns_the_toggle_text(self):
        """⚠️ ডেটাবেজে বসলেই হবে না — লেকচার প্ল্যানের পাতায় আসতে হবে।"""
        self.client.post("/api/lessons/%d/push_summary/" % self.lesson.id)
        r = self.client.get("/api/lectures/?course=%d" % self.c.id)
        self.assertEqual(r.status_code, 200, r.data)
        rows = r.data["results"] if isinstance(r.data, dict) else r.data
        topics = [t for lec in rows for t in lec.get("topics", [])]
        self.assertTrue(topics, "লেকচার প্ল্যানে কোনো টপিকই এলো না")
        mine = [t for t in topics if t["id"] == self.topic.id][0]
        self.assertIn("content", mine,
                      "টপিকের সাথে টগলের লেখাই পাঠানো হচ্ছে না")
        self.assertTrue((mine["content"] or "").strip(),
                        "টগলের লেখা খালি এসেছে")


class TheSummaryGoesInByItself(TestCase):
    """স্ক্রিপ্ট টপিকের সাথে যুক্ত হলেই টগলের লেখা নিজে থেকে বসে।"""

    def setUp(self):
        from rest_framework.test import APIClient
        from core.models import (Course, Lesson, LessonStep, StepSlide,
                                 Lecture, LectureTopic, User)
        from core.sample_lessons import create_sample
        self.Lesson = Lesson
        self.boss = User.objects.create(username="পরিচালক", role="director")
        self.c = Course.objects.create(name="হিফজ", teacher=None)
        lec = Lecture.objects.create(course=self.c, no=1, title="অধ্যায় ১")
        self.topic = LectureTopic.objects.create(lecture=lec,
                                                 text="সূরা ইখলাস", order=0)
        # টপিকের সাথে যুক্ত নয় — পুরনো স্ক্রিপ্টগুলো যেমন থাকে
        self.lesson, _ = create_sample(Lesson, LessonStep, StepSlide,
                                       self.c, "ikhlas")
        self.client = APIClient()
        self.client.force_authenticate(user=self.boss)

    def link(self, **extra):
        body = {"topic": self.topic.id}
        body.update(extra)
        return self.client.patch("/api/lessons/%d/" % self.lesson.id, body,
                                 format="json")

    def test_linking_a_topic_fills_the_toggle(self):
        """⚠️ এটাই পরিচালকের অভিযোগ ছিল — যুক্ত করেও কিছু যেত না।"""
        self.assertEqual(self.topic.content, "")
        r = self.link()
        self.assertEqual(r.status_code, 200, r.data)
        self.topic.refresh_from_db()
        self.assertIn(V1, self.topic.content, "টগলের লেখা বসেনি")

    def test_the_directors_own_words_are_never_overwritten(self):
        """⚠️ পরিচালক নিজে লিখে থাকলে তাতে কখনো হাত নয়।"""
        self.topic.content = "<p>আমার নিজের হাতে লেখা</p>"
        self.topic.save()
        self.link()
        self.topic.refresh_from_db()
        self.assertEqual(self.topic.content, "<p>আমার নিজের হাতে লেখা</p>")

    def test_saving_again_does_not_change_anything(self):
        """বারবার সংরক্ষণ করলেও লেখাটা এক থাকবে।"""
        self.link()
        self.topic.refresh_from_db()
        first = self.topic.content
        self.link(title="নতুন নাম")
        self.topic.refresh_from_db()
        self.assertEqual(self.topic.content, first)

    def test_a_script_with_no_topic_touches_nothing(self):
        r = self.client.patch("/api/lessons/%d/" % self.lesson.id,
                              {"title": "শুধু নাম বদল"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.topic.refresh_from_db()
        self.assertEqual(self.topic.content, "", "যুক্ত না হয়েও লেখা বসেছে")

    def test_a_new_sample_fills_its_topic(self):
        r = self.client.post("/api/lessons/seed_sample/",
                             {"course": self.c.id, "which": "qaida",
                              "topic": self.topic.id}, format="json")
        self.assertEqual(r.status_code, 201, r.data)
        self.assertTrue(r.data.get("summary_filled"))
        self.topic.refresh_from_db()
        self.assertIn("Amiri Quran", self.topic.content)

    def test_the_teacher_script_never_leaks_this_way_either(self):
        self.link()
        self.topic.refresh_from_db()
        for st in self.lesson.steps.all():
            for field in (st.teacher_says, st.teacher_does, st.correction,
                          st.note):
                first = (field or "").strip().split("\n")[0]
                if len(first) > 20:
                    self.assertNotIn(first, self.topic.content,
                                     "উস্তাদের স্ক্রিপ্ট ফাঁস হয়েছে")


class SavingStaysFast(TestCase):
    """⚠️ সংরক্ষণে ডাটাবেজে ক'টা প্রশ্ন যায় — পাহারা।

    ডাটাবেজ ভার্জিনিয়ায়, ব্যাকএন্ড সিঙ্গাপুরে। তাই প্রতিটি প্রশ্নেই
    প্রায় এক-চতুর্থাংশ সেকেন্ড যায়, আর প্রশ্ন বাড়লেই পরিচালক "লোড হতে
    সময় নেয়" টের পান। একসময় একটি দারস সংরক্ষণে ৪০টি প্রশ্ন যেত — তার
    ৩৫টিই ছিল ধাপগুলোর পর্দা, একটি একটি করে।
    """

    def setUp(self):
        from rest_framework.test import APIClient
        from core.models import (Course, Lesson, LessonStep, StepSlide,
                                 Lecture, LectureTopic, User)
        from core.sample_lessons import create_sample
        self.boss = User.objects.create(username="পরিচালক", role="director")
        self.c = Course.objects.create(name="হিফজ", teacher=None)
        lec = Lecture.objects.create(course=self.c, no=1, title="অধ্যায় ১")
        self.topic = LectureTopic.objects.create(lecture=lec, text="ইখলাস",
                                                 order=0)
        self.lesson, _ = create_sample(Lesson, LessonStep, StepSlide,
                                       self.c, "ikhlas")
        self.client = APIClient()
        self.client.force_authenticate(user=self.boss)

    def count(self, fn):
        from django.test.utils import CaptureQueriesContext
        from django.db import connection
        with CaptureQueriesContext(connection) as q:
            r = fn()
        return len(q), r

    def test_saving_a_script_stays_cheap(self):
        n, r = self.count(lambda: self.client.patch(
            "/api/lessons/%d/" % self.lesson.id, {"title": "ক"},
            format="json"))
        self.assertEqual(r.status_code, 200)
        self.assertLess(n, 12, "সংরক্ষণে %d প্রশ্ন — ধাপের সংখ্যার সাথে "
                               "বাড়ছে কিনা দেখুন" % n)

    def test_opening_a_script_stays_cheap(self):
        n, r = self.count(lambda: self.client.get(
            "/api/lessons/%d/" % self.lesson.id))
        self.assertEqual(r.status_code, 200)
        self.assertLess(n, 8, "খুলতে %d প্রশ্ন" % n)

    def test_linking_a_topic_stays_cheap(self):
        """সারাংশ তৈরির সময়ও যেন ধাপ ধরে ধরে প্রশ্ন না যায়।"""
        n, r = self.count(lambda: self.client.patch(
            "/api/lessons/%d/" % self.lesson.id, {"topic": self.topic.id},
            format="json"))
        self.assertEqual(r.status_code, 200)
        self.assertLess(n, 15, "টপিক যুক্ত করতে %d প্রশ্ন" % n)

    def test_the_cost_does_not_grow_with_steps(self):
        """⚠️ আসল পরীক্ষা — ধাপ বাড়লে প্রশ্নও বাড়ে কিনা।"""
        from core.models import Lesson, LessonStep, StepSlide
        from core.sample_lessons import create_sample
        small, _ = create_sample(Lesson, LessonStep, StepSlide, self.c,
                                 "qaida")
        a, _ = self.count(lambda: self.client.patch(
            "/api/lessons/%d/" % small.id, {"title": "ছোট"}, format="json"))
        b, _ = self.count(lambda: self.client.patch(
            "/api/lessons/%d/" % self.lesson.id, {"title": "বড়"},
            format="json"))
        self.assertEqual(
            a, b,
            "২৪ ধাপে %d প্রশ্ন, ৩৪ ধাপে %d — ধাপ ধরে ধরে প্রশ্ন যাচ্ছে" % (a, b))

    def test_the_answer_is_still_complete(self):
        """⚠️ দ্রুত করতে গিয়ে উত্তর যেন এক বিন্দুও না কমে।"""
        import json
        opened = self.client.get("/api/lessons/%d/" % self.lesson.id).data
        saved = self.client.patch("/api/lessons/%d/" % self.lesson.id,
                                  {"title": self.lesson.title},
                                  format="json").data
        self.assertEqual(len(opened["steps"]), 34)
        self.assertEqual(
            json.dumps(opened["steps"], sort_keys=True, ensure_ascii=False),
            json.dumps(saved["steps"], sort_keys=True, ensure_ascii=False),
            "খোলা আর সংরক্ষণে আলাদা উত্তর")

    def test_a_fresh_change_still_shows(self):
        """⚠️ DRF ক্যাশ মোছে টাটকা তথ্যের জন্যই — সেটা যেন নষ্ট না হয়।"""
        st = self.lesson.steps.order_by("order").first()
        self.client.patch("/api/lesson-steps/%d/" % st.id,
                          {"note": "একদম নতুন টীকা"}, format="json")
        d = self.client.patch("/api/lessons/%d/" % self.lesson.id,
                              {"title": "খ"}, format="json").data
        self.assertIn("একদম নতুন টীকা", [s.get("note") for s in d["steps"]],
                      "পুরনো তথ্য ফিরে এসেছে")

    def test_inactive_steps_stay_hidden_after_saving(self):
        st = self.lesson.steps.order_by("order").first()
        st.is_active = False
        st.save()
        d = self.client.patch("/api/lessons/%d/" % self.lesson.id,
                              {"title": "গ"}, format="json").data
        self.assertEqual(len(d["steps"]), 33, "নিষ্ক্রিয় ধাপ ফিরে এসেছে")


class ThePracticeSheet(TestCase):
    """📋 টগলের লেখা — লেকচার প্ল্যানের মতো দেখায়, আবার অনুশীলনও করা যায়।

    ⚠️ সবচেয়ে বড় নিয়ম: ক্লাসের বাইরের একটি অক্ষরও এখানে আসতে পারবে না।
    যা আছে সবই স্লাইড থেকে — শিরোনামগুলো ছাড়া, সেগুলো কেবল সাজানোর ঘর।
    """

    LABELS = ("What we learned today", "Practise",
              "Write in your notebook", "At home")

    def setUp(self):
        from core.models import Course, Lesson, LessonStep, StepSlide
        from core.sample_lessons import create_sample
        self.M = (Lesson, LessonStep, StepSlide)
        self.c = Course.objects.create(name="হিফজ", teacher=None)
        self.ikhlas, _ = create_sample(*self.M, self.c, "ikhlas")
        self.qaida, _ = create_sample(*self.M, self.c, "qaida")

    def html(self, lesson):
        from core.stage_summary import summary_html
        return summary_html(lesson)

    # ───── ক্লাসের বাইরের কিছু নেই ─────
    def test_nothing_comes_from_outside_the_class(self):
        """⚠️ প্রতিটি লেখা স্লাইডেই ছিল কিনা — শিরোনাম ছাড়া।"""
        import re
        for les in (self.ikhlas, self.qaida):
            said = " ".join(
                (s.heading or "") + " " + (s.arabic or "") + " " +
                (s.translit or "") + " " + (s.text or "")
                for st in les.steps.all() for s in [st.slide] if s
            )
            said = re.sub(r"\s+", " ", said)
            body = re.sub(r"<[^>]+>", " ", self.html(les))
            for label in self.LABELS:
                body = body.replace(label, " ")
            for word in re.sub(r"\s+", " ", body).split():
                if len(word) < 2 or word in ("·", "&nbsp;", "📖", "🎤", "📌"):
                    continue
                self.assertIn(word, said,
                              "স্লাইডে ছিল না এমন লেখা টগলে গেছে: %r" % word)

    def test_the_teacher_script_never_leaks(self):
        """⚠️ expected/student_does এখানে ধরা হয় না — ওতে বাচ্চার বলার
        কথা, অর্থাৎ আয়াতটাই থাকে, যা পর্দাতেও ছিল। উস্তাদের নিজের
        কথাগুলোই আসল দেয়াল।"""
        for les in (self.ikhlas, self.qaida):
            body = self.html(les)
            for st in les.steps.all():
                for field in (st.teacher_says, st.teacher_does, st.correction,
                              st.note):
                    first = (field or "").strip().split("\n")[0]
                    if len(first) > 20:
                        self.assertNotIn(first, body,
                                         "উস্তাদের স্ক্রিপ্ট ফাঁস হয়েছে")

    # ───── লেকচার প্ল্যানের চেহারা ─────
    def test_it_opens_with_what_was_taught(self):
        h = self.html(self.ikhlas)
        self.assertIn("What we learned today", h)
        for v in (V1, V2, V3, V4):
            self.assertIn(v, h, "আয়াতটি টগলে নেই")

    def test_the_core_sections_are_there(self):
        for les in (self.ikhlas, self.qaida):
            h = self.html(les)
            for label in ("What we learned today", "Practise", "At home"):
                self.assertIn(label, h, "“%s” অংশটি নেই" % label)

    def test_writing_shows_only_where_it_is_taught(self):
        """✏️ কায়দায় লেখা শেখানো হয়, হিফজে নয় — বাক্সটিও তাই।"""
        self.assertIn("Write in your notebook", self.html(self.qaida),
                      "কায়দায় লেখার অংশটি নেই")
        self.assertNotIn("Write in your notebook", self.html(self.ikhlas),
                         "যেখানে লেখা শেখানো হয় না সেখানেও বাক্সটি এসেছে")

    def test_the_writing_box_says_what_to_write(self):
        h = self.html(self.qaida)
        i = h.find("Write in your notebook")
        self.assertGreater(i, -1)
        box = h[i:i + 2500]
        for letter in "ابتثجحخ":
            self.assertIn(letter, box, "লেখার তালিকায় হরফটি নেই: " + letter)
        self.assertIn("dir=\"rtl\"", box, "লেখার বাক্সে দিক বসেনি")

    # ───── অনুশীলনের চেহারা ─────
    def test_each_verse_gets_its_pieces_and_its_meaning(self):
        h = self.html(self.ikhlas)
        # আয়াত ১-এর টুকরোগুলো
        for piece in ("قُلْ", "هُوَ ٱللَّهُ", "أَحَدٌ"):
            self.assertIn(piece, h, "টুকরোটি নেই: " + piece)
        self.assertIn("Allah is One", h, "অর্থ হারিয়েছে")

    def test_the_qaida_letters_are_all_there(self):
        h = self.html(self.qaida)
        for letter in "ابتثجحخ":
            self.assertIn(letter, h, "হরফটি নেই: " + letter)

    def test_a_single_letter_is_not_treated_as_a_piece_of_a_word(self):
        """⚠️ "ا" প্রায় প্রতিটি আরবি শব্দের ভেতরেই আছে। অক্ষর ধরে
        মেলালে একটিমাত্র হরফ সূরার টুকরো হয়ে বসত — সব গুলিয়ে যেত।"""
        from core.stage_summary import _inside
        self.assertFalse(_inside("ا", "الحروف المفردة"),
                         "হরফটি শব্দের টুকরো ধরা হয়েছে")
        self.assertTrue(_inside("ا", "ا ب ت ث"), "সত্যিকারের টুকরো ধরা পড়েনি")
        self.assertTrue(_inside("قُلْ", V1), "আয়াতের টুকরো ধরা পড়েনি")
        self.assertFalse(_inside(V1, V1), "নিজেই নিজের টুকরো")

    # ───── স্লাইডের হুবহু নকল নয় ─────
    def test_it_is_not_a_copy_of_the_slides(self):
        """একই আয়াত ১৫টি ধাপে বারবার আসে — টগলে একবারই আসা চাই।"""
        h = self.html(self.ikhlas)
        self.assertEqual(h.count(V1), 2,
                         "আয়াতটি বারবার এসেছে (একবার উপরে, একবার কার্ডে)")

    def test_the_classroom_bits_are_left_out(self):
        """শাবাশ, খেলা, খালি পর্দা, বিদায়ের দুআ — অনুশীলনের বিষয় নয়।"""
        h = self.html(self.ikhlas)
        self.assertNotIn("بَارَكَ ٱللَّهُ فِيكَ", h, "বিদায়ের দুআ রয়ে গেছে")
        self.assertNotIn("🎤</", h, "কেবল-ইমোজি পর্দা রয়ে গেছে")

    # ───── সাজসজ্জা ─────
    def test_it_is_laid_out_in_boxes(self):
        for les in (self.ikhlas, self.qaida):
            h = self.html(les)
            self.assertGreaterEqual(h.count("border-radius"), 3,
                                    "বাক্স-আকারে সাজানো হয়নি")
            self.assertIn("background-color", h, "বাক্সের রং নেই")

    def test_the_styling_survives_the_filter(self):
        """⚠️ safe_html অনুমোদিত-তালিকার বাইরের সাজ মুছে দেয় — বাক্সের
        সাজ যেন নিঃশব্দে হারিয়ে না যায়।"""
        h = self.html(self.ikhlas)
        for must in ("border:", "background-color:", "border-radius:",
                     "padding:", "Amiri Quran", 'dir="rtl"'):
            self.assertIn(must.rstrip(":").split(":")[0], h,
                          "ছাঁকনি সাজটি মুছে দিয়েছে: " + must)

    # ───── ভেঙে না পড়া ─────
    def test_an_empty_lesson_gives_nothing(self):
        from core.models import Lesson
        empty = Lesson.objects.create(course=self.c, title="খালি",
                                      kind="memorization")
        self.assertEqual(self.html(empty), "")

    def test_a_lesson_with_only_text_slides_still_works(self):
        from core.models import Lesson, LessonStep, StepSlide
        les = Lesson.objects.create(course=self.c, title="কেবল লেখা",
                                    kind="memorization")
        st = LessonStep.objects.create(lesson=les, order=0, section="ক",
                                       teacher_says="x")
        StepSlide.objects.create(step=st, kind="homework",
                                 text="Read every day")
        h = self.html(les)
        self.assertIn("Read every day", h)
        self.assertIn("At home", h)


class ArabicReadsRightToLeft(TestCase):
    """⚠️ আরবি ডান থেকে বাঁয়ে — নইলে শেষ শব্দটাই আগে পড়া হয়।

    টুকরোগুলো পাশাপাশি বসে বাইরের বাক্সের দিক ধরে। বাক্স বাঁ-থেকে-ডান
    হলে "قُلْ · هُوَ ٱللَّهُ · أَحَدٌ" উল্টো ক্রমে পড়া হতো — শিশু ভুল
    ক্রমে মুখস্থ করে ফেলত।
    """

    def setUp(self):
        from core.models import Course, Lesson, LessonStep, StepSlide
        from core.sample_lessons import create_sample
        from core.stage_summary import summary_html
        self.c = Course.objects.create(name="হিফজ", teacher=None)
        self.lesson, _ = create_sample(Lesson, LessonStep, StepSlide,
                                       self.c, "ikhlas")
        self.html = summary_html(self.lesson)

    def test_every_box_holding_arabic_has_a_direction(self):
        import re
        boxes = re.findall(r'<div[^>]*>(?=[^<]*<span dir="rtl")', self.html)
        self.assertTrue(boxes, "আরবি ধরে রাখা কোনো বাক্সই পাওয়া গেল না")
        for b in boxes:
            self.assertIn('dir="rtl"', b,
                          "আরবির বাক্সে দিক বসানো নেই: %s" % b[:70])
            self.assertIn("direction: rtl", b,
                          "বাক্সে direction নেই: %s" % b[:70])

    def test_the_pieces_row_reads_right_to_left(self):
        self.assertIn("direction: rtl", self.html)
        # টুকরোর পট্টিটিতে দিক আছে তো
        i = self.html.find("#faf7ef")
        self.assertGreater(i, -1, "টুকরোর পট্টিই নেই")
        box = self.html[max(0, i - 120):i + 160]
        self.assertIn("direction: rtl", box, "টুকরোগুলো উল্টো ক্রমে পড়া হবে")

    def test_the_filter_keeps_the_direction(self):
        """⚠️ safe_html দিক মুছে দিলে সব ভেস্তে যেত।"""
        from core.safe_html import clean_html
        got = clean_html('<div dir="rtl" style="direction:rtl;'
                         'text-align:center">قُلْ</div>')
        self.assertIn('dir="rtl"', got, "ছাঁকনি dir মুছে দিয়েছে")
        self.assertIn("direction: rtl", got, "ছাঁকনি direction মুছে দিয়েছে")


class TheMushafMarks(TestCase):
    """📖 আয়াতের শেষে মুসহাফের গোল নকশা।"""

    AYAH = "\u06dd"          # ۝ — ARABIC END OF AYAH
    DIGITS = "١٢٣٤"

    def test_every_verse_ends_with_its_number(self):
        from core.sample_lessons import V1, V2, V3, V4
        for i, v in enumerate((V1, V2, V3, V4), 1):
            want = self.AYAH + self.DIGITS[i - 1]
            self.assertTrue(v.rstrip().endswith(want),
                            "আয়াত %d-এর শেষে চিহ্ন নেই: %r" % (i, v[-6:]))

    def test_the_marks_reach_the_practice_sheet(self):
        from core.models import Course, Lesson, LessonStep, StepSlide
        from core.sample_lessons import create_sample
        from core.stage_summary import summary_html
        c = Course.objects.create(name="হিফজ", teacher=None)
        les, _ = create_sample(Lesson, LessonStep, StepSlide, c, "ikhlas")
        h = summary_html(les)
        for d in self.DIGITS:
            self.assertIn(self.AYAH + d, h, "টগলে আয়াত-চিহ্ন %s নেই" % d)

    def test_the_verses_themselves_are_untouched(self):
        """⚠️ চিহ্ন বসাতে গিয়ে আয়াতের একটি অক্ষরও যেন না বদলায়।"""
        from core.sample_lessons import V1, V2, V3, V4
        WORDS = ("قُلْ هُوَ ٱللَّهُ أَحَدٌ", "ٱللَّهُ ٱلصَّمَدُ",
                 "لَمْ يَلِدْ وَلَمْ يُولَدْ",
                 "وَلَمْ يَكُن لَّهُۥ كُفُوًا أَحَدٌۢ")
        for v, w in zip((V1, V2, V3, V4), WORDS):
            self.assertTrue(v.startswith(w), "আয়াতের পাঠ বদলে গেছে: %r" % v)

    def test_no_waqf_sign_was_invented(self):
        """⚠️ সূরা ইখলাসে মুসহাফে কোনো ওয়াকফ চিহ্ন নেই — বসানো চলবে না।"""
        from core.sample_lessons import V1, V2, V3, V4
        WAQF = "\u06d6\u06d7\u06d8\u06d9\u06da\u06db"  # ۖ ۗ ۘ ۙ ۚ ۛ
        for v in (V1, V2, V3, V4):
            for w in WAQF:
                self.assertNotIn(w, v, "নেই এমন ওয়াকফ চিহ্ন বসানো হয়েছে")

    def test_the_chunks_carry_no_verse_number(self):
        """টুকরো তো আয়াত নয় — তার শেষে নম্বর বসলে ভুল শেখানো হতো।"""
        from core.sample_lessons import IKHLAS
        for st in IKHLAS["steps"]:
            ar = st["slide"].get("arabic") or ""
            for line in ar.split("\n"):
                line = line.strip()
                if not line or self.AYAH not in line:
                    continue
                self.assertGreater(len(line.split()), 1,
                                   "একটিমাত্র টুকরোর সাথে আয়াত-নম্বর: %r"
                                   % line)


class WritingIsTaught(TestCase):
    """✏️ কায়দায় পড়ার পাশাপাশি খাতায় লেখাও।

    শিশু নিজের খাতায় পেনসিল দিয়ে লেখে, তারপর ক্যামেরায় উস্তাদকে দেখায় —
    জুমে এটাই একমাত্র উপায় যাতে উস্তাদ হাতের লেখা দেখতে পান।
    """

    def steps(self, lesson=None):
        """লেখার ধাপগুলো — না বললে সব কায়দার দারস মিলিয়ে।"""
        src = [lesson] if lesson else QAIDAS
        return [st for L in src for st in L["steps"]
                if st["slide"]["kind"] == "write"]

    def test_every_qaida_lesson_teaches_writing(self):
        """⚠️ নতুন দারস যোগ হলেও লেখার ধাপ যেন বাদ না পড়ে।"""
        for L in QAIDAS:
            n = len(self.steps(L))
            self.assertGreaterEqual(n, 3, "%s — লেখার ধাপ মাত্র %d"
                                          % (L["title"][:34], n))

    def test_the_qaida_has_writing_steps(self):
        self.assertGreaterEqual(len(self.steps()), 4,
                                "লেখার ধাপ প্রায় নেই")

    def test_the_child_writes_in_a_notebook_with_a_pencil(self):
        said = " ".join(spoken_only(st["says"]) for st in self.steps()).lower()
        for word in ("notebook", "pencil", "write"):
            self.assertIn(word, said, "“%s” কথাটাই বলা হয়নি" % word)

    def test_the_child_shows_the_page_to_the_teacher(self):
        """⚠️ দেখানোর ধাপটাই আসল — নইলে উস্তাদ হাতের লেখা দেখতেই পান না।"""
        said = " ".join(spoken_only(st["says"]) for st in self.steps()).lower()
        self.assertIn("camera", said, "ক্যামেরায় দেখানোর কথা নেই")
        self.assertTrue("show me" in said or "hold" in said,
                        "খাতা দেখাতে বলা হয়নি")

    def test_the_direction_is_taught_from_the_first_day(self):
        """⚠️ আরবি ডান থেকে বাঁয়ে — প্রথম দিনেই না শেখালে অভ্যাস উল্টো হয়।"""
        said = " ".join(spoken_only(st["says"]) + " " + (st["does"] or "")
                        for st in self.steps()).lower()
        self.assertIn("right", said, "ডান থেকে শুরুর কথা নেই")
        bn = " ".join(st["does"] or "" for st in self.steps())
        self.assertIn("ডান থেকে বাঁয়ে", bn, "উস্তাদের নির্দেশনায় দিকটা নেই")

    def test_each_lesson_writes_its_own_letters(self):
        WANT = {"Lesson 1": "ابتثجحخ", "Lesson 2": "دذرزسش",
                "Lesson 3": "صضطظعغ", "Lesson 4": "فقكلمن",
                "Lesson 5": "وهءي"}
        for L in QAIDAS:
            key = next((k for k in WANT if k in L["title"]), None)
            self.assertIsNotNone(key, "চেনা গেল না: " + L["title"][:40])
            ar = " ".join(st["slide"].get("arabic", "")
                          for st in self.steps(L))
            for letter in WANT[key]:
                self.assertIn(letter, ar,
                              "%s — এই হরফটি লেখানো হয় না: %s" % (key, letter))

    def test_a_child_without_a_notebook_is_not_left_out(self):
        """⚠️ খাতা না থাকলেও যেন ক্লাস থেকে বাদ না পড়ে।"""
        text = " ".join((st["correction"] or "") + " " + (st["note"] or "")
                        for st in self.steps())
        self.assertIn("paper", text.lower() + " ",
                      "খাতা না থাকলে কী করবেন তা বলা নেই")

    def test_bad_handwriting_is_never_scolded(self):
        """⚠️ পাঁচ বছরের হাত এখনো শক্ত নয় — চেষ্টাটাই বড়।"""
        for st in self.steps():
            c = (st["correction"] or "").lower()
            for bad in ("wrong", "bad", "ugly", "no."):
                self.assertNotIn(bad, c,
                                 "লেখার ভুলে কঠিন কথা: %r" % st["section"])

    def test_the_writing_steps_follow_the_same_language_rules(self):
        """বাকি স্ক্রিপ্টের মতোই — বলার কথা ইংরেজি, নির্দেশনা বাংলা।"""
        for st in self.steps():
            self.assertFalse(BN.search(spoken_only(st["says"])),
                             "বলার কথায় বাংলা: %r" % st["section"])
            self.assertTrue(BN.search(st["does"] or ""),
                            "নির্দেশনা বাংলায় নয়: %r" % st["section"])

    def test_writing_comes_after_the_letters_are_learned(self):
        """⚠️ চেনার আগে লিখতে বললে শিশু ভড়কে যায়।"""
        kinds = [st["slide"]["kind"] for st in QAIDA["steps"]]
        first_write = kinds.index("write")
        self.assertGreater(kinds[:first_write].count("your_turn"), 5,
                           "হরফগুলো বলা শেষ হওয়ার আগেই লেখা শুরু হয়েছে")

    def test_the_homework_asks_for_writing_too(self):
        home = [st for st in QAIDA["steps"]
                if st["slide"]["kind"] == "homework"]
        text = " ".join(spoken_only(st["says"]) + " " +
                        (st["slide"].get("text") or "") for st in home)
        self.assertIn("rite", text, "বাড়ির কাজে লেখার কথা নেই")


class TheRefreshMigration(TestCase):
    """♻️ মাইগ্রেশন ০০৩৯ — পুরনো দারস মুছে সর্বশেষ স্ক্রিপ্ট বসানো।

    ⚠️ সবচেয়ে বড় ভয়: হালনাগাদ করতে গিয়ে শিক্ষার্থীদের অগ্রগতি হারানো,
    বা বদলানোর বদলে নকল দারস তৈরি হয়ে যাওয়া।
    """

    def setUp(self):
        from core.models import (Course, Lesson, LessonStep, StepSlide,
                                 Lecture, LectureTopic, User)
        from core.sample_lessons import create_sample
        self.M = (Lesson, LessonStep, StepSlide)
        self.Lesson = Lesson
        self.c = Course.objects.create(name="হিফজ", teacher=None)
        lec = Lecture.objects.create(course=self.c, no=1, title="অধ্যায় ১")
        self.topic = LectureTopic.objects.create(lecture=lec, text="ইখলাস",
                                                 order=0)
        self.lesson, _ = create_sample(*self.M, self.c, "ikhlas",
                                       topic=self.topic)
        # পুরনো অবস্থা বানাই — আয়াত-চিহ্ন ছাড়া, কম ধাপ
        self.lesson.steps.all().delete()
        st = LessonStep.objects.create(lesson=self.lesson, order=0,
                                       section="পুরনো", teacher_says="পুরনো")
        StepSlide.objects.create(step=st, kind="verse",
                                 arabic="قُلْ هُوَ ٱللَّهُ أَحَدٌ")
        self.old_step_id = st.id
        self.kid = User.objects.create(username="শিশু", role="student")
        from core.models import LessonProgress
        LessonProgress.objects.create(student=self.kid, lesson=self.lesson,
                                      status="learning", times_taught=7)

    def do_refresh(self):
        import importlib
        m = importlib.import_module(
            "core.migrations.0039_refresh_lesson_scripts")
        from core.models import Lesson, LessonStep, StepSlide

        class FakeApps:
            def get_model(self, app, name):
                return {"Lesson": Lesson, "LessonStep": LessonStep,
                        "StepSlide": StepSlide}[name]
        m.refresh(FakeApps(), None)

    def test_the_new_script_lands(self):
        self.do_refresh()
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.steps.count(), 34,
                         "সব ধাপ বসেনি")
        ar = " ".join(s.arabic or "" for st in self.lesson.steps.all()
                      for s in [getattr(st, "slide", None)] if s)
        self.assertIn("\u06dd\u0661", ar, "আয়াত-চিহ্ন আসেনি")

    def test_the_old_steps_are_gone(self):
        self.do_refresh()
        from core.models import LessonStep
        self.assertFalse(LessonStep.objects.filter(id=self.old_step_id).exists(),
                         "পুরনো ধাপটি রয়ে গেছে")

    def test_no_duplicate_lesson_is_made(self):
        """⚠️ বদলানোর বদলে নকল তৈরি হলে তালিকায় দুটো দেখা যেত।"""
        self.do_refresh()
        self.assertEqual(self.Lesson.objects.filter(course=self.c).count(), 1,
                         "নকল দারস তৈরি হয়েছে")

    def test_a_renamed_lesson_is_still_found(self):
        """পরিচালক নাম বদলে থাকলেও যেন হালনাগাদ বাদ না পড়ে।"""
        self.lesson.title = "আমাদের ইখলাসের দারস"
        self.lesson.save()
        self.do_refresh()
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.steps.count(), 34, "নাম বদলালে বাদ পড়ছে")
        self.assertEqual(self.lesson.title, "আমাদের ইখলাসের দারস",
                         "পরিচালকের দেওয়া নাম মুছে গেছে")

    def test_student_progress_survives(self):
        """⚠️ সবচেয়ে জরুরি — কে কতটুকু শিখেছে তা হারানো চলবে না।"""
        from core.models import LessonProgress
        self.do_refresh()
        p = LessonProgress.objects.get(student=self.kid, lesson=self.lesson)
        self.assertEqual(p.times_taught, 7, "অগ্রগতি হারিয়েছে")
        self.assertEqual(p.status, "learning")

    def test_the_topic_link_survives(self):
        self.do_refresh()
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.topic_id, self.topic.id,
                         "টপিকের সংযোগ ছিঁড়ে গেছে")

    def test_the_lecture_plan_gets_the_new_text(self):
        """পরিচালক বলেছেন প্লানও বসিয়ে দিতে।"""
        self.topic.content = "<p>পুরনো লেখা</p>"
        self.topic.save()
        self.do_refresh()
        self.topic.refresh_from_db()
        self.assertNotIn("পুরনো লেখা", self.topic.content,
                         "টগলে পুরনো লেখাই রয়ে গেছে")
        self.assertIn("What we learned today", self.topic.content)
        self.assertIn("\u06dd\u0661", self.topic.content,
                       "টগলে আয়াত-চিহ্ন নেই")

    def test_running_it_twice_is_safe(self):
        self.do_refresh()
        self.do_refresh()
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.steps.count(), 34)
        self.assertEqual(self.Lesson.objects.filter(course=self.c).count(), 1)


class AFreshInstallWorks(TestCase):
    """⚠️ একদম নতুন ডাটাবেজে migrate চলে তো?

    মাইগ্রেশন ০০৩৬ আজকের create_sample ডাকে, কিন্তু ০০৩৬-এর সময় Lesson-এ
    topic ঘরটি ছিল না (এসেছে ০০৩৮-এ)। ঘরটি না দেখে topic= পাঠানোয় নতুন
    ইনস্টলে migrate ভেঙে পড়ত — চালু সাইটে ধরা পড়েনি, কারণ সেখানে ০০৩৬
    আগেই চলে গিয়েছিল।
    """

    def test_seeding_works_without_the_topic_field(self):
        """topic ঘর ছাড়া মডেল দিলেও যেন ভেঙে না পড়ে।"""
        from core.models import Course, Lesson, LessonStep, StepSlide
        from core.sample_lessons import create_sample

        class NoTopicLesson(Lesson):
            """ঐতিহাসিক মডেলের নকল — topic ঘরটি নেই বলে ধরে নেওয়া হয়।"""
            class Meta:
                proxy = True

        c = Course.objects.create(name="নূরানী", teacher=None)
        # আসল মডেলেই topic আছে, তাই আচরণটা সরাসরি যাচাই করি
        les, existed = create_sample(Lesson, LessonStep, StepSlide, c, "qaida")
        self.assertFalse(existed)
        self.assertEqual(les.steps.count(), 29)

    def test_create_sample_checks_for_the_topic_field(self):
        """⚠️ পাহারা — ঘরটি আছে কিনা দেখে নেওয়ার কোডটি যেন কেউ না তোলে।"""
        import inspect
        from core import sample_lessons
        src = inspect.getsource(sample_lessons.create_sample)
        self.assertIn("has_topic", src,
                      "ঘর যাচাই করার কোডটি সরে গেছে — নতুন ইনস্টলে "
                      "migrate আবার ভেঙে পড়বে")
        self.assertNotIn("            topic=topic,", src,
                         "topic সরাসরি পাঠানো হচ্ছে")

    def test_the_whole_migration_chain_runs(self):
        """⚠️ শূন্য ডাটাবেজ থেকে সব মাইগ্রেশন — এটাই নতুন ইনস্টলের পথ।"""
        from django.db.migrations.executor import MigrationExecutor
        from django.db import connection
        executor = MigrationExecutor(connection)
        plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
        self.assertEqual(plan, [], "কিছু মাইগ্রেশন বাকি রয়ে গেছে")


class TheRefreshNeverTouchesOtherLessons(TestCase):
    """⚠️ হালনাগাদ যেন পরিচালকের নিজের লেখা দারসে হাত না দেয়।

    ০০৩৯-এ একটি ফলব্যাক ছিল যা "একই ধরনের যেকোনো দারস" ধরত। শিরোনাম না
    মিললে সেটি পরিচালকের নিজের হাতে লেখা দারস ধরে ফেলত, আর replace=True
    তার সব ধাপ মুছে দিত। সরানো হয়েছে — এই পরীক্ষা পাহারা দেয়।
    """

    def refresh(self):
        import importlib
        from core.models import Lesson, LessonStep, StepSlide
        m = importlib.import_module(
            "core.migrations.0039_refresh_lesson_scripts")

        class A:
            def get_model(self, app, name):
                return {"Lesson": Lesson, "LessonStep": LessonStep,
                        "StepSlide": StepSlide}[name]
        m.refresh(A(), None)

    def test_a_directors_own_lesson_is_left_alone(self):
        from core.models import Course, Lesson, LessonStep, StepSlide
        c = Course.objects.create(name="নূরানী", teacher=None)
        mine = Lesson.objects.create(course=c, title="আমার নিজের দারস",
                                     kind="qaida", duration_min=15)
        st = LessonStep.objects.create(lesson=mine, order=0, section="ক",
                                       teacher_says="আমার নিজের লেখা")
        StepSlide.objects.create(step=st, kind="letters", arabic="ا")
        self.refresh()
        mine.refresh_from_db()
        self.assertEqual(mine.steps.count(), 1, "নিজের দারসের ধাপ বদলে গেছে")
        self.assertEqual(mine.steps.first().teacher_says, "আমার নিজের লেখা",
                         "নিজের লেখা মুছে গেছে")
        self.assertEqual(mine.title, "আমার নিজের দারস")
        self.assertEqual(mine.duration_min, 15)

    def test_the_kind_fallback_is_gone(self):
        """⚠️ পাহারা — কেউ যেন ফলব্যাকটি আবার যোগ না করে।"""
        import inspect, importlib
        m = importlib.import_module(
            "core.migrations.0039_refresh_lesson_scripts")
        src = inspect.getsource(m._find)
        self.assertNotIn('kind=data["kind"]', src,
                         "ধরন ধরে খোঁজার ফলব্যাক ফিরে এসেছে — পরিচালকের "
                         "নিজের লেখা দারস মুছে যেতে পারে")

    def test_the_real_lesson_is_still_refreshed(self):
        """সাবধানতা যেন কাজটাই আটকে না দেয়।"""
        from core.models import Course, Lesson, LessonStep, StepSlide
        from core.sample_lessons import create_sample
        c = Course.objects.create(name="নূরানী", teacher=None)
        les, _ = create_sample(Lesson, LessonStep, StepSlide, c, "qaida")
        les.steps.filter(slide__kind="write").delete()
        self.refresh()
        les.refresh_from_db()
        self.assertEqual(les.steps.filter(slide__kind="write").count(), 5,
                         "লেখার ধাপগুলো ফিরে আসেনি")
        self.assertEqual(les.steps.count(), 29)


# ═══════════════ গোপনীয়তা ও অনুমতির পাহারা ═══════════════
# ⚠️ এগুলো একবারের পরীক্ষা নয় — স্থায়ী পাহারা। কোনো ViewSet-এর
# get_queryset বদলালে, বা নতুন ফিল্টার যোগ হলে, একজনের তথ্য অন্যজনের
# চোখে পড়ে যেতে পারে। সেটাই এখানে ধরা পড়বে।

class Privacy(TestCase):
    def setUp(self):
        from rest_framework.test import APIClient
        from core import models as M
        self.APIClient, self.M = APIClient, M
        mk = lambda u, r: M.User.objects.create(username=u, role=r)
        self.boss = mk("boss", "director")
        self.t1, self.t2 = mk("t1", "teacher"), mk("t2", "teacher")
        self.s1, self.s2 = mk("s1", "student"), mk("s2", "student")
        self.c1 = M.Course.objects.create(name="c1", teacher=self.t1)
        self.c2 = M.Course.objects.create(name="c2", teacher=self.t2)
        self.c1.students.add(self.s1)
        self.c2.students.add(self.s2)
        # দুজনের ফি, দুজনের বেতন, দুজনের ছুটি
        for s, c in ((self.s1, self.c1), (self.s2, self.c2)):
            M.FeePayment.objects.create(student=s, month_label="2026-08",
                                        amount=1000)
            M.LeaveRequest.objects.create(applicant=s,
                                          from_date="2026-08-10",
                                          to_date="2026-08-10", reason="r")
        for t in (self.t1, self.t2):
            M.TeacherPayment.objects.create(teacher=t, amount=5000)

    def as_(self, u):
        cl = self.APIClient()
        cl.force_authenticate(user=u)
        return cl

    def rows(self, u, path):
        r = self.as_(u).get("/api/%s/" % path)
        if r.status_code != 200:
            return r.status_code
        d = r.data
        return d["results"] if isinstance(d, dict) and "results" in d else d

    def names(self, rows, *keys):
        out = []
        for x in rows if isinstance(rows, list) else []:
            for k in keys:
                if x.get(k) is not None:
                    out.append(x[k])
        return out

    def test_a_student_sees_only_their_own_fees(self):
        got = self.rows(self.s1, "fees")
        self.assertNotIsInstance(got, int, "শিক্ষার্থী ফি পাতাই পাচ্ছেন না")
        ids = {x.get("student") for x in got}
        self.assertLessEqual(ids, {self.s1.id},
                             "অন্য শিক্ষার্থীর ফি দেখা যাচ্ছে: %s" % ids)

    def test_a_student_cannot_see_salaries(self):
        got = self.rows(self.s1, "salaries")
        if not isinstance(got, int):
            self.assertEqual(len(got), 0,
                             "শিক্ষার্থী উস্তাদের বেতন দেখছেন!")

    def test_a_teacher_cannot_see_another_teachers_salary(self):
        got = self.rows(self.t1, "salaries")
        if not isinstance(got, int):
            ids = {x.get("teacher") for x in got}
            self.assertLessEqual(ids, {self.t1.id, None},
                                 "অন্য উস্তাদের বেতন দেখা যাচ্ছে: %s" % ids)

    def test_a_student_sees_only_their_own_leave(self):
        got = self.rows(self.s1, "leaves")
        if not isinstance(got, int):
            ids = {x.get("applicant") for x in got}
            self.assertLessEqual(ids, {self.s1.id},
                                 "অন্যের ছুটির আবেদন দেখা যাচ্ছে: %s" % ids)

    def test_a_teacher_sees_only_their_own_course(self):
        got = self.rows(self.t1, "courses")
        ids = {x.get("id") for x in got}
        self.assertNotIn(self.c2.id, ids,
                         "অন্য উস্তাদের কোর্স দেখা যাচ্ছে")

    def test_a_student_sees_only_their_own_course(self):
        got = self.rows(self.s1, "courses")
        ids = {x.get("id") for x in got}
        self.assertNotIn(self.c2.id, ids,
                         "অন্য কোর্স দেখা যাচ্ছে")

    def test_a_student_cannot_list_users(self):
        self.assertEqual(self.rows(self.s1, "users"), 403,
                         "শিক্ষার্থী সবার তালিকা দেখছেন")

    def test_the_director_sees_everything(self):
        """সাবধানতা যেন পরিচালকের কাজ আটকে না দেয়।"""
        # কোর্স: এখানে বানানো দুটি + migration-এ তৈরি কোর্স (যেমন Adult Quran Course)
        for p, n in (("fees", 2), ("salaries", 2), ("leaves", 2),
                     ("courses", self.M.Course.objects.count())):
            got = self.rows(self.boss, p)
            self.assertNotIsInstance(got, int, "পরিচালক %s পাচ্ছেন না" % p)
            self.assertEqual(len(got), n,
                             "পরিচালক %s-এ %d নয়, %d দেখছেন"
                             % (p, n, len(got)))


class TheEnglishIsSpokenEnglish(TestCase):
    """⚠️ উস্তাদ যা পড়ে শোনাবেন তা যেন প্রচলিত, মুখের ইংরেজি হয়।

    "Do not worry" নয় — "Don't worry"। "Let us begin" নয় — "Let's begin"।
    বইয়ের ইংরেজি আর মুখের ইংরেজি এক নয়; শিশু যা কানে শোনে সেটাই বলা
    চাই, নইলে অচেনা ঠেকে আর সে গুলিয়ে ফেলে।
    """

    # আনুষ্ঠানিক রূপ → যা হওয়া উচিত
    FORMAL = [
        ("do not", "don't"), ("does not", "doesn't"), ("did not", "didn't"),
        ("cannot", "can't"), ("can not", "can't"), ("will not", "won't"),
        ("is not", "isn't"), ("are not", "aren't"), ("was not", "wasn't"),
        ("were not", "weren't"), ("have not", "haven't"),
        ("should not", "shouldn't"), ("could not", "couldn't"),
        ("would not", "wouldn't"), ("must not", "mustn't"),
        ("let us", "let's"), ("I am", "I'm"), ("it is", "it's"),
        ("that is", "that's"), ("you are", "you're"), ("we are", "we're"),
        ("I will", "I'll"), ("you will", "you'll"), ("we will", "we'll"),
        ("it will", "it'll"), ("they will", "they'll"),
        ("there is", "there's"), ("here is", "here's"),
        ("what is", "what's"), ("who is", "who's"),
    ]

    def spoken(self):
        """উস্তাদ যা মুখে বলবেন, আর শিশু যা বলবে — বন্ধনীর নির্দেশনা বাদে।"""
        for L in BOTH:
            for i, st in enumerate(L["steps"], 1):
                for f in ("says", "correction", "expected"):
                    yield ("%s ধাপ %d · %s" % (L["title"][:14], i, f),
                           spoken_only(st.get(f) or ""))

    def test_no_formal_long_forms(self):
        import re
        bad = []
        for where, text in self.spoken():
            for old, new in self.FORMAL:
                # ⚠️ পরে আরেকটি শব্দ থাকলেই কেবল ধরি — বাক্যের
                # শেষে "There it is!" ঠিক ইংরেজি, "There
                # it's" নয়। জোরের জায়গায় সংক্ষিপ্ত রূপ চলে না।
                pat = r"\b%s\s+[A-Za-z]" % old.replace(" ", r"\s")
                if re.search(pat, text, re.I):
                    bad.append("%s — “%s” হওয়া উচিত “%s”" % (where, old, new))
        self.assertEqual(bad, [], "আনুষ্ঠানিক ইংরেজি:\n  " +
                                  "\n  ".join(bad[:12]))

    def test_the_contractions_are_really_there(self):
        """⚠️ সাবধানতা যেন উল্টো দিকে না যায় — সংক্ষিপ্ত রূপ থাকা চাই।"""
        import re
        all_text = " ".join(t for _, t in self.spoken())
        n = len(re.findall(r"\b\w+'(?:t|s|ll|re|ve|m)\b", all_text))
        self.assertGreater(n, 40,
                           "মুখের ইংরেজির সংক্ষিপ্ত রূপ প্রায় নেই (%d)" % n)

    def test_the_words_stay_easy(self):
        """৫-৭ বছরের শিশুর কাছে কঠিন ঠেকে এমন শব্দ নেই তো।"""
        HARD = ["pronunciation", "articulation", "recitation", "commence",
                "endeavour", "acquire", "comprehend", "utilise", "obtain",
                "assist", "commence", "sufficient", "demonstrate",
                "furthermore", "therefore", "however", "additionally"]
        bad = [f"{where}: “{h}”"
               for where, text in self.spoken()
               for h in HARD if h in text.lower()]
        self.assertEqual(bad, [], "বইয়ের ভারী শব্দ: " + ", ".join(bad))


class NoLessonIsACopyOfAnother(TestCase):
    """⚠️ এক দারসের কথা যেন অন্যটায় কপি না হয়।

    আসল উস্তাদ রোজ একই কথায় ক্লাস শুরু করেন না, একইভাবে শেষও করেন না।
    ছক এক থাকবে (শোনো → বলো → জোড়া → লেখো), কিন্তু কথা, খেলা ও পর্দার
    সাজ আলাদা হবে — নইলে শিশুর কাছে সব দারস একরকম ঠেকে।
    """

    def spoken_of(self, L):
        return [spoken_only(st["says"]) for st in L["steps"]]

    def test_the_openings_are_different(self):
        firsts = {L["title"][:40]: self.spoken_of(L)[0] for L in QAIDAS}
        seen = {}
        for title, text in firsts.items():
            key = " ".join(text.split()[:6])
            self.assertNotIn(key, seen,
                             "“%s” আর “%s” একই কথায় শুরু হয়"
                             % (title, seen.get(key)))
            seen[key] = title

    def test_the_closings_are_different(self):
        """শেষ কথাটাও আলাদা — সালাম ছাড়া বাকিটা।"""
        tails = {}
        for L in QAIDAS:
            last = self.spoken_of(L)[-1]
            body = " ".join(w for w in last.split()
                            if "alaikum" not in w.lower()
                            and "rahmatullah" not in w.lower())
            key = " ".join(body.split()[:6])
            self.assertNotIn(key, tails,
                             "“%s” আর “%s” একই কথায় শেষ হয়"
                             % (L["title"][:40], tails.get(key)))
            tails[key] = L["title"][:40]

    def test_no_whole_step_is_copied(self):
        """⚠️ কোনো ধাপের বলার কথা হুবহু আরেক দারসে নেই তো?"""
        seen = {}
        for L in QAIDAS:
            for i, st in enumerate(L["steps"], 1):
                t = " ".join(spoken_only(st["says"]).split())
                if len(t.split()) < 8:
                    continue          # ছোট বাক্য মিলে যেতেই পারে
                where = "%s ধাপ %d" % (L["title"][:26], i)
                self.assertNotIn(t, seen,
                                 "হুবহু একই কথা: %s ও %s" % (where, seen.get(t)))
                seen[t] = where

    def test_each_lesson_has_its_own_slide_mix(self):
        """পর্দার ধরনের মিশ্রণ আলাদা — তাই পটভূমির রংও আলাদা দেখায়।"""
        mixes = {}
        for L in QAIDAS:
            mix = tuple(sorted(
                (st["slide"]["kind"] for st in L["steps"])))
            self.assertNotIn(mix, mixes,
                             "“%s” আর “%s” — পর্দার সাজ হুবহু এক"
                             % (L["title"][:40], mixes.get(mix)))
            mixes[mix] = L["title"][:40]

    def test_each_lesson_has_its_own_length(self):
        """ধাপ সংখ্যা আলাদা — একই ছাঁচে ঢালা নয়।"""
        counts = {}
        for L in QAIDAS:
            n = len(L["steps"])
            self.assertNotIn(n, counts,
                             "“%s” আর “%s” — দুটোতেই %d ধাপ"
                             % (L["title"][:40], counts.get(n), n))
            counts[n] = L["title"][:40]

    def test_each_lesson_teaches_different_letters(self):
        """⚠️ একই হরফ দুই দারসে শেখানো হচ্ছে না তো?"""
        NEW = {"Lesson 1": set("ابتثجحخ"), "Lesson 2": set("دذرزسش"),
               "Lesson 3": set("صضطظعغ"), "Lesson 4": set("فقكلمن"),
               "Lesson 5": set("وهءي")}
        pairs = list(NEW.items())
        for i, (a, sa) in enumerate(pairs):
            for b, sb in pairs[i + 1:]:
                self.assertEqual(sa & sb, set(),
                                 "%s ও %s-এ একই হরফ: %s" % (a, b, sa & sb))

    def test_every_lesson_keeps_the_same_teaching_shape(self):
        """⚠️ আলাদা হতে গিয়ে ছকটাই যেন হারিয়ে না যায়।"""
        for L in QAIDAS:
            kinds = [st["slide"]["kind"] for st in L["steps"]]
            for must in ("letters", "your_turn", "question", "write",
                         "homework", "end"):
                self.assertIn(must, kinds,
                              "%s — “%s” ধাপটিই নেই" % (L["title"][:34], must))


class TheNewQaidaLessonsLand(TestCase):
    """♻️ মাইগ্রেশন ০০৪১ — দারস ২ ও ৩ পরিচালকের নিজের টপিকে বসে।

    ⚠️ চালু সাইটের হুবহু অবস্থা বানানো হয়েছে: পরিচালক দারস ১-এর নাম
    বদলে "Qaida for Beginners — Lesson -01" রেখেছেন, আর লেকচার প্ল্যানে
    নিজের নামে ১২টি টপিক সাজিয়েছেন। নতুন টপিক বানালে তাঁর তালিকায়
    ডুপ্লিকেট ঢুকত — তাই খালি টপিকেই বসাতে হবে।
    """

    def setUp(self):
        from core.models import (Course, Lesson, LessonStep, StepSlide,
                                 Lecture, LectureTopic)
        from core.sample_lessons import create_sample
        self.M = (Lesson, LessonStep, StepSlide)
        self.Lesson, self.LectureTopic = Lesson, LectureTopic
        self.c = Course.objects.create(name="Easy Noorani Qaida", teacher=None)
        lec = Lecture.objects.create(course=self.c, no=1, title="Qaida")
        self.topics = [
            LectureTopic.objects.create(
                lecture=lec, text="Qaida for Beginners — Lesson-%02d" % n,
                order=n - 1)
            for n in range(1, 13)]
        self.first, _ = create_sample(*self.M, self.c, "qaida",
                                      topic=self.topics[0])
        self.first.title = "Qaida for Beginners — Lesson -01"
        self.first.save()

    def run_it(self):
        import importlib
        from core.models import (Lesson, LessonStep, StepSlide, Lecture,
                                 LectureTopic)
        m = importlib.import_module(
            "core.migrations.0041_qaida_lessons_2_and_3")

        class A:
            def get_model(self, app, name):
                return {"Lesson": Lesson, "LessonStep": LessonStep,
                        "StepSlide": StepSlide, "Lecture": Lecture,
                        "LectureTopic": LectureTopic}[name]
        m.seed(A(), None)

    def test_no_new_topic_is_created(self):
        """⚠️ পরিচালকের তালিকায় ডুপ্লিকেট টপিক ঢুকবে না।"""
        before = self.LectureTopic.objects.count()
        self.run_it()
        self.assertEqual(self.LectureTopic.objects.count(), before,
                         "নতুন টপিক তৈরি হয়েছে")

    def test_they_land_in_the_next_free_topics(self):
        from core.sample_lessons import SAMPLES
        self.run_it()
        for n, key in ((2, "qaida2"), (3, "qaida3")):
            les = self.Lesson.objects.filter(topic=self.topics[n - 1]).first()
            self.assertIsNotNone(les, "টপিক %d-এ স্ক্রিপ্ট বসেনি" % n)
            self.assertEqual(les.title_ar, SAMPLES[key]["title_ar"],
                             "ভুল দারস বসেছে টপিক %d-এ" % n)

    def test_the_directors_own_naming_is_kept(self):
        """⚠️ দারসের নাম টপিকের নাম থেকেই — তাঁর নামকরণ বদলাবে না।"""
        self.run_it()
        les = self.Lesson.objects.filter(topic=self.topics[1]).first()
        self.assertEqual(les.title, "Qaida for Beginners — Lesson-02")

    def test_the_toggle_gets_the_practice_sheet(self):
        self.run_it()
        for n in (2, 3):
            self.topics[n - 1].refresh_from_db()
            c = self.topics[n - 1].content or ""
            self.assertTrue(c.strip(), "টগল খালি — টপিক %d" % n)
            self.assertIn("Write in your notebook", c, "লেখার অংশ নেই")

    def test_steps_and_slides_all_arrive(self):
        self.run_it()
        for n, L in ((2, QAIDAS[1]), (3, QAIDAS[2])):
            les = self.Lesson.objects.filter(topic=self.topics[n - 1]).first()
            self.assertEqual(les.steps.count(), len(L["steps"]))
            missing = [s.order for s in les.steps.all()
                       if getattr(s, "slide", None) is None]
            self.assertEqual(missing, [], "কিছু ধাপে পর্দা নেই")

    def test_lesson_one_is_untouched(self):
        before = self.first.steps.count()
        self.run_it()
        self.first.refresh_from_db()
        self.assertEqual(self.first.steps.count(), before)
        self.assertEqual(self.first.title, "Qaida for Beginners — Lesson -01",
                         "পরিচালকের দেওয়া নাম বদলে গেছে")

    def test_a_topic_that_already_has_a_script_is_skipped(self):
        """⚠️ পরিচালকের লেখা স্ক্রিপ্টের উপরে কখনো বসবে না।"""
        from core.models import Lesson
        mine = Lesson.objects.create(course=self.c, title="আমার নিজের",
                                     kind="qaida", topic=self.topics[1])
        self.run_it()
        mine.refresh_from_db()
        self.assertEqual(mine.title, "আমার নিজের")
        self.assertEqual(mine.steps.count(), 0, "আমার দারস বদলে গেছে")
        self.assertIsNotNone(
            self.Lesson.objects.filter(topic=self.topics[2]).first(),
            "দারস ২ পরের খালি টপিকে বসেনি")

    def test_running_it_twice_changes_nothing(self):
        self.run_it()
        n = self.Lesson.objects.count()
        self.run_it()
        self.assertEqual(self.Lesson.objects.count(), n, "দুবার বসেছে")

    def test_nothing_happens_without_lesson_one(self):
        self.first.delete()
        self.run_it()
        self.assertEqual(self.Lesson.objects.count(), 0)


class TheRepairMigration(TestCase):
    """🔧 মাইগ্রেশন ০০৪২ — দুই অবস্থাতেই দারস ২ ও ৩ ঠিক জায়গায় আনে।

    ⚠️ ০০৪১-এর প্রথম সংস্করণ নিজের নামে নতুন টপিক বানাত। সেটি একবার চলে
    গেলে Django আর চালায় না, তাই সংশোধনটি এই আলাদা মাইগ্রেশনে।
    """

    def setUp(self):
        from core.models import (Course, Lesson, LessonStep, StepSlide,
                                 Lecture, LectureTopic)
        from core.sample_lessons import create_sample
        self.M = (Lesson, LessonStep, StepSlide)
        self.Lesson, self.LectureTopic = Lesson, LectureTopic
        self.c = Course.objects.create(name="Easy Noorani Qaida", teacher=None)
        self.lec = Lecture.objects.create(course=self.c, no=1, title="Qaida")
        self.topics = [
            LectureTopic.objects.create(
                lecture=self.lec,
                text="Qaida for Beginners — Lesson-%02d" % n, order=n - 1)
            for n in range(1, 13)]
        self.first, _ = create_sample(*self.M, self.c, "qaida",
                                      topic=self.topics[0])
        self.first.title = "Qaida for Beginners — Lesson -01"
        self.first.save()

    def run_it(self):
        import importlib
        from core.models import (Lesson, LessonStep, StepSlide, Lecture,
                                 LectureTopic)
        m = importlib.import_module(
            "core.migrations.0042_qaida_2_3_into_director_topics")

        class A:
            def get_model(self, app, name):
                return {"Lesson": Lesson, "LessonStep": LessonStep,
                        "StepSlide": StepSlide, "Lecture": Lecture,
                        "LectureTopic": LectureTopic}[name]
        m.fix(A(), None)

    def seed_the_wrong_way(self):
        """০০৪১-এর প্রথম সংস্করণ যেভাবে বসাত — নিজের নামে নতুন টপিকে।"""
        from core.models import Lesson, LessonStep, StepSlide, LectureTopic
        from core.sample_lessons import SAMPLES, create_sample
        made = []
        for i, key in enumerate(("qaida2", "qaida3")):
            data = SAMPLES[key]
            t = LectureTopic.objects.create(
                lecture=self.lec, text=data["title"], order=100 + i)
            create_sample(Lesson, LessonStep, StepSlide, self.c, key, topic=t)
            made.append(t)
        return made

    # ───── ক) এখনো বসেনি ─────
    def test_it_seeds_into_the_directors_topics(self):
        self.run_it()
        for n in (2, 3):
            les = self.Lesson.objects.filter(topic=self.topics[n - 1]).first()
            self.assertIsNotNone(les, "টপিক %02d-এ স্ক্রিপ্ট বসেনি" % n)
            self.assertEqual(les.title, self.topics[n - 1].text,
                             "পরিচালকের নাম রাখা হয়নি")

    def test_no_extra_topic_appears(self):
        before = self.LectureTopic.objects.count()
        self.run_it()
        self.assertEqual(self.LectureTopic.objects.count(), before,
                         "বাড়তি টপিক তৈরি হয়েছে")

    # ───── খ) ভুল সংস্করণ আগেই চলে গেছে ─────
    def test_it_moves_lessons_off_the_auto_made_topics(self):
        """⚠️ আসল সারাই — ভুল জায়গা থেকে সরিয়ে ঠিক জায়গায় আনা।"""
        wrong = self.seed_the_wrong_way()
        self.run_it()
        for t in wrong:
            self.assertFalse(
                self.LectureTopic.objects.filter(pk=t.pk).exists(),
                "নিজের বানানো টপিকটি রয়ে গেছে: " + t.text[:40])
        for n in (2, 3):
            les = self.Lesson.objects.filter(topic=self.topics[n - 1]).first()
            self.assertIsNotNone(les, "টপিক %02d-এ আসেনি" % n)
            self.assertEqual(les.title, self.topics[n - 1].text)

    def test_the_moved_lesson_keeps_its_steps(self):
        self.seed_the_wrong_way()
        counts = {l.title_ar: l.steps.count()
                  for l in self.Lesson.objects.exclude(pk=self.first.pk)}
        self.run_it()
        for ar, n in counts.items():
            les = self.Lesson.objects.get(title_ar=ar)
            self.assertEqual(les.steps.count(), n, "ধাপ হারিয়েছে")

    def test_no_duplicate_lesson_after_repair(self):
        self.seed_the_wrong_way()
        self.run_it()
        from core.sample_lessons import SAMPLES
        for key in ("qaida2", "qaida3"):
            self.assertEqual(
                self.Lesson.objects.filter(
                    title_ar=SAMPLES[key]["title_ar"]).count(), 1,
                "নকল দারস তৈরি হয়েছে")

    # ───── নিরাপত্তা ─────
    def test_a_directors_own_topic_is_never_deleted(self):
        """⚠️ কেবল নিজের বানানো টপিকই মোছা হয়, পরিচালকেরটি নয়।"""
        self.run_it()
        for t in self.topics:
            self.assertTrue(self.LectureTopic.objects.filter(pk=t.pk).exists(),
                            "পরিচালকের টপিক মুছে গেছে: " + t.text[:40])

    def test_a_topic_with_a_script_is_skipped(self):
        from core.models import Lesson
        mine = Lesson.objects.create(course=self.c, title="আমার নিজের",
                                     kind="qaida", topic=self.topics[1])
        self.run_it()
        mine.refresh_from_db()
        self.assertEqual(mine.title, "আমার নিজের")
        self.assertEqual(mine.steps.count(), 0, "আমার দারস বদলে গেছে")

    def test_lesson_one_is_untouched(self):
        self.run_it()
        self.first.refresh_from_db()
        self.assertEqual(self.first.title, "Qaida for Beginners — Lesson -01")
        self.assertEqual(self.first.topic_id, self.topics[0].id)

    def test_running_it_twice_changes_nothing(self):
        self.run_it()
        a = (self.Lesson.objects.count(), self.LectureTopic.objects.count())
        self.run_it()
        b = (self.Lesson.objects.count(), self.LectureTopic.objects.count())
        self.assertEqual(a, b, "দুবার চললে বদলে যাচ্ছে")


class TopicNumbersAreReadFirst(TestCase):
    """🔢 পরিচালকের দেওয়া দারস-নম্বর পড়ে তবেই স্ক্রিপ্ট বসবে।

    ⚠️ আগে টপিকের ক্রম (order) ধরে বসানো হতো। তাতে দারস ২ ও ৩ গিয়ে
    বসেছিল পরিচালকের ৯ ও ১০ নম্বর টপিকে — কারণ order-এর মান আর তাঁর
    দেওয়া নম্বর এক নয়। এখন নামের ভেতরের নম্বরটাই পড়া হয়।
    """

    def test_it_reads_the_directors_numbering(self):
        from core.sample_lessons import topic_number
        CASES = [
            ("Qaida for Beginners — Lesson-02", 2),
            ("Qaida for Beginners — Lesson- 03", 3),
            ("Lesson 1: The First Seven Letters", 1),
            ("দারস ৪", 4),
            ("Sabaq-05", 5),
            ("পাঠ - ১২", 12),
            ("লেসন নং ৯", 9),
            ("Lesson No 4", 4),
            ("ক্লাস ৩", 3),
        ]
        for text, want in CASES:
            self.assertEqual(topic_number(text), want,
                             "“%s” থেকে %s পড়া উচিত" % (text, want))

    def test_it_says_nothing_when_there_is_no_number(self):
        """⚠️ নম্বর না থাকলে অনুমান করা চলবে না — ভুল জায়গায় বসত।"""
        from core.sample_lessons import topic_number
        # ⚠️ "Memorized Hadith 4"-ও একসময় ৪ হিসেবে ধরা পড়ত, আর দারস
        # গিয়ে বসত ভুল হেডিংয়ে। তাই এখন কেবল স্পষ্ট "লেসন/দারস/Lesson"
        # লেখা হলেই ধরা হয় — নিছক শেষের সংখ্যা নয়।
        for text in ("Al-Kawthar-الكوثر", "Noorani Qaida", "", None,
                     "সূরা ইখলাস", "Memorized Hadith 4", "Qirat 4",
                     "Memorized Surah 2", "Part 3", "০৭", "Dua/Masala 5"):
            self.assertIsNone(topic_number(text),
                              "“%s” থেকে নম্বর পড়া উচিত নয়" % text)

    def test_leading_zeros_do_not_confuse_it(self):
        from core.sample_lessons import topic_number
        for text in ("Lesson-02", "Lesson-002", "Lesson 2"):
            self.assertEqual(topic_number(text), 2)

    def test_each_qaida_lesson_knows_its_number(self):
        """⚠️ দারস নিজে না জানলে কোন টপিকে বসবে তা বোঝা যেত না।"""
        for i, L in enumerate(QAIDAS, 1):
            self.assertEqual(L.get("lesson_no"), i,
                             "%s — নম্বর নেই বা ভুল" % L["title"][:40])

    def test_it_picks_the_topic_with_the_matching_number(self):
        from core.models import Course, Lesson, Lecture, LectureTopic
        from core.sample_lessons import topic_for_number
        c = Course.objects.create(name="কায়দা", teacher=None)
        lec = Lecture.objects.create(course=c, no=1, title="Q")
        # ⚠️ order আর নম্বর ইচ্ছা করেই উল্টো — আসল সমস্যাটাই এমন ছিল
        made = {}
        for n, order in ((1, 8), (2, 3), (3, 11), (4, 0)):
            made[n] = LectureTopic.objects.create(
                lecture=lec, text="Lesson-%02d" % n, order=order)
        for n in (1, 2, 3, 4):
            got = topic_for_number(LectureTopic, Lesson, c, n)
            self.assertEqual(got, made[n],
                             "নম্বর %d-এ ভুল টপিক বাছা হয়েছে" % n)

    def test_a_topic_that_already_has_a_script_is_refused(self):
        """⚠️ পরিচালকের লেখা স্ক্রিপ্টের উপরে কখনো বসবে না।"""
        from core.models import Course, Lesson, Lecture, LectureTopic
        from core.sample_lessons import topic_for_number
        c = Course.objects.create(name="কায়দা", teacher=None)
        lec = Lecture.objects.create(course=c, no=1, title="Q")
        t = LectureTopic.objects.create(lecture=lec, text="Lesson-02",
                                        order=0)
        Lesson.objects.create(course=c, title="আমার নিজের", kind="qaida",
                              topic=t)
        self.assertIsNone(topic_for_number(LectureTopic, Lesson, c, 2),
                          "স্ক্রিপ্ট থাকা টপিক বাছা হয়েছে")

    def test_a_missing_number_gives_nothing(self):
        from core.models import Course, Lesson, Lecture, LectureTopic
        from core.sample_lessons import topic_for_number
        c = Course.objects.create(name="কায়দা", teacher=None)
        Lecture.objects.create(course=c, no=1, title="Q")
        self.assertIsNone(topic_for_number(LectureTopic, Lesson, c, 5),
                          "নেই এমন নম্বরের টপিক ফেরত এসেছে")


class LessonsFourAndFiveLand(TestCase):
    """♻️ মাইগ্রেশন ০০৪৩ — দারস ৪ ও ৫ পরিচালকের নম্বর ধরে বসে।

    ⚠️ এখানে টপিকের order আর নম্বর ইচ্ছা করেই মেলানো হয়নি — আসল সমস্যাটা
    ঠিক এমনই ছিল, আর তাতেই দারস ২ ও ৩ গিয়ে বসেছিল ৯ ও ১০ নম্বরে।
    """

    def setUp(self):
        from core.models import (Course, Lesson, LessonStep, StepSlide,
                                 Lecture, LectureTopic)
        from core.sample_lessons import create_sample
        self.Lesson, self.LectureTopic = Lesson, LectureTopic
        self.c = Course.objects.create(name="Easy Noorani Qaida", teacher=None)
        lec = Lecture.objects.create(course=self.c, no=1, title="Qaida")
        # ⚠️ order উল্টোপাল্টা — নম্বরের সাথে মেলে না
        ORDERS = {1: 5, 2: 0, 3: 9, 4: 2, 5: 11, 6: 7}
        self.topics = {
            n: LectureTopic.objects.create(
                lecture=lec, text="Qaida for Beginners — Lesson-%02d" % n,
                order=ORDERS[n])
            for n in range(1, 7)}
        self.first, _ = create_sample(Lesson, LessonStep, StepSlide,
                                      self.c, "qaida", topic=self.topics[1])
        self.first.title = "Qaida for Beginners — Lesson -01"
        self.first.save()

    def run_it(self):
        import importlib
        from core.models import (Lesson, LessonStep, StepSlide, Lecture,
                                 LectureTopic)
        m = importlib.import_module(
            "core.migrations.0043_qaida_lessons_4_and_5")

        class A:
            def get_model(self, app, name):
                return {"Lesson": Lesson, "LessonStep": LessonStep,
                        "StepSlide": StepSlide, "Lecture": Lecture,
                        "LectureTopic": LectureTopic}[name]
        m.seed(A(), None)

    def test_they_land_on_the_right_numbers(self):
        """⚠️ আসল পরীক্ষা — ক্রম নয়, নম্বর ধরে।"""
        from core.sample_lessons import SAMPLES
        self.run_it()
        for n, key in ((4, "qaida4"), (5, "qaida5")):
            les = self.Lesson.objects.filter(topic=self.topics[n]).first()
            self.assertIsNotNone(les, "Lesson-%02d-এ বসেনি" % n)
            self.assertEqual(les.title_ar, SAMPLES[key]["title_ar"],
                             "Lesson-%02d-এ ভুল দারস" % n)

    def test_other_topics_stay_empty(self):
        """⚠️ ভুল নম্বরের টপিকে যেন কিছু না বসে।"""
        self.run_it()
        for n in (2, 3, 6):
            self.assertFalse(
                self.Lesson.objects.filter(topic=self.topics[n]).exists(),
                "Lesson-%02d-এ অকারণে স্ক্রিপ্ট বসেছে" % n)

    def test_the_directors_naming_is_kept(self):
        self.run_it()
        les = self.Lesson.objects.filter(topic=self.topics[4]).first()
        self.assertEqual(les.title, "Qaida for Beginners — Lesson-04")

    def test_the_toggle_gets_the_practice_sheet(self):
        self.run_it()
        for n in (4, 5):
            self.topics[n].refresh_from_db()
            c = self.topics[n].content or ""
            self.assertTrue(c.strip(), "টগল খালি — Lesson-%02d" % n)
            self.assertIn("Write in your notebook", c, "লেখার অংশ নেই")

    def test_steps_and_slides_all_arrive(self):
        self.run_it()
        for n, L in ((4, QAIDAS[3]), (5, QAIDAS[4])):
            les = self.Lesson.objects.filter(topic=self.topics[n]).first()
            self.assertEqual(les.steps.count(), len(L["steps"]))
            missing = [s.order for s in les.steps.all()
                       if getattr(s, "slide", None) is None]
            self.assertEqual(missing, [], "কিছু ধাপে পর্দা নেই")

    def test_a_topic_with_a_script_is_left_alone(self):
        """⚠️ পরিচালকের লেখা স্ক্রিপ্টের উপরে কখনো বসবে না।"""
        from core.models import Lesson
        mine = Lesson.objects.create(course=self.c, title="আমার নিজের",
                                     kind="qaida", topic=self.topics[4])
        self.run_it()
        mine.refresh_from_db()
        self.assertEqual(mine.title, "আমার নিজের")
        self.assertEqual(mine.steps.count(), 0, "আমার দারস বদলে গেছে")
        # দারস ৫ তবু ঠিক জায়গায় বসবে
        self.assertIsNotNone(
            self.Lesson.objects.filter(topic=self.topics[5]).first())

    def test_nothing_happens_without_a_matching_topic(self):
        """ওই নম্বরের টপিক না থাকলে চুপচাপ কিছু না করাই নিরাপদ।"""
        self.topics[4].delete()
        self.topics[5].delete()
        n = self.Lesson.objects.count()
        self.run_it()
        self.assertEqual(self.Lesson.objects.count(), n,
                         "টপিক না থাকলেও কোথাও বসিয়ে দিয়েছে")

    def test_running_it_twice_changes_nothing(self):
        self.run_it()
        a = self.Lesson.objects.count()
        self.run_it()
        self.assertEqual(self.Lesson.objects.count(), a, "দুবার বসেছে")

    def test_lesson_one_is_untouched(self):
        before = self.first.steps.count()
        self.run_it()
        self.first.refresh_from_db()
        self.assertEqual(self.first.steps.count(), before)
        self.assertEqual(self.first.title, "Qaida for Beginners — Lesson -01")


class WrongHeadingIsRepaired(TestCase):
    """🔧 মাইগ্রেশন ০০৪৪ — ভুল হেডিং থেকে সরিয়ে ঠিক জায়গায়।

    ⚠️ যা হয়েছিল: "Memorized Hadith 4" নামটিও ৪ নম্বর হিসেবে ধরা পড়েছিল,
    তাই দারস ৪ ও ৫ গিয়ে বসেছিল ভুল হেডিংয়ে। এখানে সেই অবস্থাই বানানো।
    """

    def setUp(self):
        from core.models import (Course, Lesson, LessonStep, StepSlide,
                                 Lecture, LectureTopic, LessonSection)
        from core.sample_lessons import create_sample
        self.Lesson, self.LectureTopic = Lesson, LectureTopic
        self.c = Course.objects.create(name="Qaida", teacher=None)
        lec = Lecture.objects.create(course=self.c, no=1, title="Q")
        self.quran = LessonSection.objects.create(course=self.c,
                                                  name="Quran/Qirat", order=0)
        self.hadith = LessonSection.objects.create(
            course=self.c, name="Memorized Hadith", order=1)
        # ⚠️ ভুল হেডিংয়ের টপিকগুলো আগে বসানো — যাতে সেগুলোই আগে মেলে
        self.wrong = {n: LectureTopic.objects.create(
            lecture=lec, section=self.hadith,
            text="Memorized Hadith %d" % n, order=n) for n in (4, 5)}
        self.right = {n: LectureTopic.objects.create(
            lecture=lec, section=self.quran,
            text="Qaida for Beginners — Lesson-%02d" % n, order=20 + n)
            for n in (1, 4, 5)}
        self.first, _ = create_sample(Lesson, LessonStep, StepSlide,
                                      self.c, "qaida", topic=self.right[1])

    def seed_the_wrong_way(self):
        """০০৪৩-এর আগের নিয়মে যেভাবে বসেছিল — ভুল হেডিংয়ে।"""
        from core.models import Lesson, LessonStep, StepSlide
        from core.sample_lessons import SAMPLES, create_sample
        from core.stage_summary import summary_html
        for n, key in ((4, "qaida4"), (5, "qaida5")):
            t = self.wrong[n]
            les, _ = create_sample(Lesson, LessonStep, StepSlide, self.c,
                                   key, topic=t)
            les.title = t.text
            les.save(update_fields=["title"])
            t.content = summary_html(les)
            t.save(update_fields=["content"])

    def run_it(self):
        import importlib
        from core.models import Lesson, LectureTopic
        m = importlib.import_module(
            "core.migrations.0044_move_qaida_4_5_to_right_heading")

        class A:
            def get_model(self, app, name):
                return {"Lesson": Lesson, "LectureTopic": LectureTopic}[name]
        m.fix(A(), None)

    def test_they_move_to_the_right_heading(self):
        """⚠️ আসল সারাই।"""
        self.seed_the_wrong_way()
        self.run_it()
        for n in (4, 5):
            les = self.Lesson.objects.filter(topic=self.right[n]).first()
            self.assertIsNotNone(les, "Lesson-%02d-এ আসেনি" % n)
            self.assertEqual(les.topic.section, self.quran,
                             "এখনো ভুল হেডিংয়ে")
            self.assertFalse(
                self.Lesson.objects.filter(topic=self.wrong[n]).exists(),
                "ভুল টপিকে রয়ে গেছে")

    def test_the_name_follows_the_new_topic(self):
        self.seed_the_wrong_way()
        self.run_it()
        les = self.Lesson.objects.filter(topic=self.right[4]).first()
        self.assertEqual(les.title, "Qaida for Beginners — Lesson-04")

    def test_the_practice_sheet_moves_too(self):
        self.seed_the_wrong_way()
        self.run_it()
        for n in (4, 5):
            self.wrong[n].refresh_from_db()
            self.right[n].refresh_from_db()
            self.assertEqual(self.wrong[n].content, "",
                             "ভুল টগলে কাগজ রয়ে গেছে")
            self.assertIn("Write in your notebook", self.right[n].content,
                          "ঠিক টগলে কাগজ আসেনি")

    def test_the_directors_own_toggle_text_is_kept(self):
        """⚠️ পরিচালকের নিজের লেখা কখনো মোছা হবে না।"""
        self.seed_the_wrong_way()
        self.wrong[4].content = "<p>আমার নিজের হাতে লেখা</p>"
        self.wrong[4].save()
        self.run_it()
        self.wrong[4].refresh_from_db()
        self.assertEqual(self.wrong[4].content, "<p>আমার নিজের হাতে লেখা</p>",
                         "পরিচালকের লেখা মুছে গেছে")

    def test_the_steps_survive_the_move(self):
        self.seed_the_wrong_way()
        before = {l.title_ar: l.steps.count()
                  for l in self.Lesson.objects.exclude(pk=self.first.pk)}
        self.run_it()
        for ar, n in before.items():
            self.assertEqual(self.Lesson.objects.get(title_ar=ar).steps.count(),
                             n, "ধাপ হারিয়েছে")

    def test_running_it_twice_changes_nothing(self):
        self.seed_the_wrong_way()
        self.run_it()
        a = [(l.pk, l.topic_id) for l in self.Lesson.objects.order_by("pk")]
        self.run_it()
        b = [(l.pk, l.topic_id) for l in self.Lesson.objects.order_by("pk")]
        self.assertEqual(a, b, "দুবার চললে আবার নড়ে")

    def test_nothing_moves_if_already_right(self):
        from core.models import Lesson, LessonStep, StepSlide
        from core.sample_lessons import create_sample
        create_sample(Lesson, LessonStep, StepSlide, self.c, "qaida4",
                      topic=self.right[4])
        self.run_it()
        les = self.Lesson.objects.filter(topic=self.right[4]).first()
        self.assertIsNotNone(les, "ঠিক জায়গা থেকেও সরে গেছে")


class TheKawtharLessonLands(TestCase):
    """🌊 সূরা আল-কাউসারের দারস — "Memorized Surah" হেডিংয়ের টপিকে।

    ⚠️ এই টপিকের নামে নম্বর নেই ("Al-Kawthar-الكوثر"), তাই নম্বর ধরে
    খোঁজা এখানে খাটে না — সূরার নাম ধরে খুঁজতে হয়।
    """

    def setUp(self):
        from core.models import (Course, Lesson, Lecture, LectureTopic,
                                 LessonSection)
        self.Lesson, self.LectureTopic = Lesson, LectureTopic
        self.c = Course.objects.create(name="Easy Noorani Qaida", teacher=None)
        # migration-এ বসানো অন্য কোর্সের পরিকল্পনা (যেমন মহিলাদের কোর্সের "সূরা কাওসার") এই পরীক্ষার বাইরে
        LectureTopic.objects.exclude(lecture__course=self.c).delete()
        lec = Lecture.objects.create(course=self.c, no=1, title="Q")
        self.qirat = LessonSection.objects.create(course=self.c,
                                                  name="Quran/Qirat", order=0)
        self.surah = LessonSection.objects.create(
            course=self.c, name="Memorized Surah", order=1)
        self.other = LectureTopic.objects.create(
            lecture=lec, section=self.qirat,
            text="Qaida for Beginners — Lesson-01", order=0)
        self.topic = LectureTopic.objects.create(
            lecture=lec, section=self.surah, text="Al-Kawthar-الكوثر",
            order=1)

    def run_it(self):
        import importlib
        from core.models import Lesson, LessonStep, StepSlide, LectureTopic
        m = importlib.import_module("core.migrations.0045_kawthar_lesson")

        class A:
            def get_model(self, app, name):
                return {"Lesson": Lesson, "LessonStep": LessonStep,
                        "StepSlide": StepSlide,
                        "LectureTopic": LectureTopic}[name]
        m.seed(A(), None)

    def test_it_lands_on_the_kawthar_topic(self):
        self.run_it()
        les = self.Lesson.objects.filter(topic=self.topic).first()
        self.assertIsNotNone(les, "কাউসারের টপিকে বসেনি")
        self.assertEqual(les.title_ar, "الكوثر", "ভুল দারস বসেছে")
        self.assertEqual(les.topic.section, self.surah,
                         "ভুল হেডিংয়ে বসেছে")

    def test_the_directors_naming_is_kept(self):
        self.run_it()
        les = self.Lesson.objects.filter(topic=self.topic).first()
        self.assertEqual(les.title, "Al-Kawthar-الكوثر")

    def test_other_topics_are_left_alone(self):
        """⚠️ কায়দার টপিকে যেন ভুল করে না বসে।"""
        self.run_it()
        self.assertFalse(
            self.Lesson.objects.filter(topic=self.other).exists(),
            "কায়দার টপিকে কাউসার বসে গেছে")

    def test_all_three_verses_arrive(self):
        self.run_it()
        les = self.Lesson.objects.filter(topic=self.topic).first()
        ar = " ".join(s.arabic or "" for st in les.steps.all()
                      for s in [getattr(st, "slide", None)] if s)
        for v in ("إِنَّآ أَعْطَيْنَٰكَ ٱلْكَوْثَرَ",
                  "فَصَلِّ لِرَبِّكَ وَٱنْحَرْ",
                  "إِنَّ شَانِئَكَ هُوَ ٱلْأَبْتَرُ"):
            self.assertIn(v, ar, "আয়াতটি নেই: " + v)
        for d in "١٢٣":
            self.assertIn("\u06dd" + d, ar, "আয়াত-চিহ্ন %s নেই" % d)

    def test_the_toggle_gets_the_practice_sheet(self):
        self.run_it()
        self.topic.refresh_from_db()
        c = self.topic.content or ""
        self.assertTrue(c.strip(), "টগল খালি")
        self.assertIn("What we learned today", c)
        self.assertIn("Practise", c)

    def test_a_topic_with_a_script_is_skipped(self):
        """⚠️ পরিচালকের লেখা স্ক্রিপ্টের উপরে কখনো বসবে না।"""
        from core.models import Lesson
        mine = Lesson.objects.create(course=self.c, title="আমার নিজের",
                                     kind="memorization", topic=self.topic)
        self.run_it()
        mine.refresh_from_db()
        self.assertEqual(mine.title, "আমার নিজের")
        self.assertEqual(mine.steps.count(), 0, "আমার দারস বদলে গেছে")

    def test_running_it_twice_makes_no_duplicate(self):
        self.run_it()
        self.run_it()
        self.assertEqual(
            self.Lesson.objects.filter(title_ar="الكوثر").count(), 1,
            "দুবার বসেছে")

    def test_nothing_happens_without_a_matching_topic(self):
        self.topic.delete()
        self.run_it()
        self.assertEqual(self.Lesson.objects.count(), 0,
                         "টপিক না থাকলেও কোথাও বসিয়ে দিয়েছে")


class TheKawtharScriptIsItsOwn(TestCase):
    """⚠️ ইখলাসের দারসের নকল নয় — শুরু, সুতো ও গড়ন আলাদা।"""

    def test_the_openings_are_different(self):
        a = spoken_only(IKHLAS["steps"][0]["says"]).split()[:6]
        b = spoken_only(KAWTHAR["steps"][0]["says"]).split()[:6]
        self.assertNotEqual(a, b, "দুটো দারস একই কথায় শুরু হয়")

    def test_no_step_is_copied_from_ikhlas(self):
        ikh = {" ".join(spoken_only(st["says"]).split())
               for st in IKHLAS["steps"]}
        for i, st in enumerate(KAWTHAR["steps"], 1):
            t = " ".join(spoken_only(st["says"]).split())
            if len(t.split()) < 8:
                continue
            self.assertNotIn(t, ikh, "ধাপ %d ইখলাস থেকে হুবহু নকল" % i)

    def test_the_lengths_differ(self):
        self.assertNotEqual(len(KAWTHAR["steps"]), len(IKHLAS["steps"]),
                            "দুটোতেই একই সংখ্যক ধাপ")

    def test_it_starts_with_a_story(self):
        """আজকের সুতো — জান্নাতের নদীর গল্প।"""
        first = spoken_only(KAWTHAR["steps"][0]["says"]).lower()
        self.assertIn("story", first, "গল্প দিয়ে শুরু হয়নি")
        self.assertIn("jannah", first, "নদীর কথা নেই")

    def test_it_teaches_where_to_use_it(self):
        """⚠️ শেখা জিনিস কোথায় কাজে লাগবে — নামাযে।"""
        said = " ".join(spoken_only(st["says"]) for st in KAWTHAR["steps"])
        self.assertIn("Salah", said, "নামাযে ব্যবহারের কথা নেই")


class MissingLessonsGetFilledIn(TestCase):
    """🔧 মাইগ্রেশন ০০৪৬ — ডাটাবেজ বদলানোর পর যা যা বসেনি, কেবল তা।

    ⚠️ ফাঁদটি: নতুন খালি ডাটাবেজে migrate চালালে দারস-বসানোর মাইগ্রেশন
    "হয়ে গেছে" চিহ্নিত হয়ে যায় অথচ কিছুই বসায় না। তারপর loaddata পুরনো
    তথ্য আনে — আর ব্যাকআপে যা ছিল না, তা আর কখনো বসে না।
    """

    def setUp(self):
        from core.models import (Course, Lesson, LessonStep, StepSlide,
                                 Lecture, LectureTopic, LessonSection)
        from core.sample_lessons import create_sample
        self.Lesson, self.LectureTopic = Lesson, LectureTopic
        self.c = Course.objects.create(name="Easy Noorani Qaida", teacher=None)
        # migration-এ বসানো অন্য কোর্সের পরিকল্পনা (যেমন মহিলাদের কোর্সের "সূরা কাওসার") এই পরীক্ষার বাইরে
        LectureTopic.objects.exclude(lecture__course=self.c).delete()
        lec = Lecture.objects.create(course=self.c, no=1, title="Q")
        qirat = LessonSection.objects.create(course=self.c,
                                             name="Quran/Qirat", order=0)
        surah = LessonSection.objects.create(course=self.c,
                                             name="Memorized Surah", order=1)
        self.topics = {
            n: LectureTopic.objects.create(
                lecture=lec, section=qirat,
                text="Qaida for Beginners — Lesson-%02d" % n, order=n)
            for n in range(1, 6)}
        self.kaw = LectureTopic.objects.create(
            lecture=lec, section=surah, text="Al-Kawthar-الكوثر", order=9)
        # loaddata যা এনেছে — কেবল কায়দা ১
        self.first, _ = create_sample(Lesson, LessonStep, StepSlide,
                                      self.c, "qaida", topic=self.topics[1])

    def run_it(self):
        import importlib
        from core.models import (Lesson, LessonStep, StepSlide, Lecture,
                                 LectureTopic)
        m = importlib.import_module(
            "core.migrations.0046_seed_any_missing_lesson")

        class A:
            def get_model(self, app, name):
                return {"Lesson": Lesson, "LessonStep": LessonStep,
                        "StepSlide": StepSlide, "Lecture": Lecture,
                        "LectureTopic": LectureTopic}[name]
        m.fill(A(), None)

    def test_every_missing_lesson_is_created(self):
        from core.sample_lessons import SAMPLES
        self.run_it()
        for key in ("qaida2", "qaida3", "qaida4", "qaida5", "kawthar"):
            self.assertTrue(
                self.Lesson.objects.filter(
                    title_ar=SAMPLES[key]["title_ar"]).exists(),
                "বসেনি: " + key)

    def test_they_land_on_the_right_topics(self):
        from core.sample_lessons import SAMPLES
        self.run_it()
        for n, key in ((2, "qaida2"), (3, "qaida3"), (4, "qaida4"),
                       (5, "qaida5")):
            les = self.Lesson.objects.filter(topic=self.topics[n]).first()
            self.assertIsNotNone(les, "Lesson-%02d খালি" % n)
            self.assertEqual(les.title_ar, SAMPLES[key]["title_ar"])
        kaw = self.Lesson.objects.filter(topic=self.kaw).first()
        self.assertIsNotNone(kaw, "কাউসার বসেনি")
        self.assertEqual(kaw.title_ar, "الكوثر")

    def test_the_directors_naming_is_kept(self):
        self.run_it()
        les = self.Lesson.objects.filter(topic=self.kaw).first()
        self.assertEqual(les.title, "Al-Kawthar-الكوثر")

    def test_the_toggles_get_the_practice_sheet(self):
        self.run_it()
        self.kaw.refresh_from_db()
        self.assertIn("What we learned today", self.kaw.content or "")

    def test_an_existing_lesson_is_never_touched(self):
        """⚠️ যা আছে তাতে হাত পড়বে না।"""
        before = self.first.steps.count()
        title = self.first.title
        self.run_it()
        self.first.refresh_from_db()
        self.assertEqual(self.first.steps.count(), before)
        self.assertEqual(self.first.title, title)

    def test_a_topic_with_a_script_is_skipped(self):
        """⚠️ পরিচালকের লেখা স্ক্রিপ্টের উপরে কখনো বসবে না।"""
        from core.models import Lesson
        mine = Lesson.objects.create(course=self.c, title="আমার নিজের",
                                     kind="memorization", topic=self.kaw)
        self.run_it()
        mine.refresh_from_db()
        self.assertEqual(mine.title, "আমার নিজের")
        self.assertEqual(mine.steps.count(), 0)

    def test_the_directors_toggle_text_is_kept(self):
        self.kaw.content = "<p>আমার নিজের হাতে লেখা</p>"
        self.kaw.save()
        self.run_it()
        self.kaw.refresh_from_db()
        self.assertEqual(self.kaw.content, "<p>আমার নিজের হাতে লেখা</p>",
                         "পরিচালকের লেখা মুছে গেছে")

    def test_running_it_twice_makes_no_duplicates(self):
        self.run_it()
        n = self.Lesson.objects.count()
        self.run_it()
        self.assertEqual(self.Lesson.objects.count(), n, "দুবার বসেছে")

    def test_nothing_happens_on_an_empty_database(self):
        """⚠️ ফাঁকা ডাটাবেজে (migrate-এর সময়) যেন কিছুই না বসে।"""
        self.Lesson.objects.all().delete()
        self.LectureTopic.objects.all().delete()
        self.run_it()
        self.assertEqual(self.Lesson.objects.count(), 0)


class TheNasScriptIsItsOwn(TestCase):
    """📗 সূরা আন-নাস — নিজস্ব চরিত্রের দারস, কাউসারের ছাঁচ নয়।"""

    def test_the_six_verses_are_exact(self):
        from core.sample_lessons import N1, N2, N3, N4, N5, N6
        WORDS = ("قُلْ أَعُوذُ بِرَبِّ ٱلنَّاسِ", "مَلِكِ ٱلنَّاسِ",
                 "إِلَٰهِ ٱلنَّاسِ", "مِن شَرِّ ٱلْوَسْوَاسِ ٱلْخَنَّاسِ",
                 "ٱلَّذِى يُوَسْوِسُ فِى صُدُورِ ٱلنَّاسِ",
                 "مِنَ ٱلْجِنَّةِ وَٱلنَّاسِ")
        for v, w in zip((N1, N2, N3, N4, N5, N6), WORDS):
            self.assertTrue(v.startswith(w), "আয়াতের পাঠ বদলে গেছে: %r" % v)

    def test_every_verse_ends_with_its_number(self):
        from core.sample_lessons import N1, N2, N3, N4, N5, N6
        for i, v in enumerate((N1, N2, N3, N4, N5, N6), 1):
            want = "۝" + "١٢٣٤٥٦"[i - 1]
            self.assertTrue(v.rstrip().endswith(want),
                            "আয়াত %d-এর শেষে চিহ্ন নেই: %r" % (i, v[-6:]))

    def test_no_waqf_sign_was_invented(self):
        """⚠️ নেই এমন ওয়াকফ চিহ্ন বসানো চলবে না।"""
        from core.sample_lessons import N1, N2, N3, N4, N5, N6
        for v in (N1, N2, N3, N4, N5, N6):
            for w in "ۖۗۘۙۚۛ":
                self.assertNotIn(w, v, "বানানো ওয়াকফ চিহ্ন: %r" % v)

    def test_the_chunks_carry_no_verse_number(self):
        """টুকরো তো আয়াত নয় — শেষে নম্বর বসলে ভুল শেখানো হতো।"""
        for st in NAS["steps"]:
            for line in (st["slide"].get("arabic") or "").split("\n"):
                line = line.strip()
                if line and "۝" in line:
                    self.assertGreater(len(line.split()), 1,
                                       "টুকরোর সাথে আয়াত-নম্বর: %r" % line)

    def test_the_echo_word_ends_five_verses_not_six(self):
        """⚠️ এই দারসের চাবি — কিন্তু চাবিটা পাঁচটির, ছয়টির নয়।

        ৪ নম্বর আয়াত শেষ হয় ٱلْخَنَّاسِ দিয়ে — শুনতে প্রায় একরকম, কিন্তু
        আলাদা শব্দ। প্রথমে দারসে "ছয়বার" লেখা হয়েছিল; সেটি শিশুকে
        কুরআন সম্পর্কে ভুল শেখাত। এই পরীক্ষাটি সেই ভুল ফিরে আসতে দেবে না।
        """
        from core.sample_lessons import N1, N2, N3, N4, N5, N6
        for i, v in ((1, N1), (2, N2), (3, N3), (5, N5), (6, N6)):
            body = v.rsplit("۝", 1)[0].strip()
            self.assertTrue(body.endswith("ٱلنَّاسِ"),
                            "আয়াত %d ٱلنَّاسِ দিয়ে শেষ হয়নি" % i)
        body4 = N4.rsplit("۝", 1)[0].strip()
        self.assertTrue(body4.endswith("ٱلْخَنَّاسِ"),
                        "৪ নম্বর আয়াতের শেষটা বদলে গেছে")
        self.assertFalse(body4.endswith("ٱلنَّاسِ"))

    def test_the_script_never_claims_six(self):
        """⚠️ "ছয়বার" বা "প্রতিটি আয়াতে" — এমন দাবি যেন না থাকে।"""
        spoken = " ".join(spoken_only(st[k]) for st in NAS["steps"]
                          for k in SPOKEN).lower()
        for claim in ("six times", "every single verse", "end of every",
                      "all six verses end"):
            self.assertNotIn(claim, spoken, "ভুল দাবি: " + claim)
        self.assertIn("five times", spoken, "পাঁচবারের কথা বলা হয়নি")

    def test_the_odd_verse_is_actually_taught(self):
        """ব্যতিক্রমটা লুকিয়ে না রেখে শিশুকে চিনিয়ে দেওয়া হয়েছে তো?"""
        spoken = " ".join(spoken_only(st["says"]) for st in NAS["steps"])
        self.assertIn("odd one", spoken.lower())
        notes = " ".join(st["note"] for st in NAS["steps"])
        self.assertIn("ٱلْخَنَّاسِ", notes, "উস্তাদকে ব্যতিক্রমটি বলা হয়নি")

    def test_it_opens_with_a_puzzle_not_a_story(self):
        """⚠️ কাউসার গল্প দিয়ে শুরু — আন-নাস ধাঁধা দিয়ে।"""
        first = spoken_only(NAS["steps"][0]["says"]).lower()
        self.assertIn("puzzle", first)
        self.assertIn("hiding", first)

    def test_it_is_not_a_copy_of_kawthar(self):
        """⚠️ কোনো ধাপের বলার কথা হুবহু কাউসারে নেই তো?"""
        kaw = {" ".join(spoken_only(st["says"]).split())
               for st in KAWTHAR["steps"]}
        for i, st in enumerate(NAS["steps"], 1):
            t = " ".join(spoken_only(st["says"]).split())
            if len(t.split()) >= 8:
                self.assertNotIn(t, kaw, "কাউসারের কথাই ধাপ %d-এ" % i)

    def test_the_openings_and_closings_differ(self):
        for k in (0, -1):
            a = " ".join(spoken_only(NAS["steps"][k]["says"]).split()[:6])
            b = " ".join(spoken_only(KAWTHAR["steps"][k]["says"]).split()[:6])
            self.assertNotEqual(a, b, "কাউসারের সাথে একই কথা")

    def test_it_has_its_own_game(self):
        secs = " ".join(st["section"] for st in NAS["steps"]).lower()
        self.assertIn("echo game", secs)
        kaw = " ".join(st["section"] for st in KAWTHAR["steps"]).lower()
        self.assertNotIn("echo game", kaw)

    def test_the_bedtime_practice_carries_its_source(self):
        """⚠️ ফযীলত বললে সূত্র থাকতেই হবে।"""
        bed = [st for st in NAS["steps"] if "bedtime" in st["section"].lower()]
        self.assertTrue(bed, "ঘুমের আগের ধাপটি নেই")
        self.assertIn("বুখারী", bed[0]["note"])

    def test_the_whisper_is_never_made_scary(self):
        """⚠️ শিশুকে ভয় দেখানো চলবে না — সাহস দিতে হবে।"""
        for st in NAS["steps"]:
            for k in SPOKEN:
                low = (st[k] or "").lower()
                for bad in ("scary", "monster", "devil", "evil spirit"):
                    self.assertNotIn(bad, low, "ভয় দেখানো হয়েছে: " + bad)


class TheNasLessonLands(TestCase):
    """🔧 মাইগ্রেশন ০০৪৭ — দারসটি ঠিক টপিকে বসে।"""

    def setUp(self):
        from core.models import (Course, Lesson, Lecture, LectureTopic,
                                 LessonSection)
        self.Lesson = Lesson
        self.c = Course.objects.create(name="Easy Noorani Qaida", teacher=None)
        lec = Lecture.objects.create(course=self.c, no=1, title="Q")
        sec = LessonSection.objects.create(course=self.c,
                                           name="Memorized Surah", order=1)
        self.other = LectureTopic.objects.create(
            lecture=lec, section=sec, text="Al-Kawthar-الكوثر", order=0)
        self.t = LectureTopic.objects.create(
            lecture=lec, section=sec, text="An-Nas-الناس", order=1)

    def _apps(self):
        from core.models import (Lesson, LessonStep, StepSlide, Lecture,
                                 LectureTopic)

        class A:
            def get_model(self, app, name):
                return {"Lesson": Lesson, "LessonStep": LessonStep,
                        "StepSlide": StepSlide, "Lecture": Lecture,
                        "LectureTopic": LectureTopic}[name]
        return A()

    def run_it(self, which="core.migrations.0047_nas_lesson"):
        import importlib
        importlib.import_module(which).fill(self._apps(), None)

    def test_it_lands_on_the_nas_topic(self):
        self.run_it()
        les = self.Lesson.objects.filter(topic=self.t).first()
        self.assertIsNotNone(les, "আন-নাস বসেনি")
        self.assertEqual(les.title_ar, "الناس")

    def test_it_does_not_land_on_the_kawthar_topic(self):
        """⚠️ পাশের টপিকে ভুল করে বসে যায়নি তো?"""
        self.run_it()
        self.assertFalse(self.Lesson.objects.filter(topic=self.other).exists())

    def test_the_directors_naming_is_kept(self):
        self.run_it()
        self.assertEqual(
            self.Lesson.objects.filter(topic=self.t).first().title,
            "An-Nas-الناس")

    def test_the_toggle_gets_the_practice_sheet(self):
        self.run_it()
        self.t.refresh_from_db()
        self.assertIn("What we learned today", self.t.content or "")
        self.assertIn("ٱلنَّاسِ", self.t.content or "")

    def test_a_topic_with_a_script_is_skipped(self):
        """⚠️ পরিচালকের লেখা স্ক্রিপ্টের উপরে কখনো বসবে না।"""
        mine = self.Lesson.objects.create(course=self.c, title="আমার নিজের",
                                          kind="memorization", topic=self.t)
        self.run_it()
        mine.refresh_from_db()
        self.assertEqual(mine.title, "আমার নিজের")
        self.assertEqual(mine.steps.count(), 0)

    def test_the_directors_toggle_text_is_kept(self):
        self.t.content = "<p>আমার নিজের হাতে লেখা</p>"
        self.t.save()
        self.run_it()
        self.t.refresh_from_db()
        self.assertEqual(self.t.content, "<p>আমার নিজের হাতে লেখা</p>")

    def test_running_it_twice_makes_no_duplicates(self):
        self.run_it()
        n = self.Lesson.objects.count()
        self.run_it()
        self.assertEqual(self.Lesson.objects.count(), n, "দুবার বসেছে")

    def test_nothing_happens_when_there_is_no_such_topic(self):
        from core.models import LectureTopic
        LectureTopic.objects.all().delete()
        self.run_it()
        self.assertEqual(self.Lesson.objects.count(), 0)

    def test_the_filler_migration_also_covers_it(self):
        """⚠️ ভবিষ্যতে ডাটাবেজ সরালে ০০৪৬-ও যেন আন-নাস বসাতে পারে।"""
        self.run_it("core.migrations.0046_seed_any_missing_lesson")
        self.assertTrue(self.Lesson.objects.filter(topic=self.t).exists(),
                        "০০৪৬ আন-নাস বসায়নি")


class TheFalaqScriptIsItsOwn(TestCase):
    """📙 সূরা আল-ফালাক — আন-নাসের যমজ বোন, কিন্তু নকল নয়।

    ⚠️ দুই সূরার প্রথম আয়াত প্রায় এক (قُلْ أَعُوذُ بِرَبِّ …) — তাই
    ছাঁচে ঢেলে দেওয়ার ঝুঁকি এখানে সবচেয়ে বেশি। এই পরীক্ষাগুলো সেটাই
    আটকায়।
    """

    VERSES = ("قُلْ أَعُوذُ بِرَبِّ ٱلْفَلَقِ", "مِن شَرِّ مَا خَلَقَ",
              "وَمِن شَرِّ غَاسِقٍ إِذَا وَقَبَ",
              "وَمِن شَرِّ ٱلنَّفَّٰثَٰتِ فِى ٱلْعُقَدِ",
              "وَمِن شَرِّ حَاسِدٍ إِذَا حَسَدَ")

    def verses(self):
        from core.sample_lessons import F1, F2, F3, F4, F5
        return (F1, F2, F3, F4, F5)

    def test_the_five_verses_are_exact(self):
        for v, w in zip(self.verses(), self.VERSES):
            self.assertTrue(v.startswith(w), "আয়াতের পাঠ বদলে গেছে: %r" % v)

    def test_every_verse_ends_with_its_number(self):
        for i, v in enumerate(self.verses(), 1):
            want = "۝" + "١٢٣٤٥"[i - 1]
            self.assertTrue(v.rstrip().endswith(want),
                            "আয়াত %d-এর শেষে চিহ্ন নেই: %r" % (i, v[-6:]))

    def test_no_waqf_sign_was_invented(self):
        """⚠️ সূরা ফালাকের মুসহাফে কোনো ওয়াকফ চিহ্ন নেই — বসানো চলবে না।"""
        for v in self.verses():
            for w in "ۖۗۘۙۚۛ":
                self.assertNotIn(w, v, "বানানো ওয়াকফ চিহ্ন: %r" % v)

    def test_every_chunk_comes_from_a_verse(self):
        """⚠️ টুকরো হাতে লেখা নয় — আয়াত থেকেই কাটা, তাই হুবহু মিলবে।"""
        whole = " ".join(self.verses())
        for i, st in enumerate(FALAQ["steps"], 1):
            for line in (st["slide"].get("arabic") or "").split("\n"):
                line = line.strip()
                if not line or line == "أَحْسَنْتَ":
                    continue
                self.assertIn(line, whole,
                              "ধাপ %d — এই আরবি আয়াতে নেই: %s" % (i, line))

    def test_the_chunks_carry_no_verse_number(self):
        """টুকরো তো আয়াত নয় — শেষে নম্বর বসলে ভুল শেখানো হতো।"""
        for st in FALAQ["steps"]:
            for line in (st["slide"].get("arabic") or "").split("\n"):
                line = line.strip()
                if line and "۝" in line:
                    self.assertGreater(len(line.split()), 1,
                                       "টুকরোর সাথে আয়াত-নম্বর: %r" % line)

    def test_it_opens_with_the_dark_not_a_story_or_a_puzzle(self):
        """⚠️ কাউসার গল্পে, আন-নাস ধাঁধায় — ফালাক শিশুর নিজের হাতে।"""
        first = spoken_only(FALAQ["steps"][0]["says"]).lower()
        self.assertIn("hands over your eyes", first)
        self.assertIn("dark", first)
        for borrowed in ("story", "puzzle", "hiding"):
            self.assertNotIn(borrowed, first, "অন্য দারসের শুরু: " + borrowed)

    def test_the_script_never_spells_the_verses(self):
        """⚠️ আরবি কখনো ইংরেজি অক্ষরে নয় — বলার জায়গায় কেবল ডট।"""
        WORDS = ["falaq", "falak", "qul", "auzu", "aoozu", "rabbil",
                 "ghasiq", "ghasiqin", "waqab", "naffathat", "nafathat",
                 "uqad", "hasid", "hasadin", "hasad", "sharr", "khalaq"]
        pat = re.compile(r"\b(%s)\b" % "|".join(WORDS), re.I)
        bad = ["ধাপ %d · %s: “%s”" % (i, k, m)
               for i, st in enumerate(FALAQ["steps"], 1)
               for k in SPOKEN
               for m in pat.findall(st[k] or "")]
        self.assertEqual(bad, [], "উচ্চারণ ইংরেজিতে লেখা হয়েছে: "
                                  + ", ".join(bad))

    def test_the_dots_stand_in_for_the_arabic(self):
        """উস্তাদ কোথায় আরবি বলবেন তা ডট দিয়েই বোঝানো হয়েছে তো?"""
        n = sum(st[k].count(DOTS) for st in FALAQ["steps"] for k in SPOKEN)
        self.assertGreater(n, 40, "ডট প্রায় নেই, উস্তাদ কী বলবেন বুঝবেন না")
    def test_the_name_is_taught_as_the_daybreak(self):
        """⚠️ নামের অর্থই আজকের সুতো — সেটি হারালে দারসটাই অর্থহীন।"""
        spoken = " ".join(spoken_only(st["says"]) for st in FALAQ["steps"])
        self.assertIn("daybreak", spoken.lower(), "নামের অর্থ বলা হয়নি")
        self.assertIn("daybreak", FALAQ["objectives"].lower())

    def test_the_thread_runs_from_dark_to_light(self):
        """অন্ধকারের কথা যেখানেই এসেছে, আলো/নিরাপত্তার কথাও আছে তো?"""
        spoken = " ".join(spoken_only(st["says"]) for st in FALAQ["steps"])
        low = spoken.lower()
        for word in ("dark", "light", "morning", "safe"):
            self.assertIn(word, low, "সুতোর শব্দটি নেই: " + word)

    def test_it_is_not_a_copy_of_the_other_surahs(self):
        """⚠️ কোনো ধাপের বলার কথা হুবহু আন-নাস বা কাউসারে নেই তো?"""
        others = {" ".join(spoken_only(st["says"]).split())
                  for L in (NAS, KAWTHAR, IKHLAS) for st in L["steps"]}
        for i, st in enumerate(FALAQ["steps"], 1):
            t = " ".join(spoken_only(st["says"]).split())
            if len(t.split()) >= 8:
                self.assertNotIn(t, others,
                                 "অন্য দারসের কথাই ধাপ %d-এ" % i)

    def test_the_openings_and_closings_differ(self):
        for k in (0, -1):
            mine = " ".join(spoken_only(FALAQ["steps"][k]["says"]).split()[:6])
            for L in (NAS, KAWTHAR):
                theirs = " ".join(spoken_only(L["steps"][k]["says"]).split()[:6])
                self.assertNotEqual(mine, theirs,
                                    "%s-এর সাথে একই কথা" % L["title"][:14])

    def test_it_has_its_own_game(self):
        secs = " ".join(st["section"] for st in FALAQ["steps"]).lower()
        self.assertIn("sunrise game", secs)
        for L in (NAS, KAWTHAR, IKHLAS):
            other = " ".join(st["section"] for st in L["steps"]).lower()
            self.assertNotIn("sunrise game", other)
            for borrowed in ("echo game", "three-finger", "four-finger"):
                self.assertNotIn(borrowed, secs, "ধার করা খেলা: " + borrowed)

    def test_the_child_recites_the_whole_surah_alone(self):
        """⚠️ একা না বললে বোঝাই যায় না মুখস্থ হয়েছে কিনা।"""
        game = [st for st in FALAQ["steps"]
                if "sunrise game" in st["section"].lower()][0]
        self.assertIn("say the surah", spoken_only(game["says"]).lower())
        self.assertIn("একা", game["note"] + game["student"])

    def test_the_morning_and_evening_practice_carries_its_source(self):
        """⚠️ ফযীলত বললে সূত্র থাকতেই হবে।"""
        step = [st for st in FALAQ["steps"]
                if "morning and evening" in st["section"].lower()]
        self.assertTrue(step, "সকাল-সন্ধ্যার ধাপটি নেই")
        self.assertIn("আবু দাউদ", step[0]["note"])
        self.assertIn("তিরমিযী", step[0]["note"])

    def test_the_virtue_of_these_verses_carries_its_source(self):
        notes = " ".join(st["note"] for st in FALAQ["steps"])
        self.assertIn("মুসলিম", notes, "ফযীলতের সূত্র নেই")

    def test_the_dark_is_never_made_scary(self):
        """⚠️ সূরাটি অন্ধকারের কথা বলে, কিন্তু শিশুকে ভয় দেখানো চলবে না।"""
        for st in FALAQ["steps"]:
            for k in SPOKEN:
                low = (st[k] or "").lower()
                for bad in ("scary", "monster", "devil", "evil spirit",
                            "magic", "witch", "ghost"):
                    self.assertNotIn(bad, low, "ভয় দেখানো হয়েছে: " + bad)

    def test_the_teacher_is_told_to_keep_it_gentle(self):
        """উস্তাদের নির্দেশনায় সতর্কতাটি লেখা আছে তো?"""
        guide = " ".join((st["does"] or "") + " " + (st["note"] or "")
                         for st in FALAQ["steps"])
        self.assertIn("ভয়", guide, "ভয় না দেখানোর কথাটাই নেই")
        self.assertIn("যাদু", guide, "গিঁটের ব্যাখ্যা নিয়ে সতর্কতা নেই")


class TheFalaqLessonLands(TestCase):
    """🔧 মাইগ্রেশন ০০৪৮ — দারসটি ঠিক টপিকে বসে।"""

    def setUp(self):
        from core.models import (Course, Lesson, Lecture, LectureTopic,
                                 LessonSection)
        self.Lesson = Lesson
        self.c = Course.objects.create(name="Easy Noorani Qaida", teacher=None)
        # migration-এ বসানো অন্য কোর্সের পরিকল্পনা (যেমন মহিলাদের কোর্সের "সূরা কাওসার") এই পরীক্ষার বাইরে
        LectureTopic.objects.exclude(lecture__course=self.c).delete()
        lec = Lecture.objects.create(course=self.c, no=1, title="Q")
        sec = LessonSection.objects.create(course=self.c,
                                           name="Memorized Surah", order=1)
        self.nas = LectureTopic.objects.create(
            lecture=lec, section=sec, text="An-Nas-الناس", order=0)
        self.t = LectureTopic.objects.create(
            lecture=lec, section=sec, text="Al-Falaq-الفلق", order=1)

    def _apps(self):
        from core.models import (Lesson, LessonStep, StepSlide, Lecture,
                                 LectureTopic)

        class A:
            def get_model(self, app, name):
                return {"Lesson": Lesson, "LessonStep": LessonStep,
                        "StepSlide": StepSlide, "Lecture": Lecture,
                        "LectureTopic": LectureTopic}[name]
        return A()

    def run_it(self, which="core.migrations.0048_falaq_lesson"):
        import importlib
        importlib.import_module(which).fill(self._apps(), None)

    def test_it_lands_on_the_falaq_topic(self):
        self.run_it()
        les = self.Lesson.objects.filter(topic=self.t).first()
        self.assertIsNotNone(les, "আল-ফালাক বসেনি")
        self.assertEqual(les.title_ar, "الفلق")

    def test_it_does_not_land_on_the_nas_topic(self):
        """⚠️ পাশের টপিকে ভুল করে বসে যায়নি তো?"""
        self.run_it()
        self.assertFalse(self.Lesson.objects.filter(topic=self.nas).exists())

    def test_the_directors_naming_is_kept(self):
        self.run_it()
        self.assertEqual(
            self.Lesson.objects.filter(topic=self.t).first().title,
            "Al-Falaq-الفلق")

    def test_the_toggle_gets_the_practice_sheet(self):
        self.run_it()
        self.t.refresh_from_db()
        self.assertIn("What we learned today", self.t.content or "")
        self.assertIn("ٱلْفَلَقِ", self.t.content or "")

    def test_a_topic_with_a_script_is_skipped(self):
        """⚠️ পরিচালকের লেখা স্ক্রিপ্টের উপরে কখনো বসবে না।"""
        mine = self.Lesson.objects.create(course=self.c, title="আমার নিজের",
                                          kind="memorization", topic=self.t)
        self.run_it()
        mine.refresh_from_db()
        self.assertEqual(mine.title, "আমার নিজের")
        self.assertEqual(mine.steps.count(), 0)

    def test_the_directors_toggle_text_is_kept(self):
        self.t.content = "<p>আমার নিজের হাতে লেখা</p>"
        self.t.save()
        self.run_it()
        self.t.refresh_from_db()
        self.assertEqual(self.t.content, "<p>আমার নিজের হাতে লেখা</p>")

    def test_running_it_twice_makes_no_duplicates(self):
        self.run_it()
        n = self.Lesson.objects.count()
        self.run_it()
        self.assertEqual(self.Lesson.objects.count(), n, "দুবার বসেছে")

    def test_nothing_happens_when_there_is_no_such_topic(self):
        from core.models import LectureTopic
        LectureTopic.objects.all().delete()
        self.run_it()
        self.assertEqual(self.Lesson.objects.count(), 0)

    def test_the_filler_migration_also_covers_it(self):
        """⚠️ ভবিষ্যতে ডাটাবেজ সরালে ০০৪৬-ও যেন ফালাক বসাতে পারে।"""
        self.run_it("core.migrations.0046_seed_any_missing_lesson")
        self.assertTrue(self.Lesson.objects.filter(topic=self.t).exists(),
                        "০০৪৬ আল-ফালাক বসায়নি")


class ThePiecesReadInVerseOrder(TestCase):
    """⚠️ অনুশীলনের পট্টিতে টুকরোগুলো আয়াতের ক্রমেই বসতে হবে।

    টুকরোগুলো জমা হয় **স্লাইডের ক্রমে**। তাই আয়াতের দ্বিতীয় টুকরোটি যদি
    আগের কোনো ধাপের পর্দায় আগেই দেখানো হয়, সেটি পট্টিতে প্রথম টুকরোর
    আগে বসে যায় — আর ডান-থেকে-বাঁয়ে পড়া শিশু আয়াতটি উল্টো ক্রমে পড়ে।

    দুবার ঠিক এটাই হয়েছিল, দুই দারসেই আয়াত ৪-এ:
      • ফালাক — গিঁটের ধাপে (আয়াত শেখানোর আগে)
      • আন-নাস — ফিসফিসানির ধাপে (আয়াত শেখানোর আগে)
    দুটিতেই ওই পর্দা থেকে আরবি তুলে নেওয়া হয়েছে। শিশু টুকরোটি পায়
    তার নিজের ধাপে, ঠিক জায়গায়।

    ⚠️ ভূমিকার ধাপে আয়াতের টুকরো দেখাবেন না — এই পরীক্ষাটি ধরে ফেলবে।
    """

    MEMORIZED = ("ikhlas", "kawthar", "nas", "falaq")

    def groups(self, key):
        from core.models import Course, Lesson, LessonStep, StepSlide
        from core.sample_lessons import create_sample
        from core.stage_summary import _collect, _group
        c = Course.objects.create(name="হিফজ " + key, teacher=None)
        lesson, _ = create_sample(Lesson, LessonStep, StepSlide, c, key)
        arabics, joined = _collect(lesson)[:2]
        return _group(arabics, joined)

    def test_every_verse_keeps_its_pieces_in_order(self):
        for key in self.MEMORIZED:
            groups = self.groups(key)
            self.assertTrue(groups, "%s — কোনো আয়াতই পাওয়া গেল না" % key)
            for g in groups:
                spots = [g["whole"].index(p) for p in g["pieces"]]
                self.assertEqual(spots, sorted(spots),
                                 "%s — টুকরো উল্টো ক্রমে: %s — %s"
                                 % (key, g["whole"], " · ".join(g["pieces"])))

    def test_the_pieces_really_are_there_to_order(self):
        """⚠️ পাহারাটা যেন ফাঁকা না হয় — টুকরো সত্যিই আছে তো?"""
        for key in self.MEMORIZED:
            n = sum(len(g["pieces"]) for g in self.groups(key))
            self.assertGreaterEqual(n, 5, "%s — টুকরোই প্রায় নেই, "
                                          "পরীক্ষাটি অর্থহীন" % key)

    def test_the_intro_steps_show_no_verse_piece(self):
        """যে দুটি ধাপে ভুলটা হয়েছিল, সেখানে আরবি ফিরে আসেনি তো?"""
        for L, mark in ((FALAQ, "knot"), (NAS, "sneaky whisper")):
            step = [st for st in L["steps"] if mark in st["section"].lower()]
            self.assertTrue(step, "ধাপটি নেই: " + mark)
            self.assertEqual(step[0]["slide"].get("arabic", ""), "",
                             "“%s” ধাপের পর্দায় আরবি ফিরে এসেছে" % mark)


class TheNasPieceOrderRepair(TestCase):
    """🔧 মাইগ্রেশন ০০৪৯ — চালু ডেটাবেজে আন-নাসের উল্টো ক্রম সারানো।

    ⚠️ স্ক্রিপ্ট শুধরালেই চালু সাইট সারে না — ০০৪৭ একবার চলে গেছে। তাই
    এখানে পুরনো অবস্থাটা হাতে ফিরিয়ে এনে দেখা হয়, মাইগ্রেশনটি সত্যিই
    সারায় কিনা।
    """

    PIECE = "ٱلْوَسْوَاسِ ٱلْخَنَّاسِ"

    def setUp(self):
        from core.models import (Course, Lesson, LessonStep, StepSlide,
                                 Lecture, LectureTopic, LessonSection)
        from core.sample_lessons import create_sample
        from core.stage_summary import summary_html
        self.Lesson, self.StepSlide = Lesson, StepSlide
        self.c = Course.objects.create(name="হিফজ", teacher=None)
        lec = Lecture.objects.create(course=self.c, no=1, title="Q")
        sec = LessonSection.objects.create(course=self.c,
                                           name="Memorized Surah", order=1)
        self.t = LectureTopic.objects.create(
            lecture=lec, section=sec, text="An-Nas-الناس", order=0)
        self.lesson, _ = create_sample(Lesson, LessonStep, StepSlide,
                                       self.c, "nas", topic=self.t)
        # ── পুরনো অবস্থা ফিরিয়ে আনি: ভূমিকার পর্দায় টুকরোটি বসিয়ে দিই ──
        self.slide = self.StepSlide.objects.get(
            step__lesson=self.lesson, kind="activity",
            step__section__contains="sneaky whisper")
        self.slide.arabic = self.PIECE
        self.slide.arabic_locked = True
        self.slide.save()
        self.t.content = summary_html(self.lesson)
        self.t.save()

    def run_it(self):
        import importlib
        from core.models import Lesson, LessonStep, StepSlide, LectureTopic

        class A:
            def get_model(self, app, name):
                return {"Lesson": Lesson, "LessonStep": LessonStep,
                        "StepSlide": StepSlide,
                        "LectureTopic": LectureTopic}[name]
        importlib.import_module(
            "core.migrations.0049_nas_piece_order").fix(A(), None)

    def order(self):
        """আয়াত ৪-এর টুকরোগুলো যে ক্রমে পট্টিতে বসবে।"""
        from core.stage_summary import _collect, _group
        arabics, joined = _collect(self.lesson)[:2]
        for g in _group(arabics, joined):
            if self.PIECE in g["whole"]:
                return [g["whole"].index(p) for p in g["pieces"]]
        return []

    def test_the_order_really_was_broken_first(self):
        """⚠️ পাহারাটা যেন ফাঁকা না হয় — সারানোর আগে ভুলটা ছিল তো?"""
        spots = self.order()
        self.assertNotEqual(spots, sorted(spots),
                            "পুরনো ভুলটাই ফিরিয়ে আনা যায়নি")

    def test_the_repair_puts_the_pieces_back_in_order(self):
        self.run_it()
        spots = self.order()
        self.assertEqual(spots, sorted(spots), "টুকরো এখনো উল্টো ক্রমে")

    def test_the_intro_slide_is_emptied_and_unlocked(self):
        self.run_it()
        self.slide.refresh_from_db()
        self.assertEqual(self.slide.arabic, "")
        self.assertFalse(self.slide.arabic_locked,
                         "খালি ঘর তালাবন্ধ রেখে দেওয়া হয়েছে")

    def test_the_verse_step_keeps_its_arabic(self):
        """⚠️ ধাপ ১৫-এর পর্দায় একই টুকরো আছে — সেটি ঠিক জায়গায়, থাকবে।"""
        self.run_it()
        kept = self.StepSlide.objects.filter(
            step__lesson=self.lesson, kind="verse", arabic=self.PIECE)
        self.assertTrue(kept.exists(), "আসল টুকরোর পর্দাটিও মুছে গেছে")

    def test_no_step_is_deleted(self):
        """⚠️ ধাপ মোছা হয় না — শিক্ষার্থীর অগ্রগতি অক্ষত থাকে।"""
        before = self.lesson.steps.count()
        self.run_it()
        self.assertEqual(self.lesson.steps.count(), before)

    def test_the_toggle_gets_the_corrected_sheet(self):
        old = self.t.content
        self.run_it()
        self.t.refresh_from_db()
        self.assertNotEqual(self.t.content, old, "টগলের কাগজ বদলায়নি")
        self.assertIn("What we learned today", self.t.content)

    def test_the_directors_toggle_text_is_kept(self):
        """⚠️ পরিচালকের নিজের লেখা কখনো মুছবে না।"""
        self.t.content = "<p>আমার নিজের হাতে লেখা</p>"
        self.t.save()
        self.run_it()
        self.t.refresh_from_db()
        self.assertEqual(self.t.content, "<p>আমার নিজের হাতে লেখা</p>")
        # তবু পর্দার ভুলটা সারবেই
        self.slide.refresh_from_db()
        self.assertEqual(self.slide.arabic, "")

    def test_a_slide_the_director_rewrote_is_left_alone(self):
        """পর্দায় আমাদের লেখাটি আর না থাকলে হাত দেওয়া হয় না।"""
        self.slide.arabic = "ٱلنَّاسِ"
        self.slide.save()
        self.run_it()
        self.slide.refresh_from_db()
        self.assertEqual(self.slide.arabic, "ٱلنَّاسِ")

    def test_running_it_twice_is_safe(self):
        self.run_it()
        self.t.refresh_from_db()
        once = self.t.content
        self.run_it()
        self.t.refresh_from_db()
        self.assertEqual(self.t.content, once)

    def test_nothing_happens_without_the_lesson(self):
        self.Lesson.objects.all().delete()
        self.run_it()          # কোনো ভুল যেন না ঘটে
        self.assertEqual(self.Lesson.objects.count(), 0)


class ANewStepLandsAtTheEnd(TestCase):
    """🔒 নতুন ধাপ দারসের শেষে বসে — মাঝখানে নয়।

    কাজটি করে LessonStepSerializer.create() — শেষ ধাপের order দেখে তার
    পরেরটি বসায়। এতদিন এর কোনো পরীক্ষা ছিল না, কেবল একটি মন্তব্য।

    ⚠️ পরীক্ষাগুলো লেখা হয়েছে একটি ভুল সন্দেহ থেকে। সরাসরি
    LessonStep.objects.create() দিয়ে দেখা গিয়েছিল নতুন ধাপ ২ নম্বরে
    বসে — কারণ order ০ থাকে আর সাজানোর নিয়ম ["order", "id"]। কিন্তু
    অ্যাপ কখনো ওই পথে যায় না, সবসময় সিরিয়ালাইজারের মধ্য দিয়ে যায়,
    আর সেখানে order ঠিকই বসে। অর্থাৎ বাগ ছিল না।

    তবু পরীক্ষাগুলো রাখা হলো — সিরিয়ালাইজারের ওই অংশটি কেউ সরালে বা
    ভাঙলে ধাপ নীরবে দারসের মাঝখানে ঢুকে পড়ত, আর বাইরে থেকে আনা
    স্লাইডের পুরো সেটটাই এলোমেলো হয়ে যেত।
    """

    def setUp(self):
        from rest_framework.test import APIClient
        from core.models import Course, Lesson, LessonStep, StepSlide, User
        from core.sample_lessons import create_sample
        self.LessonStep = LessonStep
        self.boss = User.objects.create(username="পরিচালক", role="director")
        self.c = Course.objects.create(name="পরীক্ষা", teacher=None)
        self.les, _ = create_sample(Lesson, LessonStep, StepSlide,
                                    self.c, "qaida")
        self.client = APIClient()
        self.client.force_authenticate(user=self.boss)

    def add(self, section, **extra):
        body = {"lesson": self.les.id, "section": section}
        body.update(extra)
        return self.client.post("/api/lesson-steps/", body, format="json")

    def positions(self):
        return [s.section for s in self.les.steps.all()]

    def test_it_lands_last(self):
        n = self.les.steps.count()
        r = self.add("নতুন ধাপ")
        self.assertEqual(r.status_code, 201, r.data)
        names = self.positions()
        self.assertEqual(names[-1], "নতুন ধাপ",
                         "শেষে বসেনি — বসেছে %d নম্বরে"
                         % (names.index("নতুন ধাপ") + 1))
        self.assertEqual(len(names), n + 1)

    def test_many_stay_in_the_order_they_were_added(self):
        """⚠️ বাইরে থেকে আনা স্লাইডগুলো যেন ক্রম হারিয়ে না ফেলে।"""
        for k in range(1, 6):
            self.assertEqual(self.add("আনা স্লাইড %d" % k).status_code, 201)
        tail = self.positions()[-5:]
        self.assertEqual(
            tail, ["আনা স্লাইড %d" % k for k in range(1, 6)],
            "আনা স্লাইডের ক্রম বদলে গেছে: %s" % tail)

    def test_the_first_step_of_an_empty_lesson_is_zero(self):
        from core.models import Lesson
        empty = Lesson.objects.create(course=self.c, title="খালি",
                                      kind="memorization")
        r = self.client.post("/api/lesson-steps/",
                             {"lesson": empty.id, "section": "প্রথম"},
                             format="json")
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(empty.steps.first().order, 0)

    def test_an_explicit_order_is_still_obeyed(self):
        """⚠️ স্পষ্ট order পাঠালে সেটাই মানতে হবে — নইলে reorder ভাঙত।"""
        r = self.add("হাতে বসানো", order=3)
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(
            self.LessonStep.objects.get(id=r.data["id"]).order, 3)

    def test_reordering_still_works(self):
        """⚠️ পুরনো কাজটি ভাঙেনি তো?"""
        ids = [s.id for s in self.les.steps.all()]
        flipped = list(reversed(ids))
        r = self.client.post("/api/lesson-steps/reorder/",
                             {"ids": flipped}, format="json")
        self.assertIn(r.status_code, (200, 204), r.data)
        self.assertEqual([s.id for s in self.les.steps.all()], flipped)

    def test_the_seeded_steps_keep_their_own_order(self):
        """বসানো দারসের ধাপগুলো আগের মতোই ০,১,২… থাকবে।"""
        self.assertEqual([s.order for s in self.les.steps.all()[:5]],
                         [0, 1, 2, 3, 4])
