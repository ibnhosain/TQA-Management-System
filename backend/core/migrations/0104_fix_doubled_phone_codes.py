"""একবারের শোধরানো: যাঁদের নম্বরে দেশের কোড দুবার (+1 1…) বা বাংলাদেশের কোডের পরে ০
(+880 0…) লেখা, সেগুলো ঠিক করা — নইলে তাঁদের WhatsApp রিমাইন্ডার কখনো পৌঁছায় না।
নিয়ম core/phones.py-তে; অন্য কোনো নম্বর বদলায় না। (২০২৬-১২-০১)
"""
from django.db import migrations

from core.phones import fix_phone


def forwards(apps, schema_editor):
    User = apps.get_model("core", "User")
    for u in User.objects.exclude(phone="", guardian_phone="").only("id", "phone", "guardian_phone"):
        changed = []
        for field in ("phone", "guardian_phone"):
            old = getattr(u, field) or ""
            new = fix_phone(old)
            if new != old:
                setattr(u, field, new)
                changed.append(field)
        if changed:
            u.save(update_fields=changed)


class Migration(migrations.Migration):
    dependencies = [("core", "0103_easy_qaida_thana_one_slide")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
