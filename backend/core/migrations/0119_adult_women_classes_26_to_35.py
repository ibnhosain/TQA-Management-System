"""মহিলাদের কোর্স — ক্লাস ২৬–৩৫-এর স্লাইড ও তাদের Drive লিংক (মালিকের অনুমোদন: "হ্যাঁ, ক্লাস ২৬–৩৫ বানাও")।

• ক্লাস ২৬–৩৫: বাংলা ও ইংরেজি, উস্তাদের (অ্যানিমেশনসহ) ও ছাত্রীর — 40টি স্লাইড, 0112/0117-এর মতোই বসে।
• লিংক: মালিকের Drive-এর সেই একই মহিলাদের কোর্স/Slides/{বাংলা,English} ফোল্ডার (লিংকে সবাই খুলতে পারে)।
  প্লেয়ার আগে Drive-এর ফাইল খোলে, না পেলে অ্যাপের কপি। আগের ক্লাস ছোঁয়া হয় না। আবার চালালে কিছু দ্বিগুণ হয় না।
"""
import importlib

from django.db import migrations

s0112 = importlib.import_module("core.migrations.0112_adult_women_plan_and_classes_1_to_5")
D = "https://drive.google.com/file/d/{}/view?usp=sharing"
NOS = tuple(range(26, 36))
LINKS = [  # (ক্লাস, কার স্লাইড, ভাষা, Drive ফাইল আইডি)
    (26, "teacher", "bn", "1XwewL9hURKEK9zMDMY5iCBJqXiK4VROO"),
    (26, "student", "bn", "1Z35Srzj8oV_cN7cDiz1lMW_KNMDLKsMU"),
    (26, "teacher", "en", "1IUXKRcXfA55aOBpCkRZbaorPV80Qp4bz"),
    (26, "student", "en", "1xCtpZzVs-M5pR5u5MsTq2LFSRvLreagV"),
    (27, "teacher", "bn", "1VyQCgvccITICfwFQfs2rHiDjwa_IN8Ta"),
    (27, "student", "bn", "1zusp_CwEc6i_FTdu35_r1nX1d7OBKCyh"),
    (27, "teacher", "en", "1qyX4Tghel1noF4c0TnBrolOT9Po6X47E"),
    (27, "student", "en", "1-XjjXDTEB28POoMaR5TpbqLjids8udc3"),
    (28, "teacher", "bn", "1r8oUU4E0cyNovpsT6QJMuw1yVxgtn9vG"),
    (28, "student", "bn", "13N3nXYdonRDfrKKRX1kyjnhoj2bSpmBK"),
    (28, "teacher", "en", "1HOcL_P9R3avfj8rU3xDpTIPQYuUJgeFf"),
    (28, "student", "en", "16s4HMDLAGJmVo0L7cekZA2OSvqboQB7q"),
    (29, "teacher", "bn", "14P5MzpeOsfp0pwjQzc_Kx3NEeKR2JF0M"),
    (29, "student", "bn", "1jTZxbt0-QtPxLOJWnac-yNhAn4wAKHcz"),
    (29, "teacher", "en", "1_QH5M8DxCqbVNJ_ybw2lLL3mdNCd6Mdz"),
    (29, "student", "en", "1KWvO_IH07b6bC94oBXjcbFvRkvx5m4px"),
    (30, "teacher", "bn", "1AhSxM4N-MK5xr0Qkfa8NUlQndcB9zNrQ"),
    (30, "student", "bn", "1jLwkP0LYIRX_kFb4Lk1FoQjeyMK0Aok5"),
    (30, "teacher", "en", "1DmzE_GNE3opTY3zPH6Jugk42psvrSsVk"),
    (30, "student", "en", "16O5LSs34_p3wFbUM7uYt4k4R4_IvHoRC"),
    (31, "teacher", "bn", "1EJLBhWONGqQSD5gVbVTegZx9Xya_4VV5"),
    (31, "student", "bn", "1dW5fbTKKtOS4-y8Vps8rcEsaL1VpuS2a"),
    (31, "teacher", "en", "11ciFk-p7TLXCWA2li2rOAg_WT8pN6Oiu"),
    (31, "student", "en", "12Kg9mgxVFSoMOhEDRZuOYDRy8-RenCyS"),
    (32, "teacher", "bn", "1XV4xRMNCVXKcRj7KjDyLgSyEBUj6kefa"),
    (32, "student", "bn", "15XhKGulPJ9JrjRzW7VaAdftK2UUaujdy"),
    (32, "teacher", "en", "18rbaMKC1N_j6mTSGR1BaEwrWZ-TVjWI-"),
    (32, "student", "en", "1uzkwLAkTqfrM4t_SsMlmgyRWl4DIrFkI"),
    (33, "teacher", "bn", "14WgLQ72cgyuR-o4caqAYgWePJldo16sM"),
    (33, "student", "bn", "1fEjGNB_05oDbV14D2bumxEjE3oSuFEce"),
    (33, "teacher", "en", "1wLFHkDJKdBeNH6Lffy_op3IRWEdrN05j"),
    (33, "student", "en", "1Sz6sXRMXoutb5v2HOfFQhvv96_jy--H8"),
    (34, "teacher", "bn", "1veWSGR3C0piSx_W25A2HM--HfDsZI79B"),
    (34, "student", "bn", "1uacvI7BAECfOJwcmHExG6e-cD69YzgVq"),
    (34, "teacher", "en", "1sIWussJGJ70e5XehOdS4q-PeABE35aQF"),
    (34, "student", "en", "1oJ7gK6q-48ipxf6FVh2NUkroOYz2gJzA"),
    (35, "teacher", "bn", "1OgQn_511jmPmJORLceSpRLzJV9emAEbY"),
    (35, "student", "bn", "1Ac_4yfVU6JKlRTrSIviPfD8ZXmzwFF8w"),
    (35, "teacher", "en", "1ApP9_425IFyeK22RmKuWNBH6QX9Wf3Ke"),
    (35, "student", "en", "1fl_1OkciFJohuKnCQ34vFQXRv-bLJ8zM"),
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
    dependencies = [("core", "0118_adult_women_classes_16_to_25")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
