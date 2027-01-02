"""মহিলাদের কোর্স — ক্লাস ৭৬–৮৫-এর স্লাইড ও তাদের Drive লিংক (মালিকের অনুমোদন: "তুমি বানিয়ে প্রতিটি স্লাইড ড্রাইভে রেখে সেশনকে বলে দিবে এপ এ তুলে দিতে যাতে ক্লিক করার সাথে খুলে")।

• ক্লাস ৭৬–৮৫: বাংলা ও ইংরেজি, উস্তাদের (অ্যানিমেশনসহ) ও ছাত্রীর — 40টি স্লাইড, 0112/0117-এর মতোই বসে।
• লিংক: মালিকের Drive-এর সেই একই মহিলাদের কোর্স/Slides/{বাংলা,English} ফোল্ডার (লিংকে সবাই খুলতে পারে)।
  প্লেয়ার আগে Drive-এর ফাইল খোলে, না পেলে অ্যাপের কপি। আগের ক্লাস ছোঁয়া হয় না। আবার চালালে কিছু দ্বিগুণ হয় না।
"""
import importlib

from django.db import migrations

s0112 = importlib.import_module("core.migrations.0112_adult_women_plan_and_classes_1_to_5")
D = "https://drive.google.com/file/d/{}/view?usp=sharing"
NOS = tuple(range(76, 86))
LINKS = [  # (ক্লাস, কার স্লাইড, ভাষা, Drive ফাইল আইডি)
    (76, "teacher", "bn", "1CXEyWGVfCtTUlwMuQsk_KrjgI0uHr3at"),
    (76, "student", "bn", "1WxJIH6v-KSobPtpCuZAmDi98A7hsBFNp"),
    (76, "teacher", "en", "13mLX1bhr16rsQgM0DD8GZ7Th-Kom8BFr"),
    (76, "student", "en", "1BUlRefxJyAN_f5g0rPyT4AX7AhFHaqYN"),
    (77, "teacher", "bn", "1nwysLnwpjhdwNHhjEuSQ-zr1778q1LpH"),
    (77, "student", "bn", "1DaB4yXCJr9CEtr5Thw1lI1iWluPlb3iu"),
    (77, "teacher", "en", "1kUW7llmHnJzHYJusC7iidIX4KFjpeo7F"),
    (77, "student", "en", "1T--TueBtztzJBM_wFc5jgaog9OAjxT65"),
    (78, "teacher", "bn", "12nWoSTIhRjfiHTnPfPSxjbo_y1OQ50s5"),
    (78, "student", "bn", "1IMekPeMpecpkFDYaKTJx8VOeEHXfivqF"),
    (78, "teacher", "en", "1V22qjkPPpWUom0IUqKzkbfP1PXxA7kx9"),
    (78, "student", "en", "1hJrG4CiFJ2IyJ4Jye2WZeo1MZ1RWJBjQ"),
    (79, "teacher", "bn", "1L2enQQdBDcOXXyMO5tTkYvR3QWs_1dE_"),
    (79, "student", "bn", "1kXOxplgy_jhOV-FtuCrDhivN6uf_PM2H"),
    (79, "teacher", "en", "11k1kct9HktHhWYd9DA5EcTUgPadMDoBg"),
    (79, "student", "en", "1npRNBmR5PjwcsT_-g418zCxR8OXGmBcd"),
    (80, "teacher", "bn", "1JCLDz6OMT5DxaC74Vbsap1OxU525qjX4"),
    (80, "student", "bn", "1AFTCknCcE8YUrfwZbYyMq_7etCm3Nlj5"),
    (80, "teacher", "en", "1f1VlC6cyFA5aMs71AZLd0q_opYcwmXvi"),
    (80, "student", "en", "1ZbdmoaQYc3UNILg0GhTT0C7DautouVje"),
    (81, "teacher", "bn", "1mPYM-EhgiCBDR2bhfKe9c0MYew7sceDM"),
    (81, "student", "bn", "1zZAPC0ZLW7N9kwthxXeJ8kwZinx_Gd24"),
    (81, "teacher", "en", "1xlzMI-xr-JcYe78LOysqUcuyhn6GeodB"),
    (81, "student", "en", "1QkrCyOaBdc8OwFXIACf3BUWWysJ638SO"),
    (82, "teacher", "bn", "1huMmsUjdJxNcCDO5OJ9ZXlNSjYLzzVm5"),
    (82, "student", "bn", "1Blsy8cOAfIV5tuau2utO1vCIw8OjCvqA"),
    (82, "teacher", "en", "1HOhd1ys7gr4NYltfFMaeaCYyWDShtMbZ"),
    (82, "student", "en", "1xftVncJn4BNDrR70suAOyVXY41YTSovn"),
    (83, "teacher", "bn", "1xSH27uuNW-P0d2FYZygAh4wMbIrYqi_T"),
    (83, "student", "bn", "1Jq0bVXvMSsGkLK5_Kz3_M1PSmPx5BsgG"),
    (83, "teacher", "en", "18N5ZWyrjUKFMoTLmDxe91AcfvBIS5IuN"),
    (83, "student", "en", "1napBSDvoIZYJWAML4gPGnGqxiKwCUdcA"),
    (84, "teacher", "bn", "1B8kB3_HJ1y8bUVBD5Z-szQuDakhk4WuJ"),
    (84, "student", "bn", "1wMs0jA0I5bVSQqTktTmFP_WsUKtli_dB"),
    (84, "teacher", "en", "1p4ZIFftSSTMFNi2UiJd-CooRq-aVnsL4"),
    (84, "student", "en", "1BvahJRmZYuM07ZUlQ8vqNvoVpUkWhaxU"),
    (85, "teacher", "bn", "1cQiFDnCMTP78jnk59U-bFL5oz_qu748i"),
    (85, "student", "bn", "13W7mMVgSsR-XoNP5jPg0_PmYtVdaLG4N"),
    (85, "teacher", "en", "1LW0uRnPNtocIJuYY2tbeaz4UUljnUn7D"),
    (85, "student", "en", "1fc6FIihUkjI1AcorL3S8_XU2VWLEmrhZ"),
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
    dependencies = [("core", "0124_adult_women_classes_66_to_75")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
