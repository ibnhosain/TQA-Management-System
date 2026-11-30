"""Easy Noorani Qaida — 0101-এর ৪৫টি লেকচারের উস্তাদের স্লাইডে অ্যানিমেশন ফেরত (২০২৬-১১-৩০)।

0101-এর জন্য ডেক নতুন করে বানানোর সময় অ্যানিমেশনের ধাপ (slides/anim.py) চালানো হয়নি — উস্তাদের
স্লাইডের ক্লিক-অ্যানিমেশন ও ট্রানজিশন সব হারিয়ে গিয়েছিল। deck_seed/-এর উস্তাদের ফাইল এখন
অ্যানিমেশনসহ; এখানে শুধু সেগুলো বসে। শিক্ষার্থীর স্লাইড (অ্যানিমেশন কখনো ছিল না), নোট, টপিক — কিছুই ছোঁয়া হয় না।
"""
import os

from django.db import migrations

SEED = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "deck_seed")
LECTURES = (2, 3, 4, 5, 6, 8, 9, 11, 12, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31,
            34, 35, 43, 44, 49, 50, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63)


def forwards(apps, schema_editor):
    Course = apps.get_model("core", "Course")
    LectureDeck = apps.get_model("core", "LectureDeck")
    course = Course.objects.filter(name__iexact="Easy Noorani Qaida").first() or Course.objects.filter(name__icontains="easy").first()
    if course is None:
        return
    for no in LECTURES:
        path = os.path.join(SEED, f"easy-noorani-qaida-lecture-{no:02d}.pptx")
        d = LectureDeck.objects.filter(course=course, no=no, audience="teacher").first()
        if d is None or not os.path.exists(path):
            continue
        data = open(path, "rb").read()
        d.data, d.size = data, len(data)
        d.save(update_fields=["data", "size"])


class Migration(migrations.Migration):
    dependencies = [("core", "0101_easy_qaida_one_dua_a_day")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
