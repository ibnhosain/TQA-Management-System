"""বড়দের কোর্স দুই ভাগ: পুরুষদের আর মহিলাদের (মালিকের নির্দেশ, ২০২৬-১২-২৮)।

- মহিলাদের কোর্স অ্যাপে আলাদা কোর্স: "Adult Quran Course (Women)"। বই ১–৫, ইংরেজি ও বাংলা মিলে ১০টি।
- পুরুষদের কোর্স আগের "Adult Quran Course" নামেই থাকে। ওয়েবসাইটের ভর্তি-ফর্ম এই নাম পাঠায়,
  আর ভর্তি গ্রহণের সময় কোর্স মেলে হুবহু নামে। বই ১–৪, মিলে ৮টি। ৫ নম্বর বই
  ("Masail for Sisters" / "বোনদের মাসআলা") শুধু মহিলাদের।
- লিংক: একাডেমির Drive-এর "Adult Quran Course" ফোল্ডারের দুই "PDF" ফোল্ডার (লিংকে সবাই দেখতে পারে)।
  প্রতিটি কোর্স খোলে নিজের ফোল্ডারের কপি: মহিলাদের 16sCKp4xH9t-v9RTCKrmxzQgjY1wrUMtT,
  পুরুষদের 1fZFb2z1K4air7Vge2xNfgC4axN6VnpBE। (প্রথম আপলোডের ফাইল Private ছিল; সেগুলো বদলে এগুলো।)
- 0108-এর ১০টি বই (একই ক্রমে) মহিলাদের কোর্সে যায়। পুরুষদের কোর্সের জন্য একই নামে ৮টি
  নতুন বই হয়। তাই দুই তাকেই বই বইয়ের ক্রমে বসে (তাক সাজায় id ধরে)।
- কোর্সে নিজে যোগ করা অন্য বই সরে না। আবার চালালে কিছু দ্বিগুণ হয় না।
"""
from django.db import migrations

MEN = "Adult Quran Course"
WOMEN = "Adult Quran Course (Women)"
D = "https://drive.google.com/file/d/{}/view?usp=sharing"
BOOKS = [  # (বইয়ের নাম, পুরুষদের কোর্সের ফাইল, মহিলাদের কোর্সের ফাইল); None = সেই কোর্সে নেই
    ("Noorani Qaida for Adults", "1L42KbBvwPmO71SGt0VM2zhl4Y2xiMCyQ", "1z93tFzhMgrbv2bj18YXZUXkKsXScdG82"),
    ("বড়দের নূরানী কায়দা", "1DXzRe82gp2c4Mi0aVWGR4SWHkIlvmxla", "14rBtOjVDnnDwsjnUZshWOJogDk1ljaVW"),
    ("Daily Duas and Good Manners for Adults", "1neAO3Vw7jHaJPBF4CtY6AeefO_OjS6iY", "1kX2GgrHeH5UDGkGPQVo8g2TDjLxvtLbZ"),
    ("বড়দের দৈনন্দিন আমলী দুআ ও আদব", "1Z0WXRE3ypOB8elu2GDBNWgV7jHEJGnqo", "1URtaiWaTbDJ39NVjcVQHtU7AT8caEPor"),
    ("Salah: All Its Duas and the 60 Rulings", "16pLmk2-SZWMbXk3gxwYi-39kKRUx6PM6", "1UKnhyLwhXthyc0KvbhfB37rAK5GCsF7X"),
    ("সালাত: সব দুআ ও দুই রাকাতের ৬০ মাসআলা", "1C_g1ndsACXjomaxUp6ckh68cEGi6LG2X", "1zZwkzIy3QVwuABMowfXEVcyCBlp-vRAk"),
    ("The Essential Masail: Purity and Worship", "15KPOTOQ7RS2PKpycY6xj9mIxvH4ZfMbq", "1pqXib6Gj6PtXrorbLaX8EBf4DC3VfTIt"),
    ("জরুরি মাসআলা: পবিত্রতা ও ইবাদত", "1Gv7bLa122YlBviB_4TdIM-nyEZuERqEB", "1Noc-o_yLvLszxlELzSuYbbMsBG_4iPg-"),
    ("Masail for Sisters: Purity, Worship and Family", None, "1ydgmlwd_F1IlBQnnORugXxYkqRaCBUTx"),
    ("বোনদের মাসআলা: পবিত্রতা, ইবাদত ও পরিবার", None, "1wAJSc2z7RFrvMIMzINxR6OkW-eYs6rLL"),
]


def _set(book, fid):
    book.file, book.staff_only = D.format(fid), False
    book.save()


def forwards(apps, schema_editor):
    Course = apps.get_model("core", "Course")
    AcademicBook = apps.get_model("core", "AcademicBook")
    men = Course.objects.filter(name__iexact=MEN).first()
    if men is None:
        men = Course.objects.create(name=MEN, color="#7c3aed", is_active=True)
    women = Course.objects.filter(name__iexact=WOMEN).first()
    if women is None:
        women = Course.objects.create(name=WOMEN, color="#be185d", is_active=True)

    # মহিলাদের কোর্স: 0108-এর বই এখানে আসে, পুরুষদের কোর্স থেকে সরে
    for name, _men_id, women_id in BOOKS:
        book = (women.books.filter(name=name).first() or men.books.filter(name=name).first()
                or AcademicBook.objects.create(name=name))
        men.books.remove(book)
        _set(book, women_id)
        women.books.add(book)

    # পুরুষদের কোর্স: বই ১–৪-এর নিজের কপি
    for name, men_id, _women_id in BOOKS:
        if men_id is None:
            continue
        book = men.books.filter(name=name).first() or AcademicBook.objects.create(name=name)
        _set(book, men_id)
        men.books.add(book)


class Migration(migrations.Migration):
    dependencies = [("core", "0109_qaida_course_books_new_drive")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
