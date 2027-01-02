"""মহিলাদের কোর্স — ক্লাস ৯৬–১০৫-এর স্লাইড ও তাদের Drive লিংক (মালিকের অনুমোদন: "মহিলাদের কোর্সের সব নতুন ক্লাস যাচাই করে অ্যাপে তুলে দিও")।

• ক্লাস ৯৬–১০৫: বাংলা ও ইংরেজি, উস্তাদের (অ্যানিমেশনসহ) ও ছাত্রীর — 40টি স্লাইড, 0112/0117-এর মতোই বসে।
• লিংক: মালিকের Drive-এর সেই একই মহিলাদের কোর্স/Slides/{বাংলা,English} ফোল্ডার (লিংকে সবাই খুলতে পারে)।
  প্লেয়ার আগে Drive-এর ফাইল খোলে, না পেলে অ্যাপের কপি। আগের ক্লাস ছোঁয়া হয় না। আবার চালালে কিছু দ্বিগুণ হয় না।
"""
import importlib

from django.db import migrations

s0112 = importlib.import_module("core.migrations.0112_adult_women_plan_and_classes_1_to_5")
D = "https://drive.google.com/file/d/{}/view?usp=sharing"
NOS = tuple(range(96, 106))
LINKS = [  # (ক্লাস, কার স্লাইড, ভাষা, Drive ফাইল আইডি)
    (96, "teacher", "bn", "1PiuxUkODhq8qsqrKSgm83ET4JHnEWadK"),
    (96, "student", "bn", "1FpRzytHNdFEri2ltIzfE7JINO6heKeHQ"),
    (96, "teacher", "en", "1ORgey-qOcByQrbbrZnd4mFtzI5WyhM5p"),
    (96, "student", "en", "1tNacTe61yZcyu7TB9O5fLOk454sv7LD7"),
    (97, "teacher", "bn", "1FeIXaZ8nMbMG55Bt387KAT17hG2bWKuY"),
    (97, "student", "bn", "1MJRDnIj0LFQERKuXHoXmXlxPeuFSf3Ul"),
    (97, "teacher", "en", "1yGlhgovjIC51RtcxMwp_uhZs2qNNJO1y"),
    (97, "student", "en", "1n2DA5Fmv6ugdVMEab5psp105DDf69pyi"),
    (98, "teacher", "bn", "13ypQRcl0UnHb9MUAoUBLtyjFLbsrZB6g"),
    (98, "student", "bn", "163pGMshv7caPXpa7PrnKfxkn6zrPmZ-n"),
    (98, "teacher", "en", "1_f1EHJ9vNGJe62N8ZJjdTWEedtCan92J"),
    (98, "student", "en", "1rWBkYGIocKz24B0LFXVEZENDtF0UR-bB"),
    (99, "teacher", "bn", "1ityUlh7CeMFxzAnM2N_14L4PI5iGB40f"),
    (99, "student", "bn", "1y3VNoxE7QZ5yRgyYL8iq02M3mekvp18t"),
    (99, "teacher", "en", "1GVS6PD6moGnaNPYh-VojqEocOj0QHtve"),
    (99, "student", "en", "15xIZs-lnh8hm5JxDCLxqQf2le5IbERth"),
    (100, "teacher", "bn", "11umYe9m-0FVmeRfoQ9KKO6DL-JyF4Tof"),
    (100, "student", "bn", "1_5RhT7TUWZKAeG401OisXKrSxFjtaIq3"),
    (100, "teacher", "en", "1-vGbmvUpztcTfN2cw2bUshy0swJPtXCi"),
    (100, "student", "en", "1HZGgT0mmWUM3jGaMQ56Cu0SWtsM7fNeW"),
    (101, "teacher", "bn", "1v0QliHuQ0J_TEMAwmCF_1p1VnmzkOn8s"),
    (101, "student", "bn", "1o6krUHCiTKEVzz8pIK6dQ2DCHcWUSX4F"),
    (101, "teacher", "en", "1rkJAcNxqxaICc74tKkOhOnNlPYnwJCpa"),
    (101, "student", "en", "1n1dkpMNkkjKdVC9-_paNjt1qrhGIdzT7"),
    (102, "teacher", "bn", "1Pz0aM5KMeNvVz9US-4LYQ9Mm6pBifW4I"),
    (102, "student", "bn", "15H_kfRfCghX3Nc7A5cP5G_WN8oovqg6r"),
    (102, "teacher", "en", "1620zRdRHHGEXfnk4yN9iVNTaSJPhCtih"),
    (102, "student", "en", "1xLcp-IS2RXuFsdVagNnfGL8TfsxgM0XK"),
    (103, "teacher", "bn", "1sVXW7l78-ephixTio61Qek-9tK_dPqWY"),
    (103, "student", "bn", "1w8_gwRIyjiCT5OnKx8KEpH0hk0iuiJ9_"),
    (103, "teacher", "en", "1ZYyNF2Jl0zgd_tJ9MGYdcE3MD0HN2i-i"),
    (103, "student", "en", "1NbTyO2m2b5tdaY30MKaTZgw8M03wZvi4"),
    (104, "teacher", "bn", "1SvckIzqwiDY6TnNhTpbt9x8cWMjJM2JP"),
    (104, "student", "bn", "1AsP_fQv-rodEGJUNlXBkrcT5SrxD5naf"),
    (104, "teacher", "en", "1q6Jj59i09CNi3vPgrsG0IEIb76l5IAH7"),
    (104, "student", "en", "1QJJmA0ZwQpHY2W9o2Ltgl-wbtxolGci8"),
    (105, "teacher", "bn", "1g7EFbcQYAzzsKGSiG4NSO6UBDssTiCiU"),
    (105, "student", "bn", "1ls5AAU8D7bo1DVHR3n8vQcRx_-JcGrd_"),
    (105, "teacher", "en", "1zjW2PakQis0_NIUmFfVfaqp9VYmqPPo0"),
    (105, "student", "en", "1vgGoNakmdHds6g1FQLls2KT_09qtXi3v"),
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
    dependencies = [("core", "0126_adult_women_classes_86_to_95")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
