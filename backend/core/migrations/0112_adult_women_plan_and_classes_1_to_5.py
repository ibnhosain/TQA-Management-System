"""মহিলাদের কোর্স (Adult Quran Course (Women)) — ১০৮ ক্লাসের Lesson Plan আর ক্লাস ১–৫-এর স্লাইড
(মালিকের নির্দেশ ও অনুমোদিত পরিকল্পনা, ২০২৬-১২-২৮)।

• Lesson Plan: প্রতিটি ক্লাস একটি হেডিং ("Lecture 1" … "Lecture 108")। নিচে চারটি টপিক:
  কায়দা (বই ১), দুআ (বই ২), সালাত (বই ৩), মাসআলা (বই ৪/৫)। টপিকে চাপলে স্লাইডের সেই বইয়ের
  অংশ চলে (PowerPoint section: কায়দা/Qaida, দুআ/Duas, সালাত/Salah, মাসআলা/Masail)।
  উৎস: Books/Adult Quran Course/মহিলাদের কোর্স/ক্লাস পরিকল্পনা - মহিলাদের কোর্স.md
  → plan_seed/adult_women_plan.json। কোর্সে আগে থেকে নিয়মিত পরিকল্পনা থাকলে কিছুই বসে না, কিছু মোছেও না।
• Syllabus টেবিল: Lecture | চার বই, প্রতি ক্লাসে এক সারি।
• স্লাইড: প্রতিটি ক্লাসে বাংলা ও ইংরেজি, উস্তাদের (অ্যানিমেশনসহ) ও ছাত্রীর। বাংলা আগে বসে, তাই
  ভাষা না বাছলে বাংলাই খোলে। একই ক্লাস, ধরন ও ভাষার স্লাইড আগে থাকলে নতুনটা দিয়ে বদলায়।
"""
import html
import json
import os

from django.db import migrations

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAN = os.path.join(BASE, "plan_seed", "adult_women_plan.json")
SEED = os.path.join(BASE, "deck_seed")
WOMEN = "Adult Quran Course (Women)"
NOS = (1, 2, 3, 4, 5)
BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")


def _plan(apps, course):
    Lecture = apps.get_model("core", "Lecture")
    LectureTopic = apps.get_model("core", "LectureTopic")
    LessonSection = apps.get_model("core", "LessonSection")
    Sheet = apps.get_model("core", "CourseSyllabusSheet")
    if LessonSection.objects.filter(course=course, is_trial=False).exists() or not os.path.exists(PLAN):
        return
    plan = json.load(open(PLAN, encoding="utf-8"))
    holder = Lecture.objects.filter(course=course).order_by("id").first() \
        or Lecture.objects.create(course=course, no=1, title="দারস তালিকা")
    rows = []
    for L in plan["lectures"]:
        sec = LessonSection.objects.create(course=course, name=f"Lecture {L['no']}", order=L["no"], is_trial=False)
        for k, t in enumerate(L["topics"]):
            body = "<ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in t["items"]) + "</ul>"
            LectureTopic.objects.create(lecture=holder, section=sec, text=t["text"][:300], content=body, order=k)
        rows.append([f"Lecture {L['no']}"] + [t["text"].split(" — ", 1)[1] for t in L["topics"]])
    Sheet.objects.update_or_create(course=course, defaults={"headers": ["Lecture"] + plan["books"], "rows": rows})


def _decks(apps, course, nos):
    LectureDeck = apps.get_model("core", "LectureDeck")
    for no in nos:
        b = f"{no:02d}".translate(BN)
        for lang, title, ftitle in (
            ("bn", f"ক্লাস {b}", f"ক্লাস {b} - মহিলাদের কোর্স"),
            ("en", f"Class {no:02d}", f"Class {no:02d} - Adult Quran Course (Women)"),
        ):
            for aud, suffix, tail, fsuffix in (
                ("teacher", "", "", ""),
                ("student", "-student", " · আমার অনুশীলন" if lang == "bn" else " · My Practice",
                 " - ছাত্রী" if lang == "bn" else " - Student"),
            ):
                path = os.path.join(SEED, f"adult-women-class-{no:02d}-{lang}{suffix}.pptx")
                if not os.path.exists(path):
                    continue
                data = open(path, "rb").read()
                LectureDeck.objects.update_or_create(
                    course=course, no=no, audience=aud, lang=lang,
                    defaults={"title": title + tail, "filename": f"{ftitle}{fsuffix}.pptx",
                              "size": len(data), "data": data})


def forwards(apps, schema_editor):
    Course = apps.get_model("core", "Course")
    course = Course.objects.filter(name__iexact=WOMEN).first()
    if course is None:
        return
    _plan(apps, course)
    _decks(apps, course, NOS)


class Migration(migrations.Migration):
    dependencies = [("core", "0111_lecturedeck_lang")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
