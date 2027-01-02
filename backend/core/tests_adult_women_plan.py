"""মহিলাদের কোর্স (0112): ১০৮ ক্লাসের Lesson Plan, ক্লাস ১–৫-এর বাংলা ও ইংরেজি স্লাইড, আর স্লাইডের ভাষা বাছাই।"""
import importlib
import io
import zipfile

from django.apps import apps as django_apps
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from rest_framework.test import APIClient

from core.models import Course, CourseSyllabusSheet, LectureDeck, LectureTopic, LessonSection, User

mig = importlib.import_module("core.migrations.0112_adult_women_plan_and_classes_1_to_5")


def _batch_links():
    """0116 আর সব "adult_women_classes_*" ব্যাচ-migration-এর LINKS — নতুন ব্যাচ যোগ হলে নিজে থেকেই ধরে।"""
    import glob
    import os
    names = ["0116_adult_women_deck_drive_links"] + sorted(
        os.path.basename(f)[:-3] for f in glob.glob(os.path.join(os.path.dirname(mig.__file__), "0*_adult_women_classes_*.py")))
    out = []
    for n in names:
        out += importlib.import_module(f"core.migrations.{n}").LINKS
    return out


LINKS = _batch_links()
TOTAL = len(LINKS)                       # মোট স্লাইড (ক্লাস × ২ ভাষা × উস্তাদ/ছাত্রী)
LAST = max(n for n, _a, _l, _f in LINKS)  # শেষ যে ক্লাসের স্লাইড আছে


def _women():
    return Course.objects.get(name="Adult Quran Course (Women)")


def _mk(name, role):
    return User.objects.create_user(username=name, password="x12345678", role=role, name_bn=name)


class WomenPlan(TestCase):

    def test_108_classes_with_four_parts_each(self):
        c = _women()
        secs = LessonSection.objects.filter(course=c, is_trial=False).order_by("order")
        self.assertEqual(secs.count(), 108)
        self.assertEqual((secs.first().name, secs.last().name), ("Lecture 1", "Lecture 108"))
        first = list(LectureTopic.objects.filter(section=secs.first()).order_by("order").values_list("text", flat=True))
        self.assertEqual([t.split(" — ")[0] for t in first], ["কায়দা", "দুআ", "সালাত", "মাসআলা"])
        self.assertIn("২৯ হরফ", first[0])
        sheet = CourseSyllabusSheet.objects.get(course=c)
        self.assertEqual((len(sheet.headers), len(sheet.rows)), (5, 108))

    def test_running_again_adds_nothing_and_keeps_the_directors_plan(self):
        c = _women()
        LectureTopic.objects.filter(section__course=c).first().delete()
        mig.forwards(django_apps, None)
        mig.forwards(django_apps, None)
        self.assertEqual(LessonSection.objects.filter(course=c, is_trial=False).count(), 108)
        self.assertEqual(LectureTopic.objects.filter(section__course=c).count(), 108 * 4 - 1)
        self.assertEqual(LectureDeck.objects.filter(course=c).count(), TOTAL)

    def test_other_courses_get_nothing(self):
        for c in Course.objects.exclude(name="Adult Quran Course (Women)").filter(name__icontains="adult"):
            self.assertFalse(LectureDeck.objects.filter(course=c).exists())
            self.assertFalse(LessonSection.objects.filter(course=c).exists())


class WomenSlides(TestCase):

    def test_every_class_in_bangla_and_english_for_teacher_and_student(self):
        c = _women()
        got = set(LectureDeck.objects.filter(course=c).values_list("no", "audience", "lang"))
        want = {(n, a, l) for n in range(1, LAST + 1) for a in ("teacher", "student") for l in ("bn", "en")}
        self.assertEqual(got, want)

    def test_teacher_slides_keep_their_animations(self):
        for d in LectureDeck.objects.filter(course=_women()):
            z = zipfile.ZipFile(io.BytesIO(bytes(d.data)))
            slides = [n for n in z.namelist() if n.startswith("ppt/slides/slide") and n.endswith(".xml")]
            animated = sum(1 for n in slides if b"<p:timing" in z.read(n))
            if d.audience == "teacher":
                self.assertEqual(animated, len(slides), d.filename)
            secs = z.read("ppt/presentation.xml").decode("utf-8")
            self.assertIn("কায়দা" if d.lang == "bn" else "Qaida", secs, d.filename)


