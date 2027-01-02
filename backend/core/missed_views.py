"""মিস হওয়া ক্লাস ও মেকআপের তারিখ — /api/missed-classes/

কে কী পান:
  • পরিচালক ও এডমিন: সব শিক্ষার্থীর মিস দেখেন, মেকআপের তারিখ বসান, বাতিল
    করেন, "মেকআপ লাগবে না" বা "মেকআপ হয়েছে" চিহ্ন দেন।
  • উস্তাদ: কেবল নিজের শিক্ষার্থীর (বা নিজের নেওয়া ক্লাসের) মিস — শুধু দেখা।
  • শিক্ষার্থী: কেবল নিজের মিস আর মেকআপের তারিখ — শুধু দেখা।

মেকআপ ক্লাস নিজেই একটি ClassSession (kind="makeup") — তাই ক্লাসের তালিকা,
জুম জয়েন, হাজিরা, রিমাইন্ডার সব আগের মতোই চলে। হিসাবের নিয়ম core/missed.py-তে।
"""
from datetime import date as _date, datetime, time as _time

from django.db import transaction
from django.db.models import Count, Min, Q
from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .missed import sync_missed_classes
from .models import ClassSession, MissedClass, Routine, User, WaMessage
from .permissions import IsAdminLevel

ADMINS = ("director", "admin")
OPEN = ("pending", "scheduled")


class MissedClassSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.name_bn", read_only=True)
    student_code = serializers.CharField(source="student.student_id", read_only=True)
    makeup_status = serializers.SerializerMethodField()
    makeup_teacher_name = serializers.SerializerMethodField()

    class Meta:
        model = MissedClass
        fields = [
            "id", "student", "student_name", "student_code", "session", "course", "course_name",
            "teacher_id", "teacher_name", "class_date", "class_time", "lecture_no", "reason",
            "status", "makeup", "makeup_date", "makeup_time", "makeup_status",
            "makeup_teacher_name", "missed_makeup_date", "note", "created_at", "updated_at",
        ]

    def get_makeup_status(self, m):
        s = m.makeup
        if s is None:
            return None
        return "awaiting_review" if s.teacher_finished and s.status == "upcoming" else s.status

    def get_makeup_teacher_name(self, m):
        s = m.makeup
        return s.teacher.name_bn if s is not None and s.teacher_id and s.teacher else ""


def _parse_date(v):
    try:
        return _date.fromisoformat(str(v)[:10])
    except (TypeError, ValueError):
        return None


def _parse_time(v):
    try:
        return _time.fromisoformat(str(v)[:8] if str(v).count(":") >= 2 else str(v)[:5])
    except (TypeError, ValueError):
        return None


def _when(d, t, person=None):
    from .tasks import _when_for
    return _when_for(timezone.make_aware(datetime.combine(d, t)), person, with_day=True)


def _routine_of(m):
    """শিক্ষার্থীর এই কোর্সের চালু রুটিন — জুম লিংক/উস্তাদ/সময়ের শেষ ভরসা।"""
    if not m.course_id:
        return None
    return (Routine.objects.filter(course_id=m.course_id, students=m.student, is_active=True)
            .order_by("id").first())


def _teacher_for(m, data):
    tid = data.get("teacher_id")
    if tid:
        t = User.objects.filter(pk=tid, role="teacher").first()
        if t is None:
            raise ValueError("Please choose a valid teacher.")
        return t
    s = m.session
    if s is not None and s.teacher_id:
        return s.teacher
    if m.teacher_id:
        t = User.objects.filter(pk=m.teacher_id, role="teacher").first()
        if t:
            return t
    if m.student.teacher_id:
        return m.student.teacher
    r = _routine_of(m)
    if r is not None:
        return r.teacher
    return m.course.teacher if m.course_id and m.course.teacher_id else None


def _zoom_for(m, data):
    link = (data.get("zoom_link") or "").strip()
    if link:
        return link, (data.get("zoom_link_2") or "").strip()
    s = m.session
    if s is not None and s.zoom_link:
        return s.zoom_link, s.zoom_link_2 or ""
    r = _routine_of(m)
    if r is not None and r.zoom_link:
        return r.zoom_link, r.zoom_link_2 or ""
    return "", ""


def _check(m, data, today, now_time):
    """একটি মেকআপের অনুরোধ যাচাই — ভুল হলে ValueError (শিক্ষার্থী-বান্ধব বার্তা)।"""
    if m.status in ("done", "waived"):
        raise ValueError("This missed class is already closed. Reopen it first.")
    if not m.course_id:
        raise ValueError("The course of this class no longer exists.")
    d = _parse_date(data.get("date"))
    t = _parse_time(data.get("time"))
    if d is None or t is None:
        raise ValueError("Please give both a date and a time.")
    if d < today or (d == today and t <= now_time):
        raise ValueError("That date and time have already passed.")
    zoom, zoom2 = _zoom_for(m, data)
    if not zoom.startswith(("https://", "http://")):
        raise ValueError("Please add a Zoom link for the make-up class.")
    try:
        dur = int(data.get("duration_min") or 0)
    except (TypeError, ValueError):
        dur = 0
    if dur <= 0:
        s = m.session
        r = None if s is not None else _routine_of(m)
        dur = (s.duration_min if s is not None else (r.duration_min if r else 60)) or 60
    return {"date": d, "time": t, "zoom": zoom, "zoom2": zoom2, "dur": min(dur, 240),
            "teacher": _teacher_for(m, data), "note": (data.get("note") or "").strip()[:300]}


