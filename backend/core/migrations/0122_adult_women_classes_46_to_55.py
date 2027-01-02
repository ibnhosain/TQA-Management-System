"""মহিলাদের কোর্স — ক্লাস ৪৬–৫৫-এর স্লাইড ও তাদের Drive লিংক (মালিকের অনুমোদন: "হ্যাঁ, ক্লাস ৪৬–৫৫ বানাও")।

• ক্লাস ৪৬–৫৫: বাংলা ও ইংরেজি, উস্তাদের (অ্যানিমেশনসহ) ও ছাত্রীর — 40টি স্লাইড, 0112/0117-এর মতোই বসে।
• লিংক: মালিকের Drive-এর সেই একই মহিলাদের কোর্স/Slides/{বাংলা,English} ফোল্ডার (লিংকে সবাই খুলতে পারে)।
  প্লেয়ার আগে Drive-এর ফাইল খোলে, না পেলে অ্যাপের কপি। আগের ক্লাস ছোঁয়া হয় না। আবার চালালে কিছু দ্বিগুণ হয় না।
"""
import importlib

from django.db import migrations

s0112 = importlib.import_module("core.migrations.0112_adult_women_plan_and_classes_1_to_5")
D = "https://drive.google.com/file/d/{}/view?usp=sharing"
NOS = tuple(range(46, 56))
LINKS = [  # (ক্লাস, কার স্লাইড, ভাষা, Drive ফাইল আইডি)
    (46, "teacher", "bn", "1gwX5MLuBGJ50hnNK0lYuAFcp6QnoNVAz"),
    (46, "student", "bn", "1R6aA-Jeqea5P8Ek6PYJVcDl3G0bvpNJe"),
    (46, "teacher", "en", "1m3ZJdtjhzNsQZ2TDqZI3o7UPEJNKdnLz"),
    (46, "student", "en", "1he1fYesWFv6dTCAYFcCCJ4EHBjBAVJHG"),
    (47, "teacher", "bn", "1quFs6woT8ne69p_cJvrpyHJN7_hew7Tf"),
    (47, "student", "bn", "1qslt6CiCqeXCrN_VLHPI4lkcAAKEZfJG"),
    (47, "teacher", "en", "1OqN0EUFL4fmnoOo9SscZ1P1PhwlwsczJ"),
    (47, "student", "en", "1FtNsKDcjI6QHevzO-i2wZMSIwz4xQwDY"),
    (48, "teacher", "bn", "1SgB-QAZpla5c2sv1TKWhSyMoV9ynyy6d"),
    (48, "student", "bn", "1yvzRsqTmg8e91cOUXCCdYsUk8IL5stOB"),
    (48, "teacher", "en", "1I1RMrl8DHVubmLCBOSAUKWE8jC5Wzw8y"),
    (48, "student", "en", "15s7i-lZ_LnaFS6MJCzvz_7kZEN4Yzles"),
    (49, "teacher", "bn", "19YE0LNYgzVViTS10etAym3rdZlt4VMvW"),
    (49, "student", "bn", "1elb_kxQpYId6f6uXbYQNkBOwho-WUcG-"),
    (49, "teacher", "en", "1kYKQsHDzamWLTjonZQPqYV5mjHOpT02c"),
    (49, "student", "en", "1jDMDtkK1pRnny_N6EdoqB7xqRENI7HJH"),
    (50, "teacher", "bn", "1G2P4qzKh9LIAwJDdnM_zUJuVfRpQmpHQ"),
    (50, "student", "bn", "1ETsLJ-LCRC8qonIzdaOuZ1psZF33MMHd"),
    (50, "teacher", "en", "1ZwrFtASMP4a8yF2-UswVyd6rmSOK9ncn"),
    (50, "student", "en", "1IavarGg2uIGH7b8WQIJR2ikAyJd9fyU9"),
    (51, "teacher", "bn", "1goUiBM1XNmG0ZxDCCureELFVVoFieznk"),
    (51, "student", "bn", "1JXf-N99lK1G9QYjoqjmgmpICHYo4cRSJ"),
    (51, "teacher", "en", "1uogO9P8tfJktI0yb5fneXBPki5hEEfom"),
    (51, "student", "en", "16NZqgQQeAqmC026Eyr3WuLkg2OEC-k9B"),
    (52, "teacher", "bn", "13MXaZLMRow7Iwu73njNBohls9cmaKthE"),
    (52, "student", "bn", "1jWSxxLlGhFuP6p3vWJ00peCNjpYtcMlr"),
    (52, "teacher", "en", "1IFyOEc1SSGSn80_cdDrmfW51h2HDzzvr"),
    (52, "student", "en", "15VXZcRDH-RDUd-ftuqel5-3vT4-nkBNm"),
    (53, "teacher", "bn", "13gi_gVONC8pcGdebJlpCHHJ7H7smldQM"),
    (53, "student", "bn", "1vsxapWqmzc4qpIxhtE7f3JzCNTdsc8a6"),
    (53, "teacher", "en", "1AURh2njYKzhk-8yuBrxXFhDOEEwXtrEt"),
    (53, "student", "en", "1fpuwux6uomfCxUuvx76l3cXRAKbu32V9"),
    (54, "teacher", "bn", "1F6YUCGK6BwJt7phOVhnr7aItxMiQn4DL"),
    (54, "student", "bn", "1M3RhxjsbavX89gFhFnNBefrUJONuKWaJ"),
    (54, "teacher", "en", "1fAzwDY6-bhnKQV6fokQUPkFmjiVsh5Fn"),
    (54, "student", "en", "1TtxhHYJUw2WvTtuqo2sydIYoMiMsZg5W"),
    (55, "teacher", "bn", "13RZhpNC1HM2MMzpLA4EiaUdqrEY0m09M"),
    (55, "student", "bn", "1-yte-Bd9lcuDrfkMvkg9_VKPaYDqVWTY"),
    (55, "teacher", "en", "1dAJ_WMoPKKEKOClN2IkoGFzfNV1uZJao"),
    (55, "student", "en", "1_CSQqlHedPJzpSYSyoNjHzutmlLGss36"),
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
    dependencies = [("core", "0121_adult_women_classes_36_to_45")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
