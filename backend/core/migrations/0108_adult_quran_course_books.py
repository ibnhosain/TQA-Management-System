"""Adult Quran Course-এর ৫টি বই — প্রতিটির ইংরেজি ও বাংলা সংস্করণ (মালিকের নির্দেশ, ২০২৬-১২-২৭)।

- বইগুলো মালিকের Drive ফোল্ডার 1UJOBGbO2x22dmvVoCENsNaG7u2Xw9AVZ-এর PDF সাবফোল্ডারে
  (লিংকে সবাই দেখতে পারে), অন্য কোর্সের (0086) মতো Drive লিংক।
- মালিকের নিয়ম: বাংলা সংস্করণের নাম বাংলায়, ইংরেজির নাম ইংরেজিতে।
- বড়দের কোর্স — অ্যাপে এর বই স্কুলব্যাগে নয়, বইয়ের তাকে দেখায় (নাম দেখে, isAdultCourse)।
- কোর্সে আগে থেকে থাকা বই সরানো হয় না; একই নামের বই থাকলে নতুন বানানো হয় না, লিংক হালনাগাদ হয়।
- ক্রম = বইয়ের ক্রম (তাকে এই ক্রমেই বসে)।
"""
from django.db import migrations

COURSE = "Adult Quran Course"
D = "https://drive.google.com/file/d/{}/view?usp=sharing"
BOOKS = [  # (নাম, Drive ফাইল আইডি)
    ("Noorani Qaida for Adults", "15De-x-3uH_oPCZ-TEMsX_UJWnhT6tYfJ"),
    ("বড়দের নূরানী কায়দা", "1TNYSQRhETSksZ1lRcTt4l5q4ajfLRwyL"),
    ("Daily Duas and Good Manners for Adults", "1E7jNj2irkOlnTh2O0xjfaX3os5tTUf3Y"),
    ("বড়দের দৈনন্দিন আমলী দুআ ও আদব", "1BcBCcNWT8hvN29tWQMXiq7kUzUao4D9X"),
    ("Salah: All Its Duas and the 60 Rulings", "1XJBfcQysSSr0_uPtFBJ3wFiCTWdLnnEf"),
    ("সালাত: সব দুআ ও দুই রাকাতের ৬০ মাসআলা", "1cE7maYXRahdhbmKx5njmf04nUriELZfd"),
    ("The Essential Masail: Purity and Worship", "1YLRs3PVD0puCa1j9feBassFu3m9y3JqU"),
    ("জরুরি মাসআলা: পবিত্রতা ও ইবাদত", "1RBt8aTD1tZnG-8JB07qbE-f-eSqszIJn"),
    ("Masail for Sisters: Purity, Worship and Family", "1jhi_jkh7-Nm9LE0n8qBuDVqHDRISh5YZ"),
    ("বোনদের মাসআলা: পবিত্রতা, ইবাদত ও পরিবার", "1814sgmdt4ErKy7JlUFpp4dM0GvFMuSWP"),
]


def forwards(apps, schema_editor):
    Course = apps.get_model("core", "Course")
    AcademicBook = apps.get_model("core", "AcademicBook")
    course = Course.objects.filter(name__iexact=COURSE).first()
    if course is None:
        return
    for name, fid in BOOKS:
        book, _ = AcademicBook.objects.get_or_create(name=name, defaults={"file": D.format(fid)})
        book.file, book.staff_only = D.format(fid), False
        book.save()
        course.books.add(book)


class Migration(migrations.Migration):
    dependencies = [("core", "0107_adult_quran_course")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