def _untouched(s):
    """এখনো শুরু হয়নি, কেউ জয়েনও করেননি — তাই নিশ্চিন্তে সরানো/বদলানো যায়।"""
    return s is not None and s.status == "upcoming" and not s.teacher_finished \
        and not s.attendance.exists()


def _apply(m, p):
    """মেকআপ ক্লাস তৈরি করে (বা আগেরটির তারিখ বদলায়) আর মিস-সারিতে বসায়।"""
    s = m.makeup
    if _untouched(s):
        s.date, s.time, s.duration_min = p["date"], p["time"], p["dur"]
        s.zoom_link, s.zoom_link_2 = p["zoom"], p["zoom2"]
        s.teacher = p["teacher"]
        s.reminder_sent = False
        s.join_mode_override = "auto"
        s.save()
    else:
        s = ClassSession.objects.create(
            course_id=m.course_id, teacher=p["teacher"], date=p["date"], time=p["time"],
            duration_min=p["dur"], zoom_link=p["zoom"], zoom_link_2=p["zoom2"],
            lecture_no=m.lecture_no or 1, kind="makeup", makeup_for=m,
        )
        s.students.set([m.student])
    m.makeup = s
    m.makeup_date, m.makeup_time = p["date"], p["time"]
    m.status = "scheduled"
    if p["note"]:
        m.note = p["note"]
    m.save()
    return s


def _tell(scheduled):
    """scheduled: [(MissedClass, ClassSession)] — প্রত্যেক শিক্ষার্থী একটিমাত্র
    WhatsApp পান, যাতে পাঁচটা তারিখ বসালে পাঁচটা আলাদা বার্তা না যায়।"""
    from .views import admins, notify
    by_student = {}
    for m, s in scheduled:
        by_student.setdefault(m.student_id, []).append((m, s))
    for items in by_student.values():
        st = items[0][0].student
        lines = [
            f"{m.course_name or s.course.name} (missed class of {m.class_date.day} "
            f"{m.class_date:%b}) on {_when(s.date, s.time)}"
            for m, s in items
        ]
        teachers = {s.teacher for _m, s in items if s.teacher_id}
        notify(f"📅 Make-up class for {st.name_bn}: " + "; ".join(lines) + ".",
               [st, *teachers, *admins()])
        if st.phone:
            parts = "; ".join(
                f"{m.course_name or s.course.name} — {_when(s.date, s.time, st)}" for m, s in items
            )
            plural = "classes" if len(items) > 1 else "class"
            WaMessage.objects.create(
                to_name=st.name_bn, student=st, phone=st.phone, reason="makeup",
                text=(f"Assalamu Alaikum {st.name_bn}, make-up {plural} for your missed "
                      f"{plural} {'have' if len(items) > 1 else 'has'} been set: {parts}. "
                      f"Please join on time, insha'Allah. — Tarbiyatul Quran Academy"),
            )


class MissedClassViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = MissedClassSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        u = self.request.user
        qs = MissedClass.objects.select_related("student", "makeup", "makeup__teacher")
        if u.role in ADMINS:
            return qs
        if u.role == "teacher":
            # 🔒 ক্লাসের তালিকার একই নিয়ম — নিজের নেওয়া ক্লাস, অথবা নিজের শিক্ষার্থী
            return qs.filter(Q(teacher_id=u.id) | Q(student__teacher=u))
        if u.role == "student":
            return qs.filter(student=u)
        return qs.none()

    def _filtered(self, request):
        qs = self.get_queryset()
        p = request.query_params
        if p.get("student"):
            qs = qs.filter(student_id=p["student"])
        st = p.get("status")
        if st == "open":
            qs = qs.filter(status__in=OPEN)
        elif st:
            qs = qs.filter(status__in=[x for x in st.split(",") if x])
        return qs

    def list(self, request, *args, **kwargs):
        sync_missed_classes()
        return Response(self.get_serializer(self._filtered(request), many=True).data)

    @action(detail=False)
    def summary(self, request):
        """শিক্ষার্থী ধরে গোনা — কার কয়টা মিস, কয়টার মেকআপ বাকি, পরের মেকআপ কবে।"""
        sync_missed_classes()
        today = timezone.localtime().date()
        rows = (
            self.get_queryset().order_by()
            .values("student_id", "student__name_bn", "student__student_id")
            .annotate(
                total=Count("id", distinct=True),
                pending=Count("id", filter=Q(status="pending"), distinct=True),
                scheduled=Count("id", filter=Q(status="scheduled"), distinct=True),
                done=Count("id", filter=Q(status="done"), distinct=True),
                waived=Count("id", filter=Q(status="waived"), distinct=True),
                last_missed=Min("class_date", filter=Q(status="pending")),
                next_makeup=Min("makeup_date", filter=Q(status="scheduled", makeup_date__gte=today)),
            )
        )
        courses = {}
        for sid, name in self.get_queryset().order_by().values_list("student_id", "course_name").distinct():
            if name:
                courses.setdefault(sid, set()).add(name)
        out = [{
            "student": r["student_id"],
            "student_name": r["student__name_bn"],
            "student_code": r["student__student_id"],
            "total": r["total"], "pending": r["pending"], "scheduled": r["scheduled"],
            "done": r["done"], "waived": r["waived"],
            "oldest_pending": r["last_missed"], "next_makeup": r["next_makeup"],
            "courses": sorted(courses.get(r["student_id"], ())),
        } for r in rows]
        out.sort(key=lambda x: (-x["pending"], -x["scheduled"], x["student_name"] or ""))
        return Response(out)

    @action(detail=False, methods=["get"])
    def upcoming(self, request):
        """রুটিনের পাতার জন্য — সামনের মেকআপ ক্লাসগুলো (তারিখ ধরে)। কোনো হিসাব
        চালায় না, শুধু পড়ে।"""
        today = timezone.localtime().date()
        qs = (self.get_queryset().filter(status="scheduled", makeup_date__gte=today)
              .order_by("makeup_date", "makeup_time"))
        return Response(self.get_serializer(qs[:200], many=True).data)

    def _schedule_items(self, items):
        if not isinstance(items, list) or not items:
            return Response({"error": "Nothing to schedule."}, status=400)
        if len(items) > 60:
            return Response({"error": "Please schedule at most 60 classes at a time."}, status=400)
        now = timezone.localtime()
        today, now_time = now.date(), now.time()
        def _id(it):
            try:
                return int(it.get("id")) if isinstance(it, dict) else None
            except (TypeError, ValueError):
                return None
        ids = [_id(it) for it in items]
        rows = {m.id: m for m in MissedClass.objects.select_related(
            "student", "student__teacher", "session", "session__teacher", "course",
            "course__teacher", "makeup").filter(id__in=ids)}
        plans = []
        for it in items:
            m = rows.get(_id(it))
            if m is None:
                return Response({"error": "A missed class was not found — please refresh."}, status=400)
            try:
                plans.append((m, _check(m, it, today, now_time)))
            except ValueError as e:
                when = f"{m.class_date.day} {m.class_date:%b}"
                return Response({"error": f"{m.student.name_bn} · {when}: {e}", "id": m.id}, status=400)
        with transaction.atomic():
            done = [(m, _apply(m, p)) for m, p in plans]
        try:
            _tell(done)
        except Exception:  # খবর পাঠাতে সমস্যা হলেও তারিখগুলো ঠিকই বসেছে
            pass
        fresh = self.get_queryset().filter(id__in=[m.id for m, _s in done])
        return Response(self.get_serializer(fresh, many=True).data)

    @action(detail=True, methods=["post"], permission_classes=[IsAdminLevel])
    def schedule(self, request, pk=None):
        """একটি মিস হওয়া ক্লাসের মেকআপের তারিখ বসানো (আগে বসানো থাকলে বদলানো)।"""
        self.get_object()
        return self._schedule_items([{**request.data, "id": int(pk)}])

    @action(detail=False, methods=["post"], permission_classes=[IsAdminLevel])
    def schedule_many(self, request):
        """একসাথে কয়েকটি মেকআপ — items: [{id, date, time, zoom_link?, teacher_id?,
        duration_min?}]। একটিও ভুল হলে কোনোটিই বসে না।"""
        return self._schedule_items(request.data.get("items"))

    @action(detail=True, methods=["post"], permission_classes=[IsAdminLevel])
    def set_status(self, request, pk=None):
        """pending (মেকআপ বাতিল/আবার খোলা), waived (লাগবে না), done (হাতে চিহ্ন)।"""
        from .views import notify
        m = self.get_object()
        new = request.data.get("status")
        if new not in ("pending", "waived", "done"):
            return Response({"error": "Unknown status."}, status=400)
        s = m.makeup
        with transaction.atomic():
            cancelled = None
            if new in ("pending", "waived") and _untouched(s):
                cancelled = (s.date, s.time, s.teacher if s.teacher_id else None)
                s.delete()
                m.makeup = None
            if new == "pending":
                m.makeup = None
                m.makeup_date = m.makeup_time = None
            m.status = new
            if "note" in request.data:
                m.note = (request.data.get("note") or "").strip()[:300]
            m.save()
        if cancelled:
            d, t, teacher = cancelled
            notify(f"The make-up class for {m.student.name_bn} ({m.course_name}) on "
                   f"{_when(d, t)} has been cancelled.",
                   [m.student] + ([teacher] if teacher else []))
        return Response(self.get_serializer(m).data)
