"""মহিলাদের কোর্স — ক্লাস ৩৬–৪৫-এর স্লাইড ও তাদের Drive লিংক (মালিকের অনুমোদন: "হ্যাঁ, ক্লাস ৩৬–৪৫ বানাও")।

• ক্লাস ৩৬–৪৫: বাংলা ও ইংরেজি, উস্তাদের (অ্যানিমেশনসহ) ও ছাত্রীর — 40টি স্লাইড, 0112/0117-এর মতোই বসে।
• লিংক: মালিকের Drive-এর সেই একই মহিলাদের কোর্স/Slides/{বাংলা,English} ফোল্ডার (লিংকে সবাই খুলতে পারে)।
  প্লেয়ার আগে Drive-এর ফাইল খোলে, না পেলে অ্যাপের কপি। আগের ক্লাস ছোঁয়া হয় না। আবার চালালে কিছু দ্বিগুণ হয় না।
"""
import importlib

from django.db import migrations

s0112 = importlib.import_module("core.migrations.0112_adult_women_plan_and_classes_1_to_5")
D = "https://drive.google.com/file/d/{}/view?usp=sharing"
NOS = tuple(range(36, 46))
LINKS = [  # (ক্লাস, কার স্লাইড, ভাষা, Drive ফাইল আইডি)
    (36, "teacher", "bn", "1fMDxxsaKE3IiidXVl_BjhQcCwyQ6KRMo"),
    (36, "student", "bn", "18VEdIQSJX_qHTmHynm6jn-tF7dCuwsT3"),
    (36, "teacher", "en", "1t6y44K-HKPMJkHemM0VSYVzAWGjNTwrC"),
    (36, "student", "en", "1lIbRrsz5YZWxFloiWgXy3LMntTLSmsIK"),
    (37, "teacher", "bn", "1SM9cs2_aa-df7MzQQbIW7HCNlTlKLb8R"),
    (37, "student", "bn", "1wETYdZJQsTtrEBmvzxEzRH7Lr-6iL_1s"),
    (37, "teacher", "en", "1sU3od-DiN3eIo9_M3Kjl38PusV5nHWRQ"),
    (37, "student", "en", "1NSzsIkXNJk9kZJweucvJ6DPRr_2I-T2u"),
    (38, "teacher", "bn", "1WSMsJGnu1hIDy9bRqy1mq6g8WwYfO9wG"),
    (38, "student", "bn", "1BjOBSKFGrg2bolD41nu5FWUakDpWdwHK"),
    (38, "teacher", "en", "1rdvf3RVfqBXZY6tASNPIVOvXDqyN6Tu_"),
    (38, "student", "en", "1GWTkULdVdJd6PDQYCL8nJJhFRBTGTlRo"),
    (39, "teacher", "bn", "1KC9lX7qj5obOo1NozqGOM7GhOcluD_7H"),
    (39, "student", "bn", "1ZlCLZ5phVNRW3EGPM3MJreWOlKtaHAvl"),
    (39, "teacher", "en", "1yUYPKKmrPDKzLf7qxoRy89QwVoz4SuME"),
    (39, "student", "en", "1Mze48jWNvwwFjiFHwBXzhKMayfRvCFd7"),
    (40, "teacher", "bn", "1wxUDQ503Iq36i3LLbY3XFvj0ucNUwqcd"),
    (40, "student", "bn", "1AIWZgUva15Q-05X_Gj6U3iSr95unx3X2"),
    (40, "teacher", "en", "1C3JQEpuD80wSug5htLsZtjF5PNRp_7dz"),
    (40, "student", "en", "1D6Stawk3HoFB1Gp7_SNFdIRwaP0ihk1q"),
    (41, "teacher", "bn", "1r6Z9bzrcMOpphRs0KYk5sSZrFDohoBwl"),
    (41, "student", "bn", "1QhfslB54Zr2SFwX8MCDNFWhxujH69Y56"),
    (41, "teacher", "en", "1F-nv4sujoxSQnP2TrzyWNB4fnvfyaA3I"),
    (41, "student", "en", "1LMgz_Fo9JOqQbHhQiLghGaYvjNPlqg94"),
    (42, "teacher", "bn", "1IjumLYgjFIBzLKPmt5C3h-A6z_BZor17"),
    (42, "student", "bn", "1Tw9YNonPn-edWPYDXTo6w371lV5Gb5uL"),
    (42, "teacher", "en", "1sqULquBhLM3FeFDVT56un7OpSg2hUGAl"),
    (42, "student", "en", "1cPWdA9g5MZL66FkEQVH1Mmp7GkKDQdoF"),
    (43, "teacher", "bn", "1GAZLsVKHELlRMoSUQunP41VcL1sc-5TD"),
    (43, "student", "bn", "1v0qgmQ6XHVs9VFBb8atNIIZDW4-Duh81"),
    (43, "teacher", "en", "1QkmZPbNZoK_MNM5NoUN403swI_gu0MRw"),
    (43, "student", "en", "1AIR05spl0O-cLVYJ6GXTqrg6ALk9aPcy"),
    (44, "teacher", "bn", "1hTTTXHOVeGqJRI4bnxheF6zXBLEPVbEO"),
    (44, "student", "bn", "1MuycUkKa7hcAlF9pAGxnW6t71iIF6ZUL"),
    (44, "teacher", "en", "1-dJqEBA9F48gH9XzkMpioaHH8Hfqob9C"),
    (44, "student", "en", "1k0lKEl1chc5p7cLM7ALt30ALroaw-tOY"),
    (45, "teacher", "bn", "1yqOvmt5RbK6PXI9-RjzrssMd_mkHHTco"),
    (45, "student", "bn", "1nD6Yz_qLLWrQ2ptm44r6GVJrMQWAasOr"),
    (45, "teacher", "en", "1HKje1kaREw9DTVGhldWhIkjzXJhFQyMg"),
    (45, "student", "en", "1I9H4NcZEde98o8BTYOK8tnRf7Z_dL_Da"),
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
    dependencies = [("core", "0120_missed_classes_and_makeups")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
