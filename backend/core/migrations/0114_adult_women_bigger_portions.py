"""মহিলাদের কোর্স — বড় অংশের নতুন পরিকল্পনা আর ক্লাস ১–৫-এর নতুন স্লাইড (মালিকের নির্দেশ, ২০২৭-০১-০২)।

মালিক চেয়েছেন প্রতিটি বিষয়ে বড় অংশ, বই থেকে বেশি পড়া:
দুআ, সালাত ও মাসআলার অংশ প্রায় ১.২৫ গুণ বড়। নতুন পড়া আগে আসে, প্রতি ৩ অংশ পরে পুনরাবৃত্তি,
আর পুনরাবৃত্তির দিনগুলো শেষে। উৎস সেই একই md → plan_seed/adult_women_plan.json।

• Lesson Plan: টপিক জায়গাতেই বদলায় ("Lecture N"-এর ১ম…৪র্থ টপিকের লেখা ও বিবরণ)। কোনো টপিক
  মোছে না, তাই শিক্ষার্থীর টিক থাকে। পরিচালকের যোগ করা বাড়তি টপিকও থাকে। না থাকা হেডিং বা টপিক নতুন বসে।
• Syllabus টেবিল নতুন পরিকল্পনা অনুযায়ী।
• স্লাইড: ক্লাস ১–৫, বাংলা ও ইংরেজি, উস্তাদের (অ্যানিমেশনসহ) ও ছাত্রীর, নতুন ফাইল দিয়ে বদলায় (0112-এর মতোই)।
"""
import html
import importlib
import json
import os

from django.db import migrations

s0112 = importlib.import_module("core.migrations.0112_adult_women_plan_and_classes_1_to_5")


def _body(items):
    return "<ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in items) + "</ul>"


def _update_plan(apps, course):
    Lecture = apps.get_model("core", "Lecture")
    LectureTopic = apps.get_model("core", "LectureTopic")
    LessonSection = apps.get_model("core", "LessonSection")
    Sheet = apps.get_model("core", "CourseSyllabusSheet")
    if not os.path.exists(s0112.PLAN):
        return
    plan = json.load(open(s0112.PLAN, encoding="utf-8"))
    holder = Lecture.objects.filter(course=course).order_by("id").first() \
        or Lecture.objects.create(course=course, no=1, title="দারস তালিকা")
    rows = []
    for L in plan["lectures"]:
        name = f"Lecture {L['no']}"
        sec = LessonSection.objects.filter(course=course, is_trial=False, name=name).first() \
            or LessonSection.objects.create(course=course, name=name, order=L["no"], is_trial=False)
        have = list(LectureTopic.objects.filter(section=sec).order_by("order", "id"))
        for k, t in enumerate(L["topics"]):
            text, body = t["text"][:300], _body(t["items"])
            if k < len(have):
                tp = have[k]
                if (tp.text, tp.content) != (text, body):
                    tp.text, tp.content = text, body
                    tp.save(update_fields=["text", "content"])
            else:
                LectureTopic.objects.create(lecture=holder, section=sec, text=text, content=body, order=k)
        rows.append([name] + [t["text"].split(" — ", 1)[1] for t in L["topics"]])
    Sheet.objects.update_or_create(course=course, defaults={"headers": ["Lecture"] + plan["books"], "rows": rows})


def forwards(apps, schema_editor):
    Course = apps.get_model("core", "Course")
    course = Course.objects.filter(name__iexact=s0112.WOMEN).first()
    if course is None:
        return
    _update_plan(apps, course)
    s0112._decks(apps, course, s0112.NOS)


class Migration(migrations.Migration):
    dependencies = [("core", "0113_adult_course_books_shared_links")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
