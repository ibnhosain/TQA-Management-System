"""দুআর শব্দ মূল হাদীসের পাঠ অনুযায়ী ঠিক করা (মালিকের অনুমতি, ২০২৬-১২-২৭) — শুধু স্লাইডের ফাইল বদলায়; নোট, টপিক, টিক ছোঁয়া হয় না।

Easy Noorani Qaida, লেকচার ২–৪ (উস্তাদ + শিক্ষার্থী):
  - বিসমিল্লাহ ভুলে গেলে: "بِسْمِ اللّٰهِ اَوَّلَهٗ وَاٰخِرَهٗ" (আগে ছিল "فِيْ اَوَّلِهٖ وَاٰخِرِهٖ"; আবু দাউদ ৩৭৬৭)।
  - খাওয়ার পরের দুআ: "وَجَعَلَنَا مُسْلِمِيْنَ" (আগে ছিল "مِنَ الْمُسْلِمِيْنَ"; আবু দাউদ ৩৮৫০, তিরমিযী ৩৪৫৭)।
Noorani Qaida Course, লেকচার ১৪ (উস্তাদ + শিক্ষার্থী):
  - সাইয়িদুল ইস্তিগফার: "وَاَبُوْٓءُ لَكَ بِذَنْۢبِيْ" — "لَكَ" বাদ পড়েছিল (বুখারী ৬৩০৬)।
"""
import importlib
import os

from django.db import migrations

SEED = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "deck_seed")


def forwards(apps, schema_editor):
    Course = apps.get_model("core", "Course")
    LectureDeck = apps.get_model("core", "LectureDeck")
    easy = Course.objects.filter(name__iexact="Easy Noorani Qaida").first() or Course.objects.filter(name__icontains="easy").first()
    if easy is not None:
        for no in (2, 3, 4):
            for aud, suffix in (("teacher", ""), ("student", "-student")):
                path = os.path.join(SEED, f"easy-noorani-qaida-lecture-{no:02d}{suffix}.pptx")
                d = LectureDeck.objects.filter(course=easy, no=no, audience=aud).first()
                if d is None or not os.path.exists(path):
                    continue
                data = open(path, "rb").read()
                d.data, d.size = data, len(data)
                d.save(update_fields=["data", "size"])
    importlib.import_module("core.migrations.0088_seed_noorani_lectures_1_to_5").seed(apps, (14,))


class Migration(migrations.Migration):
    dependencies = [("core", "0105_currency_per_person")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
