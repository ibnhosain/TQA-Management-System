"""বড়দের দুই কোর্সের বই: লিংকে-খোলা নতুন Drive ফাইল (২০২৬-১২-২৮)।

প্রথম আপলোডের ফাইলগুলো Private ছিল (শিক্ষার্থী খুলতে পারত না), সেগুলো এখন Drive-এর ট্র্যাশে।
নতুন ফাইলের আইডি 0110-এর তালিকায় বসানো হয়েছে। 0110 কোথাও আগেই চলে থাকলে এখানে
একই কাজ আবার চলে, ফলে লিংক বদলে যায়। কিছু দ্বিগুণ হয় না (0110 আবার চালালে কিছু বদলায় না)।
"""
import importlib

from django.db import migrations


def forwards(apps, schema_editor):
    importlib.import_module("core.migrations.0110_adult_courses_men_women").forwards(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [("core", "0112_adult_women_plan_and_classes_1_to_5")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
