"""বড়দের কোর্স দুই ভাগ: পুরুষদের আর মহিলাদের (মালিকের নির্দেশ, ২০২৬-১২-২৮)।

- মহিলাদের কোর্স অ্যাপে আলাদা কোর্স: "Adult Quran Course (Women)"। বই ১–৫, ইংরেজি ও বাংলা মিলে ১০টি।
- পুরুষদের কোর্স আগের "Adult Quran Course" নামেই থাকে। ওয়েবসাইটের ভর্তি-ফর্ম এই নাম পাঠায়,
  আর ভর্তি গ্রহণের সময় কোর্স মেলে হুবহু নামে। বই ১–৪, মিলে ৮টি। ৫ নম্বর বই
  ("Masail for Sisters" / "বোনদের মাসআলা") শুধু মহিলাদের।
- লিংক: একাডেমির Drive-এর নতুন "Adult Quran Course" ফোল্ডার (1MQTaQu9YiNit0xLbfPyvvWHQnM665X0j)।
  প্রতিটি কোর্স খোলে নিজের ফোল্ডারের কপি: মহিলাদের কোর্স/PDF, পুরুষদের কোর্স/PDF।
- 0108-এর ১০টি বই (একই ক্রমে) মহিলাদের কোর্সে যায়। পুরুষদের কোর্সের জন্য একই নামে ৮টি
  নতুন বই হয়। তাই দুই তাকেই বই বইয়ের ক্রমে বসে (তাক সাজায় id ধরে)।
- কোর্সে নিজে যোগ করা অন্য বই সরে না। আবার চালালে কিছু দ্বিগুণ হয় না।
"""
from django.db import migrations

MEN = "Adult Quran Course"
WOMEN = "Adult Quran Course (Women)"
D = "https://drive.google.com/file/d/{}/view?usp=sharing"
BOOKS = [  # (বইয়ের নাম, পুরুষদের কোর্সের ফাইল, মহিলাদের কোর্সের ফাইল); None = সেই কোর্সে নেই
    ("Noorani Qaida for Adults", "1AQVycuC_XJrJSVyPI1MEl5LuwI_JWp6H", "19evpRiRTbEeuCTAIj3hrSug4ITgjDUWV"),
    ("বড়দের নূরানী কায়দা", "1i67bnRq7zZIZX8Qp2bumtDpRwj8D_bt7", "1d4VSqYsVxmw8U5K3MUzquXpu5iVp2Hb2"),
    ("Daily Duas and Good Manners for Adults", "18kfmIWi3E6rPKNNhbEHosgb-e0Vvplb7", "18LbQrPhcHIuLnNBdb8kYQp1ME2OfRUY6"),
    ("বড়দের দৈনন্দিন আমলী দুআ ও আদব", "13xx_Wk9a7UbK5Dim4fm-XU9y9SjWf3ME", "155tU8rR8x38iU_9z_gb8T3jWs-JWKKAe"),
    ("Salah: All Its Duas and the 60 Rulings", "1dzSzWaB7DQesgQz09oysJjLUtKuX81i_", "1u0A6l6b1NHLQzEL9woBF92z_YlKO0_lk"),
    ("সালাত: সব দুআ ও দুই রাকাতের ৬০ মাসআলা", "1eT2ON7_rOwPVtOg2imnss7h4LP5wiFkU", "1JXfqPXGKTAOZ8QIrH7H1tpUujCD2bYoO"),
    ("The Essential Masail: Purity and Worship", "1JnP540CLta2Mog4jHBBTRAJEoTAAoPCT", "1O6raNojEc93taEm1UCVh0oSOLrcpb3tL"),
    ("জরুরি মাসআলা: পবিত্রতা ও ইবাদত", "1pmGmbb4_8XK_-FiLXXGKMlcX1hGDNUvX", "17RFIog-bZkzXvZzyLkggH_ZVuUMVsDBI"),
    ("Masail for Sisters: Purity, Worship and Family", None, "1qKQjBkFJTh2PgsFavFpiLf_0Y9PB6qn3"),
    ("বোনদের মাসআলা: পবিত্রতা, ইবাদত ও পরিবার", None, "1EIphzdY30KaTGHejEamgpABNz7X4utV9"),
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
