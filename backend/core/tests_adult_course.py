# -*- coding: utf-8 -*-
"""নতুন কোর্স Adult Quran Course (migration 0107) — যেকোনো বয়সের জন্য, একবারই তৈরি।"""
import importlib

from django.apps import apps as django_apps
from django.test import TestCase

from core.models import Course

mig = importlib.import_module("core.migrations.0107_adult_quran_course")


class AdultQuranCourse(TestCase):

    def test_the_course_exists_and_is_active(self):
        c = Course.objects.get(name="Adult Quran Course")
        self.assertTrue(c.is_active)
        self.assertNotIn("Ages", c.name)  # বয়সের কোনো সীমা নেই

    def test_running_again_does_not_make_a_second_one(self):
        mig.forwards(django_apps, None)
        mig.forwards(django_apps, None)
        self.assertEqual(Course.objects.filter(name__iexact="Adult Quran Course").count(), 1)

    def test_directors_see_it_in_the_course_list(self):
        from rest_framework.test import APIClient
        from core.models import User
        cl = APIClient()
        cl.force_authenticate(user=User.objects.create(username="boss", role="director"))
        r = cl.get("/api/courses/")
        self.assertEqual(r.status_code, 200)
        rows = r.data["results"] if isinstance(r.data, dict) else r.data
        self.assertIn("Adult Quran Course", [x["name"] for x in rows])


mig110 = importlib.import_module("core.migrations.0110_adult_courses_men_women")


class AdultCoursesMenAndWomen(TestCase):
    """0110: মহিলাদের কোর্স আলাদা (বই ১–৫), পুরুষদের কোর্স আগের নামে (বই ১–৪)।"""

    def _courses(self):
        return (Course.objects.get(name="Adult Quran Course"),
                Course.objects.get(name="Adult Quran Course (Women)"))

    def test_women_have_books_1_to_5_and_men_1_to_4(self):
        men, women = self._courses()
        self.assertEqual(women.books.count(), 10)
        self.assertEqual(men.books.count(), 8)
        self.assertFalse(men.books.filter(name__icontains="Sisters").exists())
        self.assertFalse(men.books.filter(name__contains="বোনদের").exists())
        self.assertTrue(women.books.filter(name__icontains="Sisters").exists())

    def test_each_course_opens_its_own_drive_copy(self):
        men, women = self._courses()
        for name, men_id, women_id in mig110.BOOKS:
            self.assertIn(women_id, women.books.get(name=name).file)
            if men_id:
                self.assertIn(men_id, men.books.get(name=name).file)
        # কোনো বই দুই কোর্সে ভাগ হয়নি
        self.assertFalse(set(men.books.values_list("pk", flat=True))
                         & set(women.books.values_list("pk", flat=True)))
        self.assertFalse(women.books.filter(staff_only=True).exists())

    def test_shelf_order_follows_book_order(self):
        men, women = self._courses()
        want = [n for n, _m, _w in mig110.BOOKS]
        self.assertEqual(list(women.books.order_by("id").values_list("name", flat=True)), want)
        self.assertEqual(list(men.books.order_by("id").values_list("name", flat=True)),
                         [n for n, m, _w in mig110.BOOKS if m])

    def test_running_again_changes_nothing(self):
        mig110.forwards(django_apps, None)
        mig110.forwards(django_apps, None)
        men, women = self._courses()
        self.assertEqual((men.books.count(), women.books.count()), (8, 10))
        self.assertEqual(Course.objects.filter(name__icontains="Adult").count(), 2)

    def test_both_show_the_bookshelf(self):
        # অ্যাপে isAdultCourse = নামে "adult" শব্দ → ব্যাগ নয়, বইয়ের তাক
        for c in self._courses():
            self.assertRegex(c.name, r"(?i)\badult\b")
