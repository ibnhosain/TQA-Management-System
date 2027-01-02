"""মহিলাদের কোর্স — ক্লাস ১০৬–১০৮-এর স্লাইড ও তাদের Drive লিংক (মালিকের অনুমোদন: "মহিলাদের কোর্সের সব নতুন ক্লাস যাচাই করে অ্যাপে তুলে দিও")।

• ক্লাস ১০৬–১০৮: বাংলা ও ইংরেজি, উস্তাদের (অ্যানিমেশনসহ) ও ছাত্রীর — 12টি স্লাইড, 0112/0117-এর মতোই বসে।
• লিংক: মালিকের Drive-এর সেই একই মহিলাদের কোর্স/Slides/{বাংলা,English} ফোল্ডার (লিংকে সবাই খুলতে পারে)।
  প্লেয়ার আগে Drive-এর ফাইল খোলে, না পেলে অ্যাপের কপি। আগের ক্লাস ছোঁয়া হয় না। আবার চালালে কিছু দ্বিগুণ হয় না।
"""
import importlib

from django.db import migrations

s0112 = importlib.import_module("core.migrations.0112_adult_women_plan_and_classes_1_to_5")
D = "https://drive.google.com/file/d/{}/view?usp=sharing"
NOS = tuple(range(106, 109))
LINKS = [  # (ক্লাস, কার স্লাইড, ভাষা, Drive ফাইল আইডি)
    (106, "teacher", "bn", "1MnrDCgGaX3ZjIzK1ZMBqzYl_w0DDn2Vc"),
    (106, "student", "bn", "1i3Ov3I-hAW4TIoLNcYOoqJOUa548tHHQ"),
    (106, "teacher", "en", "132jRRMQx0bqkBey_DUYivU37oeE9BCaP"),
    (106, "student", "en", "1pg-YzkZ35mPrRBezni3FnCOipdeztNN6"),
    (107, "teacher", "bn", "1_nSkiHKnZq9ttjQ1RTCnepvHlGtBp1y5"),
    (107, "student", "bn", "1jp-TFnQU_oZj5hTkad-xikQmZYtdz3Au"),
    (107, "teacher", "en", "1TRuhyjj2c5q8nkdvHsnF_EZT71cI9wvH"),
    (107, "student", "en", "1CDyjLwRzGQY2NlgNf5Io6rpN4yfneZPR"),
    (108, "teacher", "bn", "1ANq_H19nq7KBnax-crg8Zh1rkL_RXYsP"),
    (108, "student", "bn", "156koH5xNti6j9_c2eqoBw0-dUJe3UT7X"),
    (108, "teacher", "en", "1e1KmM5HlgoP7AKoEQQkxJf79nXpmFoyD"),
    (108, "student", "en", "1D8RX96wD4R4ZaeeH7pCOfDhbTDwPzaVG"),
]


def forwards(apps, schema_editor):
    Course = apps.get_model("core", "Course")
    LectureDeck = apps.get_model("core", "LectureDeck")
    course = Course.objects.filter(name__iexact=s0112.WOMEN).first()
    if course is None:
        return
    s0112._decks(apps, course, NOS)
    for no, aud, lang, fid in LINKS:
        LectureDeck.objects.filter(course=course, no=no, audience=aud, lang=lang).update(link=D.format(fid))


class Migration(migrations.Migration):
    dependencies = [("core", "0127_adult_women_classes_96_to_105")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
