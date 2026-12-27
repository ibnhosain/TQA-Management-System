"""নতুন কোর্স: Adult Quran Course (মালিকের নির্দেশ, ২০২৬-১২-২৭)।

এই কোর্সের নির্দিষ্ট কোনো বয়স নেই — যেকোনো বয়সের মানুষ যুক্ত হতে পারেন।
তাই নামে বয়সের বন্ধনী ("(Ages …)") রাখা হয়নি, আর অ্যাপে কোর্সের বয়সের
কোনো সীমা নেই। উস্তাদ, বই ও শিক্ষার্থী পরিচালক Courses পাতা থেকে বসাবেন।
আগে থেকে এই নামের কোর্স থাকলে নতুন করে বানানো হয় না।
"""
from django.db import migrations

NAME = "Adult Quran Course"


def forwards(apps, schema_editor):
    Course = apps.get_model("core", "Course")
    if not Course.objects.filter(name__iexact=NAME).exists():
        Course.objects.create(name=NAME, color="#7c3aed", is_active=True)


class Migration(migrations.Migration):
    dependencies = [("core", "0106_dua_wording_fixes")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
