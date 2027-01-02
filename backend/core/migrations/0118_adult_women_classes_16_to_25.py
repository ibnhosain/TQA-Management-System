"""মহিলাদের কোর্স — ক্লাস ১৬–২৫-এর স্লাইড ও তাদের Drive লিংক (মালিকের অনুমোদন: "হ্যাঁ, ক্লাস ১৬–২৫ বানাও", ২০২৭-০১-০২)।

• ক্লাস ১৬–২৫: বাংলা ও ইংরেজি, উস্তাদের (অ্যানিমেশনসহ) ও ছাত্রীর — ৪০টি স্লাইড, 0112/0117-এর মতোই বসে।
• লিংক: মালিকের Drive-এর সেই একই মহিলাদের কোর্স/Slides/{বাংলা,English} ফোল্ডার (লিংকে সবাই খুলতে পারে)।
  প্লেয়ার আগে Drive-এর ফাইল খোলে, না পেলে অ্যাপের কপি। ক্লাস ১–১৫ ছোঁয়া হয় না। আবার চালালে কিছু দ্বিগুণ হয় না।
"""
import importlib

from django.db import migrations

s0112 = importlib.import_module("core.migrations.0112_adult_women_plan_and_classes_1_to_5")
D = "https://drive.google.com/file/d/{}/view?usp=sharing"
NOS = tuple(range(16, 26))
LINKS = [  # (ক্লাস, কার স্লাইড, ভাষা, Drive ফাইল আইডি)
    (16, "teacher", "bn", "1U_PA5kutP5-_DojzUWEPk4mUUDGkoo75"),
    (16, "student", "bn", "1D2fyAKBWrVq-p1_g5Uno-N-JPQsJ7At9"),
    (16, "teacher", "en", "1LXV9i6zZUGbZL-1aLBhi4GxkBpS5dwY3"),
    (16, "student", "en", "1nWN4JDeV8_yquYSms0a0dzlNe2Azz7nU"),
    (17, "teacher", "bn", "12UBwR4-o3JD3UJgtAw7cXVYCFJvaywdd"),
    (17, "student", "bn", "18oWswn2LQ853lL1hegyVruhwPZJRqruY"),
    (17, "teacher", "en", "11xxdCYn5yyyLFE9TFHLfwV9tLBWYp1vu"),
    (17, "student", "en", "1Fj7lwXJAfZZ_o_FnJxLl3fgvTWohBZ5I"),
    (18, "teacher", "bn", "1XGCy5wtuQmVJ8libQ7-JMHtWpoNYcTvS"),
    (18, "student", "bn", "17l-vqTIFh4QvYUM3VnF_WRF6ocIzjyms"),
    (18, "teacher", "en", "1zSt3V_2EpQxVMpcM-KcbXyP6Qgx7nrQE"),
    (18, "student", "en", "1Wx5Jjml9K_K6amPMRfm9vEI-6aQdu4Sk"),
    (19, "teacher", "bn", "1yjYig234935G3MrJzpZwJD8pDcFFpklh"),
    (19, "student", "bn", "1xr9F6ZLCFoyVv6g1oAQ1Y86q9hmee35a"),
    (19, "teacher", "en", "1isnS6qNXf6uB4L-UCQlEMiYVX3__8IW7"),
    (19, "student", "en", "1FMnRuz3d282me0jUnBtZ5Fa79b4uw9vF"),
    (20, "teacher", "bn", "1KDY1ZlUGe2mnL8yywUFL69GFtity2Rws"),
    (20, "student", "bn", "1lhbAcx3_UIzBdenPmJ4PDXcqx3CnZZCH"),
    (20, "teacher", "en", "1w-mNPdYPIFBMQeln3WPiwoUg2dGzYHzF"),
    (20, "student", "en", "1KitZ87qu7k7YZVyXsdNI2ZS4mTzkWJc_"),
    (21, "teacher", "bn", "1qy0vKIsI2Lvg2iPPxMohnttg41EzARXM"),
    (21, "student", "bn", "12wl0p1EEDlODryr8w9yN6e6o_6Xk9HTK"),
    (21, "teacher", "en", "1bZODUXyvcdGUudKVV_nDSTTdLAP7aRgO"),
    (21, "student", "en", "1-SeI-UuQtRDsozvTacGha4yBeDgRWVoz"),
    (22, "teacher", "bn", "1q4vjLmC52_w9BfpGNR7BMsB42Xy5sEev"),
    (22, "student", "bn", "1FbOyI3AzyhWYSO3Mm4afMPKl3-_znE8s"),
    (22, "teacher", "en", "1TY0bCK7Okhk3vac4sVLYPyIsZ5AHMRWw"),
    (22, "student", "en", "1jNWmn48d7340fOd4NzdCKKKCqVNwGX1M"),
    (23, "teacher", "bn", "1cuHdbZ8c6N_2bBzlQdDXQIDFyBR_GqXA"),
    (23, "student", "bn", "12PnBOuyGOeZXQz9RpPxTMpx0ujvb75tK"),
    (23, "teacher", "en", "1noSJ0jd_g8fEo43nYnphfcfdRqHydEpl"),
    (23, "student", "en", "1XYrqj33_MuM3adsOPJAY0hdav03n9GoO"),
    (24, "teacher", "bn", "1olAkdupgsOZD904T0NyZyx993cTut4Ce"),
    (24, "student", "bn", "1NXw0VVvbw2CgI2l1ZRts5tmB9rMGOwRo"),
    (24, "teacher", "en", "1xEoW-cVngJ5Oij6mNKySwUkNhrt5Tip0"),
    (24, "student", "en", "1FJkqZy_uvmoRCrDH58CT-jtaWI6UObL1"),
    (25, "teacher", "bn", "1N-Z2uvWmBAhEw3FgfJ9KW6euNB2thhbz"),
    (25, "student", "bn", "1pnnHimoj6BP0Lu6ntjCBEaNtfaGLC-EM"),
    (25, "teacher", "en", "1DKw_ESJ7TPfukbeeWWzdsJ2StGTh8usl"),
    (25, "student", "en", "1WmDgk6Y1vr1RfP1vX6SGUPbzL106zNE-"),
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
    dependencies = [("core", "0117_adult_women_classes_6_to_15")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
