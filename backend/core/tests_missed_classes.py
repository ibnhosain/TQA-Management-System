# -*- coding: utf-8 -*-
"""মিস হওয়া ক্লাস ও মেকআপ — পরিচালকের চাওয়া:

  "কোন শিক্ষার্থীর ক্লাস মিসিং হলে তার তালিকা দেখতে পাবো, কয়টা ক্লাস মিস
   হয়েছে, সেগুলোর মেকআপ ক্লাসের তারিখ সেট করতে পারবো — রুটিনে আসবে।"

⚠️ আগের হিসাবের ফাঁক: মিস গোনা হতো Attendance-এর সারি থেকে, অথচ সারি তৈরি
হয় কেবল কেউ জয়েন করলে। একেবারে না-আসা শিক্ষার্থীর মিস তাই গোনাই হতো না।
"""
from datetime import timedelta

from django.test import TestCase
from django.utils import timezone


class MissedClassesAndMakeups(TestCase):

    def setUp(self):
        from rest_framework.test import APIClient
        from core.models import Attendance, ClassSession, Course, MissedClass, User, WaMessage
        self.Attendance, self.ClassSession = Attendance, ClassSession
        self.MissedClass, self.WaMessage = MissedClass, WaMessage
        self.today = timezone.localtime().date()
        self.boss = User.objects.create(username="boss", role="director", name_bn="পরিচালক")
        self.t = User.objects.create(username="ustad", role="teacher", name_bn="উস্তাদ")
        self.t2 = User.objects.create(username="ustad2", role="teacher", name_bn="অন্য উস্তাদ")
        self.c = Course.objects.create(name="Easy Noorani Qaida", teacher=self.t)
        self.came = User.objects.create(username="came", role="student", name_bn="এসেছে",
                                        teacher=self.t)
        self.away = User.objects.create(username="away", role="student", name_bn="আসেনি",
                                        teacher=self.t, phone="+8801700000000")
        self.other = User.objects.create(username="other", role="student", name_bn="অন্যের",
                                         teacher=self.t2)
        self.cl = APIClient()

    def as_(self, u):
        self.cl.force_authenticate(user=u)
        return self.cl

    def session(self, days_ago=2, status="done", students=None, **kw):
        s = self.ClassSession.objects.create(
            course=self.c, teacher=kw.pop("teacher", self.t),
            date=self.today - timedelta(days=days_ago), time="17:00",
            zoom_link="https://zoom.us/j/1", status=status, lecture_no=kw.pop("lecture_no", 3), **kw)
        s.students.set(students if students is not None else [self.came, self.away])
        return s

    def present(self, s, u):
        self.Attendance.objects.create(session=s, user=u, minutes=45)

    def missed(self, u=None, **q):
        r = self.as_(u or self.boss).get("/api/missed-classes/", q)
        self.assertEqual(r.status_code, 200, r.data)
        return r.data

    def future(self, days=3):
        return (self.today + timedelta(days=days)).isoformat()

    # ─────────── কে মিস করল ───────────

    def test_a_student_who_never_joined_is_counted(self):
        """⚠️ আসল ফাঁক — কোনো হাজিরার সারিই নেই, তবু মিস।"""
        s = self.session()
        self.present(s, self.came)
        rows = self.missed()
        self.assertEqual([(r["student"], r["reason"]) for r in rows], [(self.away.id, "absent")])
        self.assertEqual(rows[0]["lecture_no"], 3)
        self.assertEqual(rows[0]["teacher_name"], "উস্তাদ")

    def test_a_short_stay_is_a_miss_but_a_marked_one_is_not(self):
        s = self.session()
        self.Attendance.objects.create(session=s, user=self.came, minutes=5)
        self.Attendance.objects.create(session=s, user=self.away, minutes=0, marked_present=True)
        self.assertEqual([r["student"] for r in self.missed()], [self.came.id])

    def test_a_postponed_class_is_missed_by_everyone(self):
        self.session(status="postponed")
        rows = self.missed()
        self.assertEqual({r["student"] for r in rows}, {self.came.id, self.away.id})
        self.assertEqual({r["reason"] for r in rows}, {"postponed"})

    def test_upcoming_and_trial_classes_are_not_misses(self):
        self.session(days_ago=0, status="upcoming")
        self.session(days_ago=1, status="done", kind="trial")
        self.assertEqual(self.missed(), [])

    def test_fixing_attendance_later_removes_the_miss(self):
        s = self.session()
        self.assertEqual(len(self.missed()), 2)
        self.Attendance.objects.create(session=s, user=self.away, marked_present=True)
        self.assertEqual([r["student"] for r in self.missed()], [self.came.id])

    def test_the_record_outlives_the_60_day_cleanup(self):
        """ClassSession ৬০ দিন পর মুছে যায় — মিস আর তার তথ্য থেকে যায়।"""
        s = self.session()
        self.missed()
        s.delete()  # cleanup_old_classes-এর মতো সরাসরি মোছা
        rows = self.missed()
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["course_name"], "Easy Noorani Qaida")

    def test_the_summary_counts_per_student(self):
        self.session(days_ago=3)
        self.session(days_ago=2, students=[self.away])
        r = self.as_(self.boss).get("/api/missed-classes/summary/")
        self.assertEqual(r.status_code, 200, r.data)
        by = {x["student"]: x for x in r.data}
        self.assertEqual(by[self.away.id]["pending"], 2)
        self.assertEqual(by[self.came.id]["pending"], 1)
        self.assertEqual(r.data[0]["student"], self.away.id, "বেশি বাকি যার, সে আগে")

    # ─────────── মেকআপের তারিখ ───────────

    def test_scheduling_a_makeup_creates_a_class_for_that_student(self):
        self.session()
        m = [r for r in self.missed() if r["student"] == self.away.id][0]
        r = self.as_(self.boss).post(f"/api/missed-classes/{m['id']}/schedule/",
                                     {"date": self.future(), "time": "18:30"}, format="json")
        self.assertEqual(r.status_code, 200, r.data)
        row = r.data[0]
        self.assertEqual(row["status"], "scheduled")
        k = self.ClassSession.objects.get(pk=row["makeup"])
        self.assertEqual(k.kind, "makeup")
        self.assertEqual(list(k.students.all()), [self.away])
        self.assertEqual((k.teacher, k.lecture_no, k.zoom_link), (self.t, 3, "https://zoom.us/j/1"))
        self.assertEqual(k.date.isoformat(), self.future())
        # শিক্ষার্থীর ক্লাসের তালিকায় চলে আসে — জয়েন, হাজিরা সব আগের পথেই
        mine = self.as_(self.away).get("/api/classes/").data
        self.assertIn(k.id, [x["id"] for x in mine])
        # WhatsApp আউটবক্সে একটি বার্তা
        self.assertEqual(self.WaMessage.objects.filter(student=self.away, reason="makeup").count(), 1)

    def test_several_makeups_send_one_whatsapp(self):
        self.session(days_ago=3, students=[self.away])
        self.session(days_ago=2, students=[self.away])
        ids = [r["id"] for r in self.missed()]
        r = self.as_(self.boss).post("/api/missed-classes/schedule_many/", {"items": [
            {"id": ids[0], "date": self.future(2), "time": "18:00"},
            {"id": ids[1], "date": self.future(4), "time": "18:00"},
        ]}, format="json")
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual(self.WaMessage.objects.filter(student=self.away, reason="makeup").count(), 1)
        r = self.as_(self.boss).get("/api/missed-classes/upcoming/")
        self.assertEqual([x["makeup_date"] for x in r.data], [self.future(2), self.future(4)])

    def test_a_past_date_is_refused_and_nothing_is_saved(self):
        self.session(days_ago=3, students=[self.away])
        self.session(days_ago=2, students=[self.away])
        ids = [r["id"] for r in self.missed()]
        r = self.as_(self.boss).post("/api/missed-classes/schedule_many/", {"items": [
            {"id": ids[0], "date": self.future(2), "time": "18:00"},
            {"id": ids[1], "date": (self.today - timedelta(days=1)).isoformat(), "time": "18:00"},
        ]}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.ClassSession.objects.filter(kind="makeup").count(), 0,
                         "একটি ভুল হলে কোনোটিই বসবে না")

    def test_rescheduling_moves_the_same_makeup(self):
        self.session(students=[self.away])
        mid = self.missed()[0]["id"]
        url = f"/api/missed-classes/{mid}/schedule/"
        a = self.as_(self.boss).post(url, {"date": self.future(2), "time": "18:00"}, format="json").data[0]
        b = self.as_(self.boss).post(url, {"date": self.future(5), "time": "19:00"}, format="json").data[0]
        self.assertEqual(a["makeup"], b["makeup"])
        self.assertEqual(self.ClassSession.objects.filter(kind="makeup").count(), 1)
        self.assertEqual(b["makeup_date"], self.future(5))

    def test_attending_the_makeup_closes_the_miss(self):
        self.session(students=[self.away])
        mid = self.missed()[0]["id"]
        row = self.as_(self.boss).post(f"/api/missed-classes/{mid}/schedule/",
                                       {"date": self.future(), "time": "18:00"}, format="json").data[0]
        k = self.ClassSession.objects.get(pk=row["makeup"])
        self.present(k, self.away)
        k.status = "done"
        k.save()
        rows = self.missed()
        self.assertEqual([(r["id"], r["status"]) for r in rows], [(mid, "done")],
                         "হয়ে যাওয়া মেকআপ আলাদা মিস হিসেবে গোনা হবে না")

    def test_a_missed_makeup_needs_a_new_date_and_is_not_counted_twice(self):
        self.session(students=[self.away])
        mid = self.missed()[0]["id"]
        row = self.as_(self.boss).post(f"/api/missed-classes/{mid}/schedule/",
                                       {"date": self.future(), "time": "18:00"}, format="json").data[0]
        k = self.ClassSession.objects.get(pk=row["makeup"])
        k.date = self.today - timedelta(days=1)  # দিনটা পেরিয়ে গেল, শিক্ষার্থী আসেননি
        k.status = "done"
        k.save()
        rows = self.missed()
        self.assertEqual(len(rows), 1, "মিস হওয়া মেকআপ দ্বিতীয় মিস নয়")
        self.assertEqual(rows[0]["status"], "pending")
        self.assertEqual(rows[0]["missed_makeup_date"], k.date.isoformat())

    def test_waiving_cancels_an_untouched_makeup(self):
        self.session(students=[self.away])
        mid = self.missed()[0]["id"]
        row = self.as_(self.boss).post(f"/api/missed-classes/{mid}/schedule/",
                                       {"date": self.future(), "time": "18:00"}, format="json").data[0]
        r = self.as_(self.boss).post(f"/api/missed-classes/{mid}/set_status/",
                                     {"status": "waived"}, format="json")
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual(r.data["status"], "waived")
        self.assertFalse(self.ClassSession.objects.filter(pk=row["makeup"]).exists())
        self.assertEqual(self.missed(status="open"), [])

    def test_deleting_a_class_by_hand_drops_its_unscheduled_misses(self):
        s = self.session(status="postponed")
        self.assertEqual(len(self.missed()), 2)
        r = self.as_(self.boss).delete(f"/api/classes/{s.id}/")
        self.assertEqual(r.status_code, 204)
        self.assertEqual(self.missed(), [])

    # ─────────── কে কী দেখেন ───────────

    def test_students_and_teachers_see_only_their_own(self):
        self.session()
        self.session(teacher=self.t2, students=[self.other])
        self.assertEqual({r["student"] for r in self.missed(self.away)}, {self.away.id})
        self.assertEqual({r["student"] for r in self.missed(self.t)}, {self.came.id, self.away.id})
        self.assertEqual({r["student"] for r in self.missed(self.t2)}, {self.other.id})

    def test_only_director_or_admin_can_schedule(self):
        self.session(students=[self.away])
        mid = self.missed()[0]["id"]
        for u in (self.t, self.away):
            r = self.as_(u).post(f"/api/missed-classes/{mid}/schedule/",
                                 {"date": self.future(), "time": "18:00"}, format="json")
            self.assertEqual(r.status_code, 403)
        self.assertEqual(self.ClassSession.objects.filter(kind="makeup").count(), 0)

    def test_the_daily_job_records_misses(self):
        from core.scheduler import daily_work
        self.session()
        out = daily_work()
        self.assertEqual(out["missed"]["missed_found"], 2)
        self.assertEqual(self.MissedClass.objects.count(), 2)
