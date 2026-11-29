"""Easy Noorani Qaida — দিনে একটিই নতুন দুআ (মালিকের নির্দেশ, ২০২৬-১১-২৯)।

"এত ছোট বাচ্চা এক দিনে ২টা মুখস্থ করতে পারবে না" — যে দিনগুলোতে দুটি নতুন দুআ ছিল, দ্বিতীয়টি পরের দিনে
গেছে, সেদিনের আদব বা গল্পের সাথে। খাবারের শুরুর দুআ আর ভুলে গেলে দুআ একই স্লাইডে (লেকচার ২)।
সানা পুরোটা লেকচার ২-এ (শেষ টুকরো "وَلَا اِلٰهَ غَيْرُكَ" সহ); নামাজের পর আস্তাগফিরুল্লাহ আর আনতাস সালাম আলাদা দিনে।
স্লাইডের ভেতরের লেখা বদলায়নি — কেবল কোন স্লাইড কোন দিনে, সেটা।

• বদলানো ৪৫টি লেকচারের উস্তাদের ও শিক্ষার্থীর স্লাইড deck_seed/ থেকে নতুন করে বসে (শিরোনাম আগের মতোই থাকে)।
• Lecture Plan-এর "Duas & Manners" ও "My Salah Duas" টপিক জায়গাতেই বদলায় — মোছা হয় না, তাই শিক্ষার্থীর টিক অক্ষত।
• Syllabus টেবিল নতুন তালিকায়; লেকচার ২-এর নোট ও স্লাইডের টপিক-তালিকা নতুন লেখায়।
তালিকার উৎস: Books/_একাডেমিক-বই-টুলস/slides/course_plan.py (ONE_DUA, SALAH_ONE) → plan_seed/easy_qaida_plan.json
"""
import html
import json
import os

from django.db import migrations

CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = os.path.join(CORE, "deck_seed")
PLAN = os.path.join(CORE, "plan_seed", "easy_qaida_plan.json")
NOTE = os.path.join(SEED, "easy-noorani-qaida-lecture-02-note.txt")
LECTURES = (2, 3, 4, 5, 6, 8, 9, 11, 12, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31,
            34, 35, 43, 44, 49, 50, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63)
TOPICS_02 = """Qaida — Open my heart dua + row 2: Haa, Kha, Dal, Dhal, Ra
Surah — Al-Fatihah verse 2
Duas & Manners — If I forget Bismillah (with Bismillah before eating)
Salah Duas — Thana, the whole dua
Writing — Warm-up: tall lines, boats, cups"""


def forwards(apps, schema_editor):
    Course = apps.get_model("core", "Course")
    LectureDeck = apps.get_model("core", "LectureDeck")
    LectureTopic = apps.get_model("core", "LectureTopic")
    LessonSection = apps.get_model("core", "LessonSection")
    Sheet = apps.get_model("core", "CourseSyllabusSheet")
    course = Course.objects.filter(name__iexact="Easy Noorani Qaida").first() or Course.objects.filter(name__icontains="easy").first()
    if course is None:
        return

    # ── স্লাইড ──
    for no in LECTURES:
        for aud, suffix, title in (("teacher", "", f"Day {no}"), ("student", "-student", f"Day {no} · My Practice")):
            path = os.path.join(SEED, f"easy-noorani-qaida-lecture-{no:02d}{suffix}.pptx")
            if not os.path.exists(path):
                continue
            data = open(path, "rb").read()
            fname = f"Lecture {no:02d} - Easy Noorani Qaida{' - Student' if suffix else ''}.pptx"
            d = LectureDeck.objects.filter(course=course, no=no, audience=aud).first()
            if d is None:
                LectureDeck.objects.create(course=course, no=no, audience=aud, title=title, filename=fname, size=len(data), data=data)
            else:
                d.data, d.size, d.filename = data, len(data), fname
                d.save(update_fields=["data", "size", "filename"])
    d2 = LectureDeck.objects.filter(course=course, no=2, audience="teacher").first()
    if d2 is not None:
        if os.path.exists(NOTE):
            d2.note = open(NOTE, encoding="utf-8").read().strip()
        d2.topics = TOPICS_02
        d2.save(update_fields=["note", "topics"])

    # ── Lecture Plan-এর টপিক — জায়গাতেই ──
    if not os.path.exists(PLAN):
        return
    plan = json.load(open(PLAN, encoding="utf-8"))
    for L in plan["lectures"]:
        if L["no"] not in LECTURES:
            continue
        sec = LessonSection.objects.filter(course=course, name=f"Lecture {L['no']}", is_trial=False).first()
        if sec is None:
            continue
        for t in L["topics"]:
            if t["book"] not in ("Duas & Manners", "My Salah Duas"):
                continue
            topic = LectureTopic.objects.filter(section=sec, text__startswith=t["book"] + " — ").first()
            if topic is None:
                continue
            topic.text = t["text"][:300]
            topic.content = "<ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in t["items"]) + "</ul>"
            topic.save(update_fields=["text", "content"])
    sheet = Sheet.objects.filter(course=course).first()
    if sheet is not None:
        sheet.rows = [[f"Lecture {L['no']}"] + [t["text"].split(" — ", 1)[1] for t in L["topics"]] for L in plan["lectures"]]
        sheet.save(update_fields=["rows"])


class Migration(migrations.Migration):
    dependencies = [("core", "0100_noorani_book_follow_up_parts")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