class SlideLanguage(TestCase):
    """একই লেকচারে বাংলা ও ইংরেজি: চাওয়া ভাষা খোলে, না চাইলে প্রথমটা; langs দিয়ে বোতাম দেখায়।"""

    def setUp(self):
        self.t, self.s = _mk("tw", "teacher"), _mk("sw", "student")
        self.c = _women()
        self.c.teacher = self.t
        self.c.save()
        self.c.students.add(self.s)
        self.a = APIClient()

    def _find(self, user, extra=""):
        self.a.force_authenticate(user)
        return self.a.get(f"/api/decks/find/?course={self.c.id}&no=1{extra}")

    def test_bangla_opens_first_and_english_on_request(self):
        r = self._find(self.t).json()
        self.assertEqual((r["lang"], r["audience"], r["langs"]), ("bn", "teacher", ["bn", "en"]))
        self.assertEqual(self._find(self.t, "&lang=en").json()["lang"], "en")
        self.assertEqual(self._find(self.t, "&lang=xx").json()["lang"], "bn")

    def test_student_gets_her_practice_slides_in_her_language(self):
        r = self._find(self.s, "&lang=en").json()
        self.assertEqual((r["lang"], r["audience"]), ("en", "student"))

    def test_one_language_only_still_opens(self):
        LectureDeck.objects.filter(course=self.c, no=2, lang="bn").delete()
        self.a.force_authenticate(self.t)
        r = self.a.get(f"/api/decks/find/?course={self.c.id}&no=2&lang=bn").json()
        self.assertEqual((r["lang"], r["langs"]), ("en", ["en"]))

    def test_uploading_bangla_does_not_replace_english(self):
        boss = _mk("boss", "director")
        self.a.force_authenticate(boss)
        f = SimpleUploadedFile("x.pptx", b"PK-new", content_type="application/octet-stream")
        r = self.a.post("/api/decks/", {"course": self.c.id, "no": 1, "lang": "bn", "file": f}, format="multipart")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(LectureDeck.objects.filter(course=self.c, no=1, audience="teacher").count(), 2)
        self.assertEqual(bytes(LectureDeck.objects.get(course=self.c, no=1, audience="teacher", lang="bn").data), b"PK-new")
        self.assertNotEqual(bytes(LectureDeck.objects.get(course=self.c, no=1, audience="teacher", lang="en").data), b"PK-new")

    def test_old_courses_stay_english(self):
        easy = Course.objects.create(name="Some Course", teacher=self.t)
        d = LectureDeck.objects.create(course=easy, no=1, data=b"PK")
        self.assertEqual(d.lang, "en")
        r = self._find(self.t).json()  # মহিলাদের কোর্সে প্রভাব নেই
        self.assertEqual(r["course"], self.c.id)


mig114 = importlib.import_module("core.migrations.0114_adult_women_bigger_portions")


