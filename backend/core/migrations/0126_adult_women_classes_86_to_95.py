"""মহিলাদের কোর্স — ক্লাস ৮৬–৯৫-এর স্লাইড ও তাদের Drive লিংক (মালিকের অনুমোদন: "মহিলাদের কোর্সের সব নতুন ক্লাস যাচাই করে অ্যাপে তুলে দিও")।

• ক্লাস ৮৬–৯৫: বাংলা ও ইংরেজি, উস্তাদের (অ্যানিমেশনসহ) ও ছাত্রীর — 40টি স্লাইড, 0112/0117-এর মতোই বসে।
• লিংক: মালিকের Drive-এর সেই একই মহিলাদের কোর্স/Slides/{বাংলা,English} ফোল্ডার (লিংকে সবাই খুলতে পারে)।
  প্লেয়ার আগে Drive-এর ফাইল খোলে, না পেলে অ্যাপের কপি। আগের ক্লাস ছোঁয়া হয় না। আবার চালালে কিছু দ্বিগুণ হয় না।
"""
import importlib

from django.db import migrations

s0112 = importlib.import_module("core.migrations.0112_adult_women_plan_and_classes_1_to_5")
D = "https://drive.google.com/file/d/{}/view?usp=sharing"
NOS = tuple(range(86, 96))
LINKS = [  # (ক্লাস, কার স্লাইড, ভাষা, Drive ফাইল আইডি)
    (86, "teacher", "bn", "1arffAmF2a9x7aU7b8K_mXOKlw_RQmnN1"),
    (86, "student", "bn", "1G4H8X1lPRhLF_OJKb_92F-h1vFJEDz7p"),
    (86, "teacher", "en", "1slxEz5V9cEKXM7X0Trn8VSidnrpeI5ea"),
    (86, "student", "en", "1cYswfNFdWZp42RZf9GfAQBBCxyY4HFv-"),
    (87, "teacher", "bn", "16ry7H5mf5r49j9JQOfcTWqovfrkoNlXK"),
    (87, "student", "bn", "1NQ3ZbG_cUlDm87rIwDXiquxtnb30VyGL"),
    (87, "teacher", "en", "1yvfyY6TtDEjbEURUdJHFfCZ98d_gq_mG"),
    (87, "student", "en", "1RjxovqLQHuMM-6dQKj0Y5_I0DTxdwsR6"),
    (88, "teacher", "bn", "16j6l-B84p294NBiXRcayvcrvH_RxuQyB"),
    (88, "student", "bn", "1GhrhLbFSd84m9XOL-UmC6yngkAMGvX2S"),
    (88, "teacher", "en", "17OaSkTaY3E6EIjORLydDWSdWjBIo1IDC"),
    (88, "student", "en", "1h43legOHyqf-bdRVY7XweOFZldWLT3Pe"),
    (89, "teacher", "bn", "1suDKznkr9BUA73X5xY_iAkOJUGYDhpnn"),
    (89, "student", "bn", "1FiRixl2RM1KnP2oZoHgYzw0GJatmKJB6"),
    (89, "teacher", "en", "1lNTQQgeertLv-x4UU2bvFsHOuXBv6qVA"),
    (89, "student", "en", "1I5VVnHEk0udYmr-RWsJoKfvyu6DJnvPf"),
    (90, "teacher", "bn", "1enkSFClPcYpjoBUv4N8GhjJ-MQbLeDtT"),
    (90, "student", "bn", "1lV_yxPUV2AgBqo_Y8zYiHSyiRfVCKxCk"),
    (90, "teacher", "en", "1T-ALbwgkCSVcI0tciJZyCAaxWP2qkYHw"),
    (90, "student", "en", "1EB35MBSeE3PY4w1gUmt2tdMNXc49T7kp"),
    (91, "teacher", "bn", "1GbozS7By61cm6CX6M79YyGpW9EuB0gzJ"),
    (91, "student", "bn", "1TpSWGv7g-HQI3Gr9qtYTGQqRFd9nLlpD"),
    (91, "teacher", "en", "1ZZmoIzMYLboKIuxFu76GliPyqcYplxSC"),
    (91, "student", "en", "1RhMQMd4KKjvYHOcqoj4UptExgUptFlRp"),
    (92, "teacher", "bn", "11BtL8Sxi_d9Ve7UlnwF7Ab5-5O88ksKu"),
    (92, "student", "bn", "1ZKSMXR_0lFxdZCX9nCPpU78CaFdiENdW"),
    (92, "teacher", "en", "1u95aTCw2_Ogi8v4Kjwr5M9ZBtDTLiUop"),
    (92, "student", "en", "1mh7MFaxZvQ_vTChBXpeiQB3wkBVY2v9Q"),
    (93, "teacher", "bn", "1C533_YKWYPavOqrpj2-a4l5NeeGkZ7r8"),
    (93, "student", "bn", "12i4rQJcx0YLHwHjv_as486mRiBlRaSFA"),
    (93, "teacher", "en", "1Oi-vtEkqjKRPTkcHWSNHUW3lV44OSm69"),
    (93, "student", "en", "1lZXx5SK5pRlPm5kHyc0Od1AYIkchSac4"),
    (94, "teacher", "bn", "1WGE5mKQ4N6IhORnWICx39a8hCyVyg8P6"),
    (94, "student", "bn", "1iFQFxpmXEadFySZxHr2F5I6M6mhDKhWA"),
    (94, "teacher", "en", "1dikrmxuv8EBguwHYR4GyKkcYQR1ez7ua"),
    (94, "student", "en", "1bcS5cb4NpbgQd5BIttxff3Qa3cZyfybi"),
    (95, "teacher", "bn", "1WaI9T2BfF281xORm0DxYq3d1OPnnaZvo"),
    (95, "student", "bn", "1ByW9Io6t5lc9ugggJlmru7jHC7k3WNX1"),
    (95, "teacher", "en", "1xYdiaS7ZUghDJIA-v50Ltq1ZF7B4QrpN"),
    (95, "student", "en", "1cBlga52qTva9cZpqKConTcPTrr8azEmW"),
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
    dependencies = [("core", "0125_adult_women_classes_76_to_85")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
