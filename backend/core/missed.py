"""TQA-MS — মিস হওয়া ক্লাস আর মেকআপ (core/missed.py)

পরিচালক দেখতে চান কোন শিক্ষার্থীর কয়টা ক্লাস মিস হয়েছে, আর প্রতিটির জন্য
মেকআপ ক্লাসের তারিখ বসাতে চান।

মিস ধরা হয় দুইভাবে:
  • "absent"    — ক্লাস হয়েছে (সম্পন্ন, বা উস্তাদ শেষ করেছেন), কিন্তু
                  শিক্ষার্থীর হাজিরা পাকা হয়নি। কেউ একেবারে জয়েনই না করলে
                  Attendance-এর কোনো সারিই থাকে না — তাই হাজিরার সারি গুনে
                  মিস বের করা যায় না, ক্লাসের তালিকা থেকে বের করতে হয়।
  • "postponed" — ক্লাসটাই স্থগিত হয়েছে, তাই তালিকার সব শিক্ষার্থীর মিস।

sync_missed_classes() তিনটি কাজ করে:
  ১) নতুন মিস পেলে MissedClass সারি বানায়;
  ২) যে সারি আর মিস নয় (পরে হাজিরা ঠিক করা হয়েছে, স্থগিত ক্লাস পরে
     সম্পন্ন চিহ্নিত হয়েছে) এবং যার মেকআপ এখনো ঠিক হয়নি — সেটি মুছে দেয়;
  ৩) ঠিক-হওয়া মেকআপগুলো দেখে: শিক্ষার্থী এসেছেন → "done"; ক্লাস স্থগিত হয়েছে
     বা তারিখ পেরিয়েছে অথচ আসেননি → আবার "pending" (নতুন তারিখ লাগবে)।

কখন চলে: রোজের কাজে (ClassSession ৬০ দিন পর মোছার আগে, যাতে কোনো মিস হারিয়ে
না যায়) আর "Missed Classes" পাতা খুললে — দুবারই ডাটাবেস এমনিতেই জাগা থাকে।
"""
from datetime import timedelta

from django.db.models import Q
from django.utils import timezone

# ClassSession এর চেয়ে পুরনো থাকে না (tasks.cleanup_old_classes)
LOOKBACK_DAYS = 60


def _present_pairs(session_ids):
    from .models import Attendance
    if not session_ids:
        return set()
    return set(
        Attendance.objects.filter(session_id__in=session_ids)
        .filter(Q(marked_present=True) | Q(minutes__gte=Attendance.MIN_PRESENT_MINUTES))
        .values_list("session_id", "user_id")
    )


def _record_new_misses(today):
    from .models import ClassSession, MissedClass
    since = today - timedelta(days=LOOKBACK_DAYS)
    sessions = list(
        ClassSession.objects.filter(date__gte=since)
        # ক্লাস হয়েছে, অথবা স্থগিত। "আসন্ন" ক্লাসে কেউ আসেননি মানে তখনো মিস নয়।
        .filter(Q(status__in=["done", "postponed"]) | Q(teacher_finished=True))
        # ট্রায়াল ক্লাস ভর্তির আগের; মেকআপ ক্লাস নিজের মিস-সারির ভেতরেই দেখা হয়
        .exclude(kind="trial")
        .filter(makeup_for__isnull=True)
        .select_related("course", "teacher")
        .prefetch_related("students")
    )
    present = _present_pairs([s.id for s in sessions])
    existing = {
        (sid, uid): (pk, status, reason)
        for pk, sid, uid, status, reason in MissedClass.objects.filter(
            session__isnull=False, session__date__gte=since
        ).values_list("id", "session_id", "student_id", "status", "reason")
    }
    new, still_missed = [], set()
    reason_fix = {"absent": [], "postponed": []}
    for s in sessions:
        reason = "postponed" if s.status == "postponed" else "absent"
        for st in s.students.all():
            if st.role != "student":
                continue
            key = (s.id, st.id)
            if key in present:
                continue
            still_missed.add(key)
            row = existing.get(key)
            if row is None:
                new.append(MissedClass(
                    student=st,
                    session=s,
                    course=s.course,
                    course_name=s.course.name if s.course_id else "",
                    teacher_id=s.teacher_id,
                    teacher_name=s.teacher.name_bn if s.teacher_id and s.teacher else "",
                    class_date=s.date,
                    class_time=s.time,
                    lecture_no=s.lecture_no,
                    reason=reason,
                ))
            elif row[1] == "pending" and row[2] != reason:
                reason_fix[reason].append(row[0])
    if new:
        # দুজন একসাথে পাতা খুললেও একই মিস দুবার ওঠে না (unique + ignore_conflicts)
        MissedClass.objects.bulk_create(new, ignore_conflicts=True)
    for reason, ids in reason_fix.items():
        if ids:
            MissedClass.objects.filter(id__in=ids).update(reason=reason)
    # আর মিস নয় — কেবল যেগুলোর মেকআপ এখনো ঠিক হয়নি। মেকআপ ঠিক হয়ে গেলে
    # বা পরিচালক নিজে কিছু ঠিক করলে সেটা তাঁর সিদ্ধান্ত, মুছে ফেলা যাবে না।
    gone = [pk for key, (pk, status, _r) in existing.items()
            if status == "pending" and key not in still_missed]
    if gone:
        MissedClass.objects.filter(id__in=gone, status="pending", makeup__isnull=True).delete()
    return len(new)


def _settle_makeups(today):
    from .models import MissedClass
    rows = list(MissedClass.objects.filter(status="scheduled").select_related("makeup"))
    if not rows:
        return 0
    present = _present_pairs([m.makeup_id for m in rows if m.makeup_id])
    done, again, lost = [], [], []
    for m in rows:
        s = m.makeup
        if s is None:
            lost.append(m.id)  # মেকআপ ক্লাসটি মুছে ফেলা হয়েছে
        elif (s.id, m.student_id) in present:
            done.append(m.id)
        elif s.status == "postponed" or s.date < today or s.status == "done":
            again.append(m)  # মেকআপটাও হলো না — নতুন তারিখ লাগবে
        elif (s.date, s.time) != (m.makeup_date, m.makeup_time):
            # ক্লাসের তালিকা থেকে মেকআপের সময় বদলানো হয়েছে — এখানেও তা-ই
            MissedClass.objects.filter(pk=m.pk).update(makeup_date=s.date, makeup_time=s.time)
    if done:
        MissedClass.objects.filter(id__in=done).update(status="done", updated_at=timezone.now())
    if lost:
        MissedClass.objects.filter(id__in=lost).update(
            status="pending", makeup_date=None, makeup_time=None, updated_at=timezone.now())
    for m in again:
        m.status = "pending"
        # ক্লাসের তালিকা থেকে তারিখ বদলানো হলে আসল তারিখটিই
        m.missed_makeup_date = m.makeup.date
        m.makeup = None
        m.makeup_date = None
        m.makeup_time = None
        m.save(update_fields=["status", "missed_makeup_date", "makeup", "makeup_date",
                              "makeup_time", "updated_at"])
    return len(done)


def sync_missed_classes():
    today = timezone.localtime().date()
    return {"missed_found": _record_new_misses(today), "makeups_done": _settle_makeups(today)}
