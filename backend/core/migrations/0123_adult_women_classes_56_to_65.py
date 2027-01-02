"""মহিলাদের কোর্স — ক্লাস ৫৬–৬৫-এর স্লাইড ও তাদের Drive লিংক (মালিকের অনুমোদন: "হ্যাঁ, ক্লাস ৫৬–৬৫ বানাও")।

• ক্লাস ৫৬–৬৫: বাংলা ও ইংরেজি, উস্তাদের (অ্যানিমেশনসহ) ও ছাত্রীর — 40টি স্লাইড, 0112/0117-এর মতোই বসে।
• লিংক: মালিকের Drive-এর সেই একই মহিলাদের কোর্স/Slides/{বাংলা,English} ফোল্ডার (লিংকে সবাই খুলতে পারে)।
  প্লেয়ার আগে Drive-এর ফাইল খোলে, না পেলে অ্যাপের কপি। আগের ক্লাস ছোঁয়া হয় না। আবার চালালে কিছু দ্বিগুণ হয় না।
"""
import importlib

from django.db import migrations

s0112 = importlib.import_module("core.migrations.0112_adult_women_plan_and_classes_1_to_5")
D = "https://drive.google.com/file/d/{}/view?usp=sharing"
NOS = tuple(range(56, 66))
LINKS = [  # (ক্লাস, কার স্লাইড, ভাষা, Drive ফাইল আইডি)
    (56, "teacher", "bn", "1EKuH0Dd7NeWO6RN1pT4k1SHq2q8QZv_Y"),
    (56, "student", "bn", "1afspxLEW8ZbU2yvGnfEb-3FoRBrFLHjB"),
    (56, "teacher", "en", "1-gXbhLgcpWgVmBxED7GsqC9DuUknJjU-"),
    (56, "student", "en", "19SznHgeZh2kcNAlT_3JHlM5vBJRkpoKS"),
    (57, "teacher", "bn", "1EKnGjfD-Y5VegeClSaj-AcXBA_9oiZnL"),
    (57, "student", "bn", "1g_K6AsAfaPYGaibmmw_il4HDTCQEvWDF"),
    (57, "teacher", "en", "12spabTifkunHx4INLidgwsPxizD53yjK"),
    (57, "student", "en", "1DzeKsUSDiQEs9w36E_Iz4BfOKBj40xII"),
    (58, "teacher", "bn", "157nVHpMP3NEylcbzvhJwztapSrmu53E9"),
    (58, "student", "bn", "1LTVkKfWmsIAsVxalNpRLn-j3KcwvQlN5"),
    (58, "teacher", "en", "1TDnBU6DbOUIJLE9Yk7RZWAcGIoIsVEsh"),
    (58, "student", "en", "1qZJnncijzyeDZdrQay-5Z0S1AYFBuoel"),
    (59, "teacher", "bn", "1N5b_g3-FLC6a9BP4jDfKwGxEDTxGfOhF"),
    (59, "student", "bn", "1v4o2CGrdya5lSpVPPf_n9TJ4x1mQPlfu"),
    (59, "teacher", "en", "1nxnSvfOIi8qTgQ6eZzEwlhQica2-HY-p"),
    (59, "student", "en", "1Xw3ARCXqWPl43WJixHKxsdSaTgDeLXNX"),
    (60, "teacher", "bn", "1L_utBBxKE1FrNDmQ3L6FgaTR-3nhAzrX"),
    (60, "student", "bn", "1qCaNYLxqqPWmDXlC2zTZm0FkTFHGhVUq"),
    (60, "teacher", "en", "1kgESgDaSLLa56ujxj9vI7AvwJ0u8ViS4"),
    (60, "student", "en", "1aZlWHn_uanu7YbLPfXeavTg09u2fu9iJ"),
    (61, "teacher", "bn", "1L2m_RWgzFbKI0IJDyswoYO4gegcS08nv"),
    (61, "student", "bn", "1kQQ3AQlZOAB7LNrDFNgjJsk9_b6sU5rq"),
    (61, "teacher", "en", "1DeHHhzcjkD2t7zHdyDHqQtbw4TOf2JGy"),
    (61, "student", "en", "15DihRBqXqJuokG1K1dcQwOcQQW626tD0"),
    (62, "teacher", "bn", "1UxY-cSq-ySAz8aemuup--9q5HnZ7-8JA"),
    (62, "student", "bn", "1IPHh_oYQSEFVCNNKcwJnJFe_KfDNwd0t"),
    (62, "teacher", "en", "1OQyRtrY0fIeMGZbTCi3sLYoaRbGOCfJq"),
    (62, "student", "en", "1s7Y5wEfRXRBbhPeUgNAnNJrkcaVst2kn"),
    (63, "teacher", "bn", "1y2gCW0k5QH6Qw1X1Q2xht1fflcPhfDW3"),
    (63, "student", "bn", "1U3L55Ui2gruPtSYL2h6okVqQQIsirqRo"),
    (63, "teacher", "en", "1YGYUxLjJIeuT8O82cFD8UV4zuBZ2kBo_"),
    (63, "student", "en", "1TA1ll80xDmRSwQ2BN0o3PpjxoMkEQu70"),
    (64, "teacher", "bn", "1gEqfQMHjh66th0Z8CnMm2fBQRxcwM9Bn"),
    (64, "student", "bn", "1B6qWVIod_bxpa4pcjuVaf6F0X2eXru4D"),
    (64, "teacher", "en", "1zLfUSWMkebI7tJI7Ps_l5HXlnycmzcrX"),
    (64, "student", "en", "1HHwQFZRcX6U8aEKSB4AEZjxMLbhH7SCp"),
    (65, "teacher", "bn", "1QYYOc4n_DnEzCh8-S3VpuWMR35nUdGfv"),
    (65, "student", "bn", "1wvINehufP9MpxkPT8UDJ33ByP62-P30y"),
    (65, "teacher", "en", "1BW1ATlbM4cMloi0KSlyKtorLOONLyAvU"),
    (65, "student", "en", "16HqJywHgn2kSx24CMMZtUhsxabf8-I61"),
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
    dependencies = [("core", "0122_adult_women_classes_46_to_55")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
