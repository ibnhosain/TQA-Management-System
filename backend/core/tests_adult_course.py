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
