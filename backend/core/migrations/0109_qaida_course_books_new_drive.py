# -*- coding: utf-8 -*-
"""দুই বাচ্চাদের কোর্সের বই মালিকের নতুন Drive ফোল্ডার থেকে (মালিকের নির্দেশ, ২০২৬-১২-২৮:
"এ লিংক থেকে লোকেশন কর, আগেরটা বাদ দাও, এ লিংক থেকে খুলবে")। বইগুলো এখন ফোন-মাপের নতুন সংস্করণ।

- Easy Noorani Qaida Course → ফোল্ডার 1SgJCeIMfzHe0nEIz1XDEy-KBQfNG9nNf / PDF (1KLT3uFnyuy9IPSTT1I9l-rxvK0deOgaX)
- Noorani Qaida Course      → ফোল্ডার 1pWNaGfgI0ixAf7MG3cSF6o5WH3bJSoVk / PDF (1pHwr_tfw4z1hYTGHABAT7_gUvn9zM0sD)

প্রতিটি বইয়ের লিংক নতুন ফাইলে বদলায় — নাম মিলে গেলে, অথবা কোনো বইয়ে আগের কোনো Drive আইডি
(0050/0053/0054/0086) থাকলে। নতুন বই: My Wudu and My Salah — Hanafi (Ages 4-6)।
একই বইয়ের অন্য নামের পুরনো কপি (যেমন "—"-এর বদলে "-") কোর্স থেকে সরে যায় (বই মোছা হয় না)।
কোর্সে পরিচালকের নিজে যোগ করা অন্য বই সরানো হয় না।"""
import importlib
import re

from django.db import migrations
from django.db.models import Q

D = "https://drive.google.com/file/d/{}/view?usp=sharing"

# (নাম, নতুন Drive আইডি, কেবল শিক্ষকদের জন্য, আগের Drive আইডিগুলো)
EASY = [
    ("Easy Noorani Qaida — Step One (Ages 4-6)", "1Pt7S0k_hvb5jcr1XuIWNwO1Wd3JJH3TQ", False,
     ["1HVw52fbLNw4efomhzQs6Mega2Z_9ikAh", "1CptHq8Ptbxne6Trqqk-gWbeS8TzIgGeQ"]),
    ("Memorized Surah — My First Surahs (Ages 4-6)", "1m36VeLigBmiv53Rsg5jOwops_4o8bomN", False,
     ["14DMrHdz0JkHwXeJ_zMc5518-isP9Aldb", "1xusvBOkMC2QvY2eNjJYayc83C0y7JWE-"]),
    ("Islamic Duas, Manners and Values (Ages 4-6)", "1CM55E_toAGXdVZged3qmHq0u9CsKa5G-", False,
     ["1jC3Kg4et2fBquOxJDA7alG_Mcy1RMwXO", "16tmoiwTRzMNSjb_6yKedfY6yVwNL9GgI"]),
    ("My Salah Duas — Hanafi (Ages 4-6)", "1iQSDE_HByldLXmMw5fTIP7t4dajQ2-aZ", False,
     ["1wxvJEa6kMib0FfwCC0rTDxYz8CbuPfJx"]),
    ("My Wudu and My Salah — Hanafi (Ages 4-6)", "1IfLrO4yEJOM1yJzYa3a1LKOJkQbu4t78", False, []),
    ("My First Arabic Writing Book (Ages 4-6) — print on A4", "1bSObdeNqQ5lwfxu1As_MHIP2HHznRRaz", False,
     ["1iUjpFQtn8WBXT4SKXrXMPL1c75imYymd", "1ZDnqchmFuyHP0y4EnleL41IMn3E__2FO"]),
    ("Teacher Guide — Memorized Surah Techniques (Teachers only)", "138FCd_vM4APJoJBltk1-9dTRnIsn1JaJ", True,
     ["1BAg3q20mRs7dobWcLQvTvn2w9WjdVoi0", "1Hz58G_076aBElKQVdOe6n5jOxic0av_G"]),
    ("Teacher Guide — Teaching Arabic Writing on Zoom (Teachers only)", "1wlh3o_B4oqBk4LH_5FFA_YvvcyDCsBdL", True,
     ["1FZaPRyRHYVryBDFKsJVEgoqDHMB_tqx4", "1lVO38Ievd4XwA34SE85ypGwqtInyEfv_"]),
]
NOORANI = [
    ("Easy Noorani Qaida — Step 02 (Ages 7-12)", "1B1IIJ4tpmK3gt4uKgyBtvm7ZNDDp3ZiG", False,
     ["1uRLLtc8G8FSmBfNRE3jZ2lZrnmnWozZL"]),
    ("Memorized Surah — Az-Zalzalah to An-Nas (Ages 7-12)", "1Do3ORL49ZwevNLLzaOXADielrf8CyR2r", False,
     ["1g7vWJDGG5BrOKU9c4gGzDxTMsxo07ybi"]),
    ("Tajweed and Makhraj (Ages 7-12)", "1r3_QJ226zJHZY5f5e60865d5KPgVwsxK", False,
     ["1vVuWe_5W1sWXA0M7IEiaN7d8wM6O4B3e"]),
    ("Islamic Duas, Manners and Values (Ages 7-12)", "1emP7bz5Xj9GppBmdsTDjsDwGPrRRrXQc", False,
     ["1y2D04oSyYqCotK7O3XzciyC_pFJ_PWqb"]),
    ("My Arabic Writing Book — Step 2 (Ages 7-12) — print on A4", "1VpDr_O8Oyz6aMMbUzWBPNchbTaTbrBYe", False,
     ["1ScpJKq7jiTBzBWItQSK5SPr2NKq2lzhV"]),
    ("Teacher Guide — Memorized Surah (Ages 7-12) (Teachers only)", "1i_Ea4OkK-WQkxkgJxIv4ow0lIrHJZsiq", True,
     ["1xpgQ_eKcf2uuz4k0TtsWIhJ-k7sW8nOd"]),
    ("Teacher Guide — Arabic Writing Step 2 (Ages 7-12) (Teachers only)", "1b-oMe4ouUgJhRoUZa3wLdOuroFXRpk_W", True,
     ["1E9pxtNUTjjglFmTgw2eG92-q58hmAiGO"]),
]


