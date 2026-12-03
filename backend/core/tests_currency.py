# -*- coding: utf-8 -*-
"""💵 মুদ্রা প্রত্যেকের আলাদা — পরিচালক যার জন্য যেটা বাছেন (৳ বা $)। (২০২৬-১২-০৩)

আগে উস্তাদের বেতন, বেতন-পেমেন্ট আর রিসিট সবসময় ৳ ধরা হতো। এখন:
• উস্তাদের বেতনের মুদ্রা (salary_currency); পেমেন্ট ও ভাউচার সেই মুদ্রায়।
• নতুনদের ডিফল্ট ডলার; আগের সবার যা ছিল তা-ই থাকে।
• ট্রায়াল থেকে ভর্তি হলে প্রস্তাবের ফি ও অতিথির মুদ্রা — আগে সবসময় ৳3500 বসত।
"""
from django.apps import apps as django_apps
from django.test import TestCase
from rest_framework.test import APIClient

from core.models import Admission, Course, SentReceipt, TeacherPayment, TrialReport, User


class CurrencyPerPerson(TestCase):

    def setUp(self):
        self.boss = User.objects.create(username="boss", role="director")
        self.client = APIClient()
        self.client.force_authenticate(user=self.boss)

    def test_new_people_default_to_dollars(self):
        u = User.objects.create(username="new", role="teacher")
        self.assertEqual(u.salary_currency, "USD")
        self.assertEqual(u.fee_currency, "USD")

    def test_salary_currency_is_saved_from_the_form(self):
        t = User.objects.create(username="t1", role="teacher", monthly_salary=100)
        r = self.client.patch(f"/api/users/{t.id}/", {"salary_currency": "BDT"}, format="json")
        self.assertEqual(r.status_code, 200, r.data)
        t.refresh_from_db()
        self.assertEqual(t.salary_currency, "BDT")
        self.assertEqual(r.data["salary_currency"], "BDT")

    def test_salary_payment_takes_the_teachers_currency(self):
        t = User.objects.create(username="t2", role="teacher", monthly_salary=8000,
                                salary_currency="BDT")
        r = self.client.post("/api/salaries/", {"teacher": t.id, "amount": 8000,
                                                "month_label": "ডিসেম্বর ২০২৬"}, format="json")
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(TeacherPayment.objects.get(teacher=t).currency, "BDT")
        self.assertEqual(r.data["currency"], "BDT")

    def test_receipt_takes_the_recipients_currency(self):
        t = User.objects.create(username="t3", role="teacher", salary_currency="USD")
        s = User.objects.create(username="s3", role="student", fee_currency="BDT")
        for to in (t, s):
            r = self.client.post("/api/receipts/", {"to_user": to.id, "kind": "Voucher",
                                                    "month_label": "x", "amount": 10,
                                                    "method": "Bank"}, format="json")
            self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(SentReceipt.objects.get(to_user=t).currency, "USD")
        self.assertEqual(SentReceipt.objects.get(to_user=s).currency, "BDT")

    def test_trial_admission_uses_the_offer_fee_and_currency(self):
        """⚠️ আগে সবসময় ৳3500 বসত — প্রস্তাবে $40 থাকলেও।"""
        c = Course.objects.create(name="Easy Qaida")
        g = User.objects.create(username="g", role="trial", fee_currency="USD", trial_course=c)
        TrialReport.objects.create(student=g, offer_fee=40)
        r = self.client.post(f"/api/trials/{g.id}/convert/", {"course": c.id}, format="json")
        self.assertIn(r.status_code, (200, 201), r.data)
        g.refresh_from_db()
        self.assertEqual((g.role, g.monthly_fee, g.fee_currency), ("student", 40, "USD"))

    def test_new_admission_defaults_to_dollars(self):
        a = Admission.objects.create(kind="admission", name="Zaid", contact="x")
        r = self.client.post(f"/api/admissions/{a.id}/accept/", {}, format="json")
        self.assertIn(r.status_code, (200, 201), r.data)
        s = User.objects.get(username=r.data["username"])
        self.assertEqual((s.monthly_fee, s.fee_currency), (35, "USD"))

    def test_admission_in_taka_when_chosen(self):
        a = Admission.objects.create(kind="admission", name="Saif", contact="x")
        r = self.client.post(f"/api/admissions/{a.id}/accept/", {"currency": "BDT"}, format="json")
        s = User.objects.get(username=r.data["username"])
        self.assertEqual((s.monthly_fee, s.fee_currency), (3500, "BDT"))

    def test_old_receipts_get_the_students_currency(self):
        """migration 0105: আগের রিসিট প্রাপকের নিজের মুদ্রা পায়, উস্তাদের থাকে ৳।"""
        import importlib
        mig = importlib.import_module("core.migrations.0105_currency_per_person")
        s = User.objects.create(username="s4", role="student", fee_currency="USD")
        t = User.objects.create(username="t4", role="teacher")
        SentReceipt.objects.create(to_user=s, kind="Fee", month_label="x", amount=30,
                                   method="Bank", currency="BDT")
        SentReceipt.objects.create(to_user=t, kind="Salary", month_label="x", amount=9000,
                                   method="Bank", currency="BDT")
        mig.receipts_from_people(django_apps, None)
        self.assertEqual(SentReceipt.objects.get(to_user=s).currency, "USD")
        self.assertEqual(SentReceipt.objects.get(to_user=t).currency, "BDT")
