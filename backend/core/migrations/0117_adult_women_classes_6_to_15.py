"""মহিলাদের কোর্স — ক্লাস ৬–১৫-এর স্লাইড ও তাদের Drive লিংক (মালিকের নির্দেশ: "বাকি স্লাইড গুলো বানাও … ও ড্রাইভ ও এপ এ
উঠানোর ব্যবস্থা কর", প্রতি ধাপে ১০টি ক্লাস, ২০২৭-০১-০২)।

• ক্লাস ৬–১৫: বাংলা ও ইংরেজি, উস্তাদের (অ্যানিমেশনসহ) ও ছাত্রীর — ৪০টি স্লাইড, 0112-এর মতোই বসে।
• ক্লাস ১–৫-এর অ্যাপে রাখা কপিও নতুন করা হয় (ছোটখাটো বিন্যাস ঠিক করা; Drive-এর আইডি ও স্লাইড সংখ্যা একই)।
• লিংক: মালিকের Drive-এর সেই একই মহিলাদের কোর্স/Slides/{বাংলা,English} ফোল্ডার (লিংকে সবাই খুলতে পারে)।
  প্লেয়ার আগে Drive-এর ফাইল খোলে, না পেলে অ্যাপের কপি। লিংক আগে থেকে থাকলে সেটাই বদলায়, কিছু দ্বিগুণ হয় না।
"""
import importlib

from django.db import migrations

s0112 = importlib.import_module("core.migrations.0112_adult_women_plan_and_classes_1_to_5")
D = "https://drive.google.com/file/d/{}/view?usp=sharing"
NOS = tuple(range(1, 16))
LINKS = [  # (ক্লাস, কার স্লাইড, ভাষা, Drive ফাইল আইডি)
    (6, "teacher", "bn", "1TvjaIzeFevHEevb2Ps5nxN0aNYp8uAv8"),
    (6, "student", "bn", "1m5f_7owvR2tBZizSTT832za9Ii4MrOi7"),
    (6, "teacher", "en", "1uGwu4ffjIBqlKuij3bRL8QaCVdUQTvd4"),
    (6, "student", "en", "1KT6AW06u91KPjxtUqjVHiCxCdU9PeKte"),
    (7, "teacher", "bn", "1rxfj9h6oGKoViUuTCXEg1e3ot1kLVYI9"),
    (7, "student", "bn", "14XN5jmg1DHoS6wzjydA_RmZjupCuXRts"),
    (7, "teacher", "en", "1RgdAb7YM0_SOBOYgf7wb9qsQp26HWkGK"),
    (7, "student", "en", "1Wy2sbw11kRTkOh1jwdY_fgU99DfVsyQ9"),
    (8, "teacher", "bn", "1YDLx1thAhUwPFJra4Zj9i_F2GoJCTHfx"),
    (8, "student", "bn", "17ABaQKrobQW1sb_I-9G3DEIZx7wuh1FA"),
    (8, "teacher", "en", "107RER6BALpDcFc-nK3N5HfkSPkeM7SCh"),
    (8, "student", "en", "1vxMT8s0_YwC_LlNvW4Q7W7ssi1sQT4Kj"),
    (9, "teacher", "bn", "11ljlQXKZQP-9Bf5yNM45mTl8UjRUTsMY"),
    (9, "student", "bn", "14Tk_2_zdrOAE2BdTAZsfQKrrgmGJ2vt9"),
    (9, "teacher", "en", "1ATn_7-o6lwGajrcvIBFq0ZWt-ZSz-RIT"),
    (9, "student", "en", "1JgAlb9ibk_rnh5B-mZKtuoioJAxSxzGL"),
    (10, "teacher", "bn", "1fg4T2Sr8urbkyuFZDz3_BtbG1PX5eRc5"),
    (10, "student", "bn", "1pWukeil_TmiqD8u6m24LZToHZF9yOqur"),
    (10, "teacher", "en", "1DCvGdNqY_YndUXGzECTRKrQZx_SY2TI9"),
    (10, "student", "en", "1DRHRuaa6Sq5Y7felEg3YI6ux5zGK25W4"),
    (11, "teacher", "bn", "1KairATOU4aX2zE9B9o3bgaCwtd-wNEEE"),
    (11, "student", "bn", "1nJHG-6pxkvoBjnYJzBF4HFuNE811oJ8I"),
    (11, "teacher", "en", "1nbsskSe5zUK-8qHanzWVgUJ6Ih4aVHOe"),
    (11, "student", "en", "1OdkwSv6c3ZH366hr7AqafWH-uEqmDqWn"),
    (12, "teacher", "bn", "1Q8eSb8cDxvN6IM2mcXpq5469vzF9ghfR"),
    (12, "student", "bn", "1dcWGVtdAcjpPGu-LcVkN2MwBk8BJ87yv"),
    (12, "teacher", "en", "1rdxHsZ9jObNvbPZMymjGfQg8I8kYc9tR"),
    (12, "student", "en", "1YJZmXrfTBvbqG2moNuOHsRIoZFWM_KRB"),
    (13, "teacher", "bn", "10W-hAUZ0hG9ESEYCSDbWoAoYJpubrWv5"),
    (13, "student", "bn", "1QCKd1PbbnVGKOdR5S_I35K-vdmka6Tx3"),
    (13, "teacher", "en", "1nFqkSddgMbd3LFfjMx7ZrXVDw3h3Uucf"),
    (13, "student", "en", "1G5yNX_5_bAN-YJsbGUNOuzuNEuMxmfcc"),
    (14, "teacher", "bn", "1Cy6AuEvTx8T8r07BIfxN1nQKjBvoxync"),
    (14, "student", "bn", "1cuDhsCqHhhTFeK89vWc00nXMViIXC02D"),
    (14, "teacher", "en", "1WSVF9gSByUk3XhOlFNe8MpHbU6CnT8Kt"),
    (14, "student", "en", "1QE7uzz6Z3wFfkS18HlqFW9dDUlgWjWuO"),
    (15, "teacher", "bn", "1mm8-ynrCLBGdlC2hd-tp1G1Ysuga2mWs"),
    (15, "student", "bn", "19s-n1cEXSbKjf7hD8lzcmY43A4z-t51q"),
    (15, "teacher", "en", "1KG-IIZ2FVwOgZAEslfef9iCOzCWg4obK"),
    (15, "student", "en", "1Uf4Ysb7hbhng1WU7UIZaaj6oFKjzPF-1"),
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
    dependencies = [("core", "0116_adult_women_deck_drive_links")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
