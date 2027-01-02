"""মহিলাদের কোর্স — ক্লাস ৬৬–৭৫-এর স্লাইড ও তাদের Drive লিংক (মালিকের অনুমোদন: "হ্যাঁ, ক্লাস ৬৬–৭৫ বানাও")।

• ক্লাস ৬৬–৭৫: বাংলা ও ইংরেজি, উস্তাদের (অ্যানিমেশনসহ) ও ছাত্রীর — 40টি স্লাইড, 0112/0117-এর মতোই বসে।
• লিংক: মালিকের Drive-এর সেই একই মহিলাদের কোর্স/Slides/{বাংলা,English} ফোল্ডার (লিংকে সবাই খুলতে পারে)।
  প্লেয়ার আগে Drive-এর ফাইল খোলে, না পেলে অ্যাপের কপি। আগের ক্লাস ছোঁয়া হয় না। আবার চালালে কিছু দ্বিগুণ হয় না।
"""
import importlib

from django.db import migrations

s0112 = importlib.import_module("core.migrations.0112_adult_women_plan_and_classes_1_to_5")
D = "https://drive.google.com/file/d/{}/view?usp=sharing"
NOS = tuple(range(66, 76))
LINKS = [  # (ক্লাস, কার স্লাইড, ভাষা, Drive ফাইল আইডি)
    (66, "teacher", "bn", "1Az5LVJHY7FFYCpAupBXug63K7uxu9RDv"),
    (66, "student", "bn", "1Gc2ILYuSPGu-hfk06CqSG6oX7Pmv-C0h"),
    (66, "teacher", "en", "1YCq0TKCgV3r2yvgmig1Jt2Bo9rWIPMHL"),
    (66, "student", "en", "18zuELW9_fgg8Dm6z4ubKMEGxABoI5xmM"),
    (67, "teacher", "bn", "1H8eC4WBdOAGpu9EZ-2A6KRuWbFVG6nbI"),
    (67, "student", "bn", "1Dnc8AmHTko_bVZbb-X67bNhqbMe7DnXe"),
    (67, "teacher", "en", "1IHcbvTii7hRIIMKbPXMzH5cvNQpe9ERw"),
    (67, "student", "en", "1HZ__CgFZlWzRvfvoldIhVz11n7uJYvh0"),
    (68, "teacher", "bn", "1eePPukedCk3JgcNoUMHHaPXvHm1Db2YT"),
    (68, "student", "bn", "1sX6BQzF-ns9oj7jLNLlLTmqLpLtk0m3Z"),
    (68, "teacher", "en", "1Knlc9jKaXJF19PcdkM3frADyqXsMMkQE"),
    (68, "student", "en", "1Lawpg7AXKUMkltd8fZH3K--YI6EAteOz"),
    (69, "teacher", "bn", "1KfIvdbqmjdMd_27ByrezThIj4uWFwC21"),
    (69, "student", "bn", "1vajhxHUBSwLDgX7g4abcKKP7JAWg8ZTj"),
    (69, "teacher", "en", "1cvUOlnfizn7Dqq-zbxNYPleJ6sKStShC"),
    (69, "student", "en", "1A4sUj2YW6Vch8kJwdbV-w9tuyB922TfB"),
    (70, "teacher", "bn", "1lgllGsGe5dbj3KyVolf3EtXC1YSNk1kU"),
    (70, "student", "bn", "1sVYMa1rOcKZ5KrE-xPKJXMzH8diUtcMV"),
    (70, "teacher", "en", "1sv4RLmnCnXO8d3VzIByhR2LJn7X7Zoxb"),
    (70, "student", "en", "13OFI6onA5RLlcwLRsaMZI980W-yfSzMC"),
    (71, "teacher", "bn", "1CYxRVwVgC6mAjjO0j1Gdlf4EkojjcDse"),
    (71, "student", "bn", "1ZBIp23Ys7EEYnSwq_7Bj45Ndwet7Ghzw"),
    (71, "teacher", "en", "1P58OLfokEiBsC-nbEqWhakhZagqVBrpf"),
    (71, "student", "en", "1NCz8G8mndGz_k0E5Lsgf58hynlXnSJqa"),
    (72, "teacher", "bn", "1EOUtP8k8FzQZpr9lNyc7f9pDh-5m5L0l"),
    (72, "student", "bn", "1o1sIigWM_GW46RlkwanUsUbno7Aio04E"),
    (72, "teacher", "en", "1drb4wztHGgYkqrsK2gQSS4nqiqLzPQiz"),
    (72, "student", "en", "1HJBnqhpyOWXLYdiTJNDcUOn_D3pey8km"),
    (73, "teacher", "bn", "1kzqXSJJe1jxUVCUHeX3EHzvJULKfXIzq"),
    (73, "student", "bn", "1MY-GUkUej1UAW5zpHCG_iOmv_mZipXQ0"),
    (73, "teacher", "en", "1-7ShhYKoiV16Lx-vlRcl3DZYPsQSIPbv"),
    (73, "student", "en", "1voc-4XcUCf1ohJDz0JHjh5_dY5-deMNx"),
    (74, "teacher", "bn", "1K5oxVW5DwpdJufKYwcfJujpc60agXVoK"),
    (74, "student", "bn", "1iAC572nDigCoQ7em9_uA2_KdIty6mPln"),
    (74, "teacher", "en", "1SHoHHyR18yZo72t3_2OViBKvg3wc3QSb"),
    (74, "student", "en", "1cQ0uy9XqmU8FMxWY4m6oYSfib6F038iE"),
    (75, "teacher", "bn", "1PHT8ub36Cni_p9CjeryCMYwCkSlVXPda"),
    (75, "student", "bn", "1yEDqmkTo4-P0N54AhDrWobpgynIYzm4v"),
    (75, "teacher", "en", "1ryz49v1k-giChz6ElShE57LLpDqrEfMC"),
    (75, "student", "en", "1lLYaqsp1eHa6p7ZEWP5nGmbCKsC4AFlr"),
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
    dependencies = [("core", "0123_adult_women_classes_56_to_65")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