class BiggerPortions(TestCase):
    """0114: নতুন পরিকল্পনা টপিক জায়গাতেই বসায় (টিক থাকে), স্লাইড নতুন ফাইলে বদলায়।"""

    def test_topics_change_in_place_and_ticks_stay(self):
        from core.models import TopicCoverage
        c = _women()
        s = _mk("sw2", "student")
        c.students.add(s)
        tp = LectureTopic.objects.filter(section__course=c, section__name="Lecture 1").order_by("order").get(order=1)
        tp.text = "দুআ — পুরনো লেখা"
        tp.save()
        TopicCoverage.objects.create(topic=tp, student=s)
        extra = LectureTopic.objects.create(lecture=tp.lecture, section=tp.section, text="পরিচালকের টপিক", order=9)
        mig114.forwards(django_apps, None)
        tp.refresh_from_db()
        self.assertEqual(tp.text, "দুআ — অধ্যায় ১ · দুআর আদব (১/২)")
        self.assertTrue(TopicCoverage.objects.filter(topic=tp, student=s).exists())
        self.assertTrue(LectureTopic.objects.filter(pk=extra.pk).exists())
        self.assertEqual(LessonSection.objects.filter(course=c, is_trial=False).count(), 108)

    def test_the_plan_matches_the_new_json(self):
        import json
        plan = json.load(open(mig.PLAN, encoding="utf-8"))
        c = _women()
        for L in (plan["lectures"][0], plan["lectures"][57], plan["lectures"][107]):
            got = list(LectureTopic.objects.filter(section__course=c, section__name=f"Lecture {L['no']}")
                       .order_by("order").values_list("text", flat=True))
            self.assertEqual(got, [t["text"] for t in L["topics"]])

    def test_slides_are_the_new_files(self):
        import os
        for d in LectureDeck.objects.filter(course=_women()):
            suffix = "-student" if d.audience == "student" else ""
            path = os.path.join(mig.SEED, f"adult-women-class-{d.no:02d}-{d.lang}{suffix}.pptx")
            self.assertEqual(bytes(d.data), open(path, "rb").read(), d.filename)

    def test_running_again_changes_nothing(self):
        c = _women()
        mig114.forwards(django_apps, None)
        mig114.forwards(django_apps, None)
        self.assertEqual(LectureTopic.objects.filter(section__course=c).count(), 108 * 4)
        self.assertEqual(LectureDeck.objects.filter(course=c).count(), TOTAL)


mig116 = importlib.import_module("core.migrations.0116_adult_women_deck_drive_links")
mig117 = importlib.import_module("core.migrations.0117_adult_women_classes_6_to_15")
mig118 = importlib.import_module("core.migrations.0118_adult_women_classes_16_to_25")


class DeckDriveLinks(TestCase):
    """0116: মহিলাদের কোর্সের প্রতিটি স্লাইডে তার Drive কপির লিংক; পরিচালক লিংক বদলাতে পারেন।"""

    def test_every_deck_has_its_own_drive_link(self):
        decks = LectureDeck.objects.filter(course=_women())
        self.assertEqual(decks.count(), TOTAL)
        links = [d.link for d in decks]
        self.assertTrue(all(l.startswith("https://drive.google.com/file/d/") for l in links))
        self.assertEqual(len(set(links)), TOTAL)
        want = {(n, a, l): f for n, a, l, f in LINKS}
        for d in decks:
            self.assertIn(want[(d.no, d.audience, d.lang)], d.link)

    def test_reseeding_slides_keeps_the_link(self):
        c = _women()
        mig.forwards(django_apps, None)
        self.assertEqual(LectureDeck.objects.filter(course=c).exclude(link="").count(), TOTAL)

    def test_the_link_comes_with_find_and_list(self):
        t = _mk("tl", "teacher")
        c = _women()
        c.teacher = t
        c.save()
        a = APIClient()
        a.force_authenticate(t)
        r = a.get(f"/api/decks/find/?course={c.id}&no=1&lang=en").json()
        want = {(n, au, l): f for n, au, l, f in mig116.LINKS}
        self.assertIn(want[(1, "teacher", "en")], r["link"])
        rows = a.get(f"/api/decks/?course={c.id}").json()
        self.assertTrue(all(x["link"] for x in rows))

    def test_director_sets_only_drive_file_links(self):
        boss = _mk("bossl", "director")
        d = LectureDeck.objects.filter(course=_women()).first()
        a = APIClient()
        a.force_authenticate(boss)
        bad = a.patch(f"/api/decks/{d.id}/", {"link": "https://example.com/x.pptx"}, format="json")
        self.assertEqual(bad.status_code, 400)
        folder = a.patch(f"/api/decks/{d.id}/", {"link": "https://drive.google.com/drive/folders/11BZrdvxHxSxF__hikyTF2RQIIT7SL8qS"}, format="json")
        self.assertEqual(folder.status_code, 400)
        ok = a.patch(f"/api/decks/{d.id}/", {"link": "https://drive.google.com/file/d/1EDyiK370QBbRFPM2cAsYcq0jcz-kph7Z/view"}, format="json")
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(a.patch(f"/api/decks/{d.id}/", {"link": ""}, format="json").json()["link"], "")


