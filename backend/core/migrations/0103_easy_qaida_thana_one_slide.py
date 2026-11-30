"""Easy Noorani Qaida — লেকচার ২: সানার শেষ অংশ "Thana · Little Pieces" স্লাইডেই (মালিকের নির্দেশ, ২০২৬-১১-৩০)।

আগে ছোট টুকরার স্লাইডে সানার প্রথম দুই লাইন ছিল, শেষ লাইন (وَلَا اِلٰهَ غَيْرُكَ) ছিল আলাদা "The Last Piece" স্লাইডে।
এখন তিন লাইন (৬ টুকরা) আর পুরো অর্থ একই স্লাইডে; আলাদা স্লাইডটা আর নেই। My Salah Duas = ৩টি স্লাইড।
শুধু লেকচার ২-এর উস্তাদের (অ্যানিমেশনসহ) ও শিক্ষার্থীর স্লাইড বসে। নোট, টপিক, টিক — কিছুই ছোঁয়া হয় না।
"""
import os

from django.db import migrations

SEED = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "deck_seed")


def forwards(apps, schema_editor):
    Course = apps.get_model("core", "Course")
    LectureDeck = apps.get_model("core", "LectureDeck")
    course = Course.objects.filter(name__iexact="Easy Noorani Qaida").first() or Course.objects.filter(name__icontains="easy").first()
    if course is None:
        return
    for aud, suffix in (("teacher", ""), ("student", "-student")):
        path = os.path.join(SEED, f"easy-noorani-qaida-lecture-02{suffix}.pptx")
        d = LectureDeck.objects.filter(course=course, no=2, audience=aud).first()
        if d is None or not os.path.exists(path):
            continue
        data = open(path, "rb").read()
        d.data, d.size = data, len(data)
        d.save(update_fields=["data", "size"])


class Migration(migrations.Migration):
    dependencies = [("core", "0102_easy_qaida_restore_animations")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
