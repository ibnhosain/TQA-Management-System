"""মহিলাদের কোর্সের প্রতিটি স্লাইডের সাথে তার Google Drive কপির লিংক (মালিকের নির্দেশ, ২০২৭-০১-০২)।

মালিকের Drive: Tarbiyatul_Quran_Academic_Books/Adult Quran Course/মহিলাদের কোর্স/Slides/{বাংলা,English}
(Slides ফোল্ডার 11BZrdvxHxSxF__hikyTF2RQIIT7SL8qS, লিংকে সবাই খুলতে পারে)। ফাইলগুলো deck_seed-এর
হুবহু কপি। পরে নতুন করে বানালে Drive-এ একই ফাইলের ওপর বসে, তাই আইডি একই থাকে।
লিংক থাকলে প্লেয়ার আগে Drive-এর ফাইল খোলে, না পেলে অ্যাপে রাখা কপি।
"""
from django.db import migrations

WOMEN = "Adult Quran Course (Women)"
D = "https://drive.google.com/file/d/{}/view?usp=sharing"
LINKS = [  # (ক্লাস, কার স্লাইড, ভাষা, Drive ফাইল আইডি)
    (1, "teacher", "bn", "10wKc8fnsJlP6dkyY6VGTlbklhMyroTcn"),
    (1, "student", "bn", "1IBF6QqFKp534gPxN6ELGR8BmdtKdais6"),
    (2, "teacher", "bn", "1W0uUaZVzYqgXpG00vQjTBwp9iEHZj8ve"),
    (2, "student", "bn", "1dbjM-5PWqHb4sMpZ3OEL3KhUs3OomFy-"),
    (3, "teacher", "bn", "1WbchWuUJaVqehgsNE3K37Q1O3rBzWTcJ"),
    (3, "student", "bn", "1HAvwDkibLW4kZJvsOfLjxtYh4VXy1CH6"),
    (4, "teacher", "bn", "1qHd6GHr2K6LBeZJYRHZLmLPkojm26N97"),
    (4, "student", "bn", "1WIcChV7TIDWEVoU7ffAN51hpyWyxLb1L"),
    (5, "teacher", "bn", "1PHtVANGtw_XP2WKltM5q3dBA8g-YST32"),
    (5, "student", "bn", "19QMeNK6MT1Pc7_gk3CD4kEsQhPT-lxbC"),
    (1, "teacher", "en", "1EDyiK370QBbRFPM2cAsYcq0jcz-kph7Z"),
    (1, "student", "en", "1jnTbvivIrt1LK-cTS5AnH_Y_P9xbSLWw"),
    (2, "teacher", "en", "1hvJ4E9tb22rKRirkd7qFjed8HUmKRzX7"),
    (2, "student", "en", "1ck2K3RT0xz6DOo5qh2koXjQDJcnoDjjq"),
    (3, "teacher", "en", "1as4jo6Yl4Ra2wrJOIYLi8LIhkY7_B-mL"),
    (3, "student", "en", "17nTRjwZG_rM1uR-PbVAbrCZC5Fw-77-t"),
    (4, "teacher", "en", "1zXGDglLRjvLeQ7r7mbsP9yG2fgXZ7RqZ"),
    (4, "student", "en", "1EcWq6mLIFI3B3KUBLYCcphxKQy574kst"),
    (5, "teacher", "en", "1UIcprJvA1d8PotH_giowIXE3yqkOqfR1"),
    (5, "student", "en", "1M0mr61NnjwWgzM0fbo_5UBXd5ZhAywYT"),
]


def forwards(apps, schema_editor):
    Course = apps.get_model("core", "Course")
    LectureDeck = apps.get_model("core", "LectureDeck")
    course = Course.objects.filter(name__iexact=WOMEN).first()
    if course is None:
        return
    for no, aud, lang, fid in LINKS:
        LectureDeck.objects.filter(course=course, no=no, audience=aud, lang=lang).update(link=D.format(fid))


class Migration(migrations.Migration):
    dependencies = [("core", "0115_lecturedeck_link")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