class Classes6To15(TestCase):
    """0117: ক্লাস ৬–১৫-এর ৪০টি স্লাইড তাদের Drive লিংকসহ; আবার চালালে কিছু দ্বিগুণ হয় না।"""

    def test_forty_new_decks_with_titles_and_links(self):
        c = _women()
        new = LectureDeck.objects.filter(course=c, no__gte=6, no__lte=15)
        self.assertEqual(new.count(), 40)
        self.assertEqual(new.exclude(link="").count(), 40)
        d = LectureDeck.objects.get(course=c, no=15, audience="student", lang="bn")
        self.assertEqual(d.title, "ক্লাস ১৫ · আমার অনুশীলন")
        self.assertEqual(LectureDeck.objects.get(course=c, no=6, audience="teacher", lang="en").title, "Class 06")

    def test_running_again_changes_nothing(self):
        mig117.forwards(django_apps, None)
        mig117.forwards(django_apps, None)
        self.assertEqual(LectureDeck.objects.filter(course=_women()).count(), TOTAL)

    def test_class_15_opens_for_the_teacher_in_both_languages(self):
        t = _mk("t15", "teacher")
        c = _women()
        c.teacher = t
        c.save()
        a = APIClient()
        a.force_authenticate(t)
        r = a.get(f"/api/decks/find/?course={c.id}&no=15&lang=en").json()
        self.assertEqual((r["lang"], r["langs"]), ("en", ["bn", "en"]))
        self.assertTrue(r["link"])


class Classes16To25(TestCase):
    """0118: ক্লাস ১৬–২৫-এর ৪০টি স্লাইড তাদের Drive লিংকসহ; ১–১৫ ছোঁয়া হয় না।"""

    def test_forty_new_decks_with_links(self):
        c = _women()
        new = LectureDeck.objects.filter(course=c, no__gte=16, no__lte=25)
        self.assertEqual(new.count(), 40)
        self.assertEqual(new.exclude(link="").count(), 40)
        self.assertEqual(LectureDeck.objects.get(course=c, no=25, audience="student", lang="en").title, "Class 25 · My Practice")

    def test_running_again_changes_nothing_and_keeps_earlier_classes(self):
        c = _women()
        before = dict(LectureDeck.objects.filter(course=c).exclude(no__range=(16, 25)).values_list("id", "link"))
        mig118.forwards(django_apps, None)
        mig118.forwards(django_apps, None)
        self.assertEqual(LectureDeck.objects.filter(course=c).count(), TOTAL)
        self.assertEqual(dict(LectureDeck.objects.filter(course=c).exclude(no__range=(16, 25)).values_list("id", "link")), before)


class EveryBatch(TestCase):
    """প্রতিটি ব্যাচ-migration (0117, 0118, 0119 …): নিজের ১০টি ক্লাসের ৪০টি স্লাইড, সবগুলোর Drive লিংক,
    আবার চালালে কিছু দ্বিগুণ হয় না, অন্য ক্লাসের স্লাইড বা লিংক বদলায় না।"""

    def test_each_batch(self):
        import glob
        import os
        c = _women()
        files = sorted(glob.glob(os.path.join(os.path.dirname(mig.__file__), "0*_adult_women_classes_*.py")))
        self.assertGreaterEqual(len(files), 3)
        for f in files:
            m = importlib.import_module(f"core.migrations.{os.path.basename(f)[:-3]}")
            a, b = min(m.NOS), max(m.NOS)
            with self.subTest(batch=f"{a}-{b}"):
                mine = LectureDeck.objects.filter(course=c, no__range=(a, b))
                self.assertEqual(mine.count(), len(m.NOS) * 4)
                self.assertEqual(mine.exclude(link="").count(), len(m.NOS) * 4)
                others = dict(LectureDeck.objects.filter(course=c).exclude(no__range=(a, b)).values_list("id", "link"))
                m.forwards(django_apps, None)
                self.assertEqual(LectureDeck.objects.filter(course=c).count(), TOTAL)
                self.assertEqual(dict(LectureDeck.objects.filter(course=c).exclude(no__range=(a, b)).values_list("id", "link")), others)
