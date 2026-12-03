"""মুদ্রা প্রত্যেকের আলাদা — পরিচালক যার জন্য যেটা বাছেন: ৳ টাকা বা $ ডলার (২০২৬-১২-০৩)।

• উস্তাদের বেতনের মুদ্রা (salary_currency) নতুন — আগে বেতন সবসময় ৳ ধরা হতো।
• বেতন-পেমেন্ট আর পোর্টালে পাঠানো রিসিট/ভাউচারে নিজের মুদ্রা।
• নতুনদের ডিফল্ট ডলার। আগে থেকে থাকা সবকিছু যেমন ছিল তেমনই থাকে:
  আগের উস্তাদ ও বেতন-পেমেন্ট ৳ (ঘর যোগ হয় ৳ দিয়ে, তারপর ডিফল্ট বদলায়),
  আর আগের রিসিট পায় প্রাপকের নিজের মুদ্রা (শিক্ষার্থীর ফি-র মুদ্রা)।
"""
from django.db import migrations, models

CURRENCIES = [("USD", "$ ডলার"), ("BDT", "৳ টাকা")]


def receipts_from_people(apps, schema_editor):
    SentReceipt = apps.get_model("core", "SentReceipt")
    for r in SentReceipt.objects.select_related("to_user").filter(to_user__role__in=["student", "trial"]):
        cur = r.to_user.fee_currency or "BDT"
        if r.currency != cur:
            r.currency = cur
            r.save(update_fields=["currency"])


class Migration(migrations.Migration):
    dependencies = [("core", "0104_fix_doubled_phone_codes")]

    operations = [
        # আগের সবার জন্য ৳ — তারপর নতুনদের ডিফল্ট $
        migrations.AddField(
            model_name="user", name="salary_currency",
            field=models.CharField(max_length=3, default="BDT", choices=CURRENCIES),
        ),
        migrations.AlterField(
            model_name="user", name="salary_currency",
            field=models.CharField(max_length=3, default="USD", choices=CURRENCIES),
        ),
        migrations.AlterField(
            model_name="user", name="fee_currency",
            field=models.CharField(max_length=3, default="USD", choices=CURRENCIES),
        ),
        migrations.AddField(
            model_name="teacherpayment", name="currency",
            field=models.CharField(max_length=3, default="BDT", choices=CURRENCIES),
        ),
        migrations.AlterField(
            model_name="teacherpayment", name="currency",
            field=models.CharField(max_length=3, default="USD", choices=CURRENCIES),
        ),
        migrations.AddField(
            model_name="sentreceipt", name="currency",
            field=models.CharField(max_length=3, default="BDT", choices=CURRENCIES),
        ),
        migrations.AlterField(
            model_name="sentreceipt", name="currency",
            field=models.CharField(max_length=3, default="USD", choices=CURRENCIES),
        ),
        migrations.RunPython(receipts_from_people, migrations.RunPython.noop),
    ]