def _key(name):
    """একই বই কিনা — ড্যাশ, ফাঁকা আর "(Teachers only)" / "print on A4" বাদ দিয়ে তুলনা"""
    k = re.sub(r"[^a-z0-9]+", " ", str(name).lower())
    return re.sub(r"\b(teachers only|print on a4)\b", " ", k).split()


def _apply(AcademicBook, course, books):
    keep = []
    for name, fid, staff, old in books:
        link = D.format(fid)
        q = Q(name=name)
        for o in old:
            q |= Q(file__contains=o)
        AcademicBook.objects.filter(q).update(file=link)  # আগের লিংক কোথাও থাকবে না
        book, _ = AcademicBook.objects.get_or_create(name=name, defaults={"file": link, "staff_only": staff})
        book.file, book.staff_only = link, staff
        book.save()
        keep.append(book.id)
        if course is not None:
            course.books.add(book)
    if course is None:
        return
    keys = [_key(n) for n, *_ in books]
    for b in course.books.exclude(id__in=keep):
        if _key(b.name) in keys:   # একই বইয়ের পুরনো কপি
            course.books.remove(b)


def forwards(apps, schema_editor):
    Course = apps.get_model("core", "Course")
    AcademicBook = apps.get_model("core", "AcademicBook")
    easy = Course.objects.filter(name__iexact="Easy Noorani Qaida").first() \
        or Course.objects.filter(name__icontains="easy").first()
    noorani = importlib.import_module("core.migrations.0082_noorani_qaida_course_plan").noorani_course(Course)
    _apply(AcademicBook, easy, EASY)
    _apply(AcademicBook, noorani, NOORANI)


class Migration(migrations.Migration):
    dependencies = [("core", "0108_adult_quran_course_books")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
