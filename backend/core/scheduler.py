"""TQA-MS — সার্ভারের নিজের পাহারাদার (core/scheduler.py)

রোজের ক্লাস তৈরি আর মাসিক বকেয়া আগে চলত কেবল cron-job.org (বাইরের ফ্রি
সার্ভিস) ডাকলে। সেটা বন্ধ হলে কেউ টের পেতেন না — ৭ দিনের মধ্যে সবার
ক্লাস উধাও হতো। আর মাসের ১ তারিখের একমাত্র ডাকটি ব্যর্থ হলে সে মাসের
বকেয়া কখনোই তৈরি হতো না (কাজটি কেবল চলতি মাস দেখে, পরে আর ধরে না)।

এখন সার্ভার নিজেই প্রতি মিনিটে দেখে কোন কাজ "বাকি" — সময় হয়ে গেছে অথচ
এই সময়কালের জন্য এখনো হয়নি — আর থাকলে চালায়। ব্যর্থ হলে পরের মিনিটে
আবার চেষ্টা। cron-job.org ব্যাকআপ হিসেবে থাকে; দুজনই run_job() দিয়ে ঢোকে,
তাই কোনো কাজ দুবার হয় না।
"""
import logging
import os
import threading
import time
from datetime import datetime, timedelta

from django.core.signals import request_started
from django.db import connection
from django.db.models import Q
from django.utils import timezone

log = logging.getLogger("tqa.scheduler")

# প্রসেস মাঝপথে মরে গেলে (ডিপ্লয়/রিস্টার্ট) দাবিটা এতক্ষণ পর বাসি ধরা হয়।
# কাজগুলো কয়েক সেকেন্ডের, তাই ৩০ মিনিট যথেষ্ট উদার।
STALE_CLAIM = timedelta(minutes=30)
TICK_SECONDS = 60
# রাত ২টা — মধ্যরাত পেরোনো ক্লাস শেষ হওয়ার সময় দিতে (cron-এর আগের সময়ই)
DAILY_AT = (2, 0)
# মাসের ১ তারিখ ভোর ৫টা (cron-এর আগের সময়ই); এর পরে মাসের যেকোনো দিনে ধরে নেয়
MONTHLY_AT = (5, 0)


def run_job(name, key, fn, trigger):
    """`key` সময়কালের জন্য কাজটি ঠিক একবার চালায়।

    ফেরত (status, result):
      ("ran", fn-এর ফল)  — এইমাত্র চালানো হলো
      ("done", None)     — এই সময়কালের জন্য আগেই হয়ে গেছে
      ("busy", None)     — অন্য কেউ এই মুহূর্তে চালাচ্ছে
    fn() ব্যর্থ হলে দাবি ছেড়ে দেয় (পরের বার আবার চেষ্টা হবে), ত্রুটি লিখে
    রাখে এবং exception আবার ছুড়ে দেয়।
    """
    from .models import ScheduledJob

    ScheduledJob.objects.get_or_create(name=name)
    now = timezone.now()
    # ⚠️ দাবিটা একটিমাত্র UPDATE। দুজন একই মুহূর্তে এলে ডাটাবেস সারিটি লক
    # করে; দ্বিতীয়জন প্রথমজনের পরে শর্তটি নতুন করে মেলায় এবং ০ সারি পায়।
    # তাই পাহারাদারের সব worker আর cron-job.org একসাথে ডাকলেও কাজ একবারই।
    won = (
        ScheduledJob.objects.filter(name=name)
        .exclude(done_key=key)
        .filter(~Q(claimed_key=key) | Q(claimed_at__lt=now - STALE_CLAIM))
        .update(claimed_key=key, claimed_at=now)
    )
    if not won:
        done = ScheduledJob.objects.filter(name=name, done_key=key).exists()
        return ("done" if done else "busy"), None
    try:
        result = fn()
    except Exception as exc:
        ScheduledJob.objects.filter(name=name, claimed_key=key).update(
            claimed_key="",
            claimed_at=None,
            last_error=f"{type(exc).__name__}: {exc}"[:2000],
            last_error_at=timezone.now(),
        )
        log.exception("scheduled job %s (%s) failed via %s", name, key, trigger)
        raise
    ScheduledJob.objects.filter(name=name).update(
        done_key=key,
        claimed_key="",
        claimed_at=None,
        last_run_at=timezone.now(),
        last_trigger=trigger,
        last_result=result if isinstance(result, dict) else {"result": result},
        last_error="",
        last_error_at=None,
    )
    log.info("scheduled job %s (%s) done via %s: %s", name, key, trigger, result)
    return "ran", result


def daily_work():
    from .missed import sync_missed_classes
    from .tasks import (auto_postpone_missed_classes, cleanup_old_classes,
                        generate_routine_sessions)
    try:
        return {
            "created": generate_routine_sessions(),
            "auto_postponed": auto_postpone_missed_classes(),
            # ⚠️ পুরনো ক্লাস মোছার আগে — নইলে ৬০ দিন পেরোনো মিস আর ধরা পড়ত না
            "missed": sync_missed_classes(),
            "deleted_old_classes": cleanup_old_classes(),
        }
    finally:
        _schedule["dirty"] = True  # নতুন/স্থগিত ক্লাস — রিমাইন্ডারের তালিকা নতুন করে


def monthly_work():
    from .tasks import generate_monthly_dues
    return {"created": generate_monthly_dues()}


def reminders_work():
    from .tasks import queue_class_reminders
    try:
        return {"reminded": queue_class_reminders()}
    finally:
        # পাঠানো ক্লাস তালিকা থেকে সরুক (ডাটাবেস এই মুহূর্তে জাগাই আছে)
        _schedule["dirty"] = True


# ─────────────── ক্লাস রিমাইন্ডার — ডাটাবেস কেবল দরকারে ───────────────
# ⚠️ Neon-এর বিল হয় ডাটাবেস যত ঘণ্টা জেগে থাকে তার ওপর (৫ মিনিট কোনো
# query না এলে ঘুমায়)। আগে "reminders" কাজ প্রতি মিনিটে, প্রতিটি worker-এ,
# ডাটাবেসে লক নিত আর ক্লাস খুঁজত — ফলে ডাটাবেস কখনো ঘুমাতে পারত না,
# বিল হতো দিনে ২৪ ঘণ্টার।
# এখন পাঠানো-বাকি ক্লাসগুলোর শুরুর সময় এই প্রসেসের memory-তে থাকে; ঘড়ি
# দেখে কেবল কোনো ক্লাসের রিমাইন্ডারের জানালা (শুরুর ১০ মিনিট আগে থেকে)
# খুললে ডাটাবেসে যায়। তালিকা নতুন করে আনা হয়:
#   (ক) এই প্রসেসে কোনো ওয়েব-রিকোয়েস্ট এলে — তখন ডাটাবেস এমনিতেই জাগা,
#       আর নতুন/বদলানো/স্থগিত ক্লাস রিকোয়েস্ট দিয়েই আসে;
#   (খ) রোজের কাজ বা রিমাইন্ডার চলার পর;
#   (গ) নিরাপত্তার জন্য ১২ ঘণ্টায় একবার।
# যে worker ক্লাস তৈরির রিকোয়েস্টটি পেয়েছে সে-ই পরের মিনিটে জানে; অন্য
# worker না জানলেও ক্ষতি নেই — রিমাইন্ডার একজন পাঠালেই যথেষ্ট।
SCHEDULE_MAX_AGE = timedelta(hours=12)
SCHEDULE_DAYS = 3  # আজ, কাল, পরশু — ১২ ঘণ্টার পুরনো তালিকাও মধ্যরাত পেরিয়ে চলে
_schedule = {"starts": None, "loaded_at": None, "dirty": False}

# এই পথগুলো ডাটাবেস ছোঁয় না (বা নিজেই কাজ চালিয়ে তালিকা হালনাগাদ করে) —
# এলে তালিকা নতুন করে আনার কারণ নেই। নইলে cron-job.org-এর পিং প্রতিবার
# ডাটাবেস জাগাত।
_DB_FREE_PATHS = ("/api/ping", "/api/cron/", "/api/push/vapid-public-key")


def _note_request(sender, environ=None, **kwargs):
    path = (environ or {}).get("PATH_INFO", "")
    if path.startswith("/api/") and not path.startswith(_DB_FREE_PATHS):
        _schedule["dirty"] = True


request_started.connect(_note_request, dispatch_uid="tqa-scheduler-note-request")


def _load_schedule(now):
    from .models import ClassSession
    _schedule["dirty"] = False  # আগে — আনার মাঝে নতুন রিকোয়েস্ট এলে আবার আনা হবে
    today = timezone.localtime(now).date()
    rows = ClassSession.objects.filter(
        date__in=[today + timedelta(days=i) for i in range(SCHEDULE_DAYS)],
        status="upcoming", reminder_sent=False,
    ).values_list("date", "time")
    # queue_class_reminders-এর মতোই শুরুর সময় (TIME_ZONE = বাংলাদেশ)
    _schedule["starts"] = sorted(
        timezone.make_aware(datetime.combine(d, t)) for d, t in rows if d and t
    )
    _schedule["loaded_at"] = now


def reminders_due(now):
    """কোনো ক্লাসের রিমাইন্ডারের জানালা এখন খোলা কিনা।
    ডাটাবেস ছোঁয় কেবল তালিকা নতুন করে আনতে হলে।"""
    from .tasks import REMINDER_MINUTES
    s = _schedule
    if s["starts"] is None or s["dirty"] or now - s["loaded_at"] > SCHEDULE_MAX_AGE:
        _load_schedule(now)
    window = timedelta(minutes=REMINDER_MINUTES)
    return any(now < start <= now + window for start in s["starts"])


def daily_key(now_bd):
    return now_bd.date().isoformat()


def monthly_key(now_bd):
    return now_bd.strftime("%Y-%m")


def minute_key(now_bd):
    return now_bd.strftime("%Y-%m-%dT%H:%M")


def due_jobs(now_bd):
    """এই মুহূর্তে যে কাজগুলোর সময় হয়েছে — [(name, key, fn)]।

    ⚠️ মাসিক কাজ ১ তারিখের পরে মাসের যেকোনো দিনেই "বাকি" ধরা হয় — ১ তারিখে
    ব্যর্থ হলে বা সার্ভার বন্ধ থাকলে পরের দিনগুলোতে নিজেই ধরে নেয়। তবু
    মাসে ঠিক একবারই চলে (key = মাস), তাই মাঝমাসে ভর্তি হওয়া বা পরে টাকা
    দেওয়া কারও হিসাব বদলায় না।
    """
    hm = (now_bd.hour, now_bd.minute)
    jobs = []
    if hm >= DAILY_AT:
        jobs.append(("daily", daily_key(now_bd), daily_work))
    if now_bd.day > 1 or hm >= MONTHLY_AT:
        jobs.append(("monthly", monthly_key(now_bd), monthly_work))
    # ক্লাসের WhatsApp রিমাইন্ডার — প্রতি মিনিটে, তাই সবসময় "বাকি"।
    # ⚠️ শেষে রাখা: অনেক অভিভাবককে পাঠাতে সময় লাগলে আগের দুটো যেন না পিছায়।
    # দুবার পাঠানো আটকায় দুই স্তরে: মিনিটের লক, আর ক্লাস-প্রতি দাবি
    # (queue_class_reminders) — মিনিট পেরিয়ে দুটো চালানো একসাথে পড়লেও।
    jobs.append(("reminders", minute_key(now_bd), reminders_work))
    return jobs


def _expected(name, now_bd):
    """এই মুহূর্তে কোন সময়কালের কাজ হয়ে থাকার কথা, আর সেটা কখন থেকে বাকি।
    যেমন রাত ১টায় দৈনিকের প্রত্যাশা গতকালের (আজকেরটার সময় হয়নি)।"""
    if name == "daily":
        due = now_bd.replace(hour=DAILY_AT[0], minute=DAILY_AT[1], second=0, microsecond=0)
        if now_bd < due:
            due -= timedelta(days=1)
        return daily_key(due), due
    due = now_bd.replace(day=1, hour=MONTHLY_AT[0], minute=MONTHLY_AT[1],
                         second=0, microsecond=0)
    if now_bd < due:
        due = (due - timedelta(days=1)).replace(day=1)  # আগের মাসের ১ তারিখ
    return monthly_key(due), due


# এর বেশি দেরি হলে "late" — পাহারাদার প্রতি মিনিটে দেখে, তাই ১৫ মিনিট উদার
LATE_AFTER_MIN = 15
# রিমাইন্ডারের শেষ চেক এর চেয়ে পুরনো হলে "late" (টিক সামান্য পিছিয়ে যেতে পারে)
REMINDERS_OK_WITHIN_MIN = 3


def job_status(now=None):
    """পরিচালকের স্বাস্থ্য কার্ডের জন্য — প্রতিটি কাজের অবস্থা।
    state: ok (হয়ে গেছে) · pending (সবে সময় হলো) · error (ব্যর্থ, আবার
    চেষ্টা চলছে) · late (অনেকক্ষণ বাকি — পাহারাদার সম্ভবত চলছে না)"""
    from .models import ScheduledJob

    now_bd = timezone.localtime(now) if now else timezone.localtime()
    rows = {j.name: j for j in ScheduledJob.objects.all()}
    out = []
    for name in ("daily", "monthly"):
        key, due = _expected(name, now_bd)
        j = rows.get(name)
        done = bool(j and j.done_key == key)
        overdue = 0 if done else int((now_bd - due).total_seconds() // 60)
        if done:
            state = "ok"
        elif j and j.last_error:
            state = "error"
        else:
            state = "pending" if overdue <= LATE_AFTER_MIN else "late"
        out.append({
            "name": name,
            "state": state,
            "expected_key": key,
            "overdue_minutes": overdue,
            "done_key": j.done_key if j else "",
            "last_run_at": j.last_run_at if j else None,
            "last_trigger": j.last_trigger if j else "",
            "last_result": j.last_result if j else {},
            "last_error": j.last_error if j else "",
            "last_error_at": j.last_error_at if j else None,
        })
    # রিমাইন্ডার — পাহারাদার প্রতি মিনিটে ঘড়ি দেখে, কিন্তু ডাটাবেসে যায়
    # কেবল কোনো ক্লাসের আগে। তাই "শেষ চেক" ডাটাবেসে নয়, এই worker-এর
    # memory-তে (_last_check_at); ডাটাবেসের সারি থেকে শুধু ত্রুটি।
    j = rows.get("reminders")
    last_check = _last_check_at
    age = int((now_bd - last_check).total_seconds() // 60) if last_check else None
    if j and j.last_error:
        state = "error"
    elif age is not None and age <= REMINDERS_OK_WITHIN_MIN:
        state = "ok"
    else:
        state = "late"
    out.append({
        "name": "reminders",
        "state": state,
        "expected_key": minute_key(now_bd),
        "overdue_minutes": 0 if state == "ok" else (age or 0),
        "done_key": j.done_key if j else "",
        "last_run_at": last_check or (j.last_run_at if j else None),
        "last_sent_at": j.last_run_at if j else None,
        "last_trigger": j.last_trigger if j else "",
        "last_result": j.last_result if j else {},
        "last_error": j.last_error if j else "",
        "last_error_at": j.last_error_at if j else None,
    })
    return out


# এই প্রসেসে কোন কাজ কোন সময়কালের জন্য হয়ে গেছে বলে জানা — তাহলে প্রতি
# মিনিটে ডাটাবেসে যেতে হয় না (Neon-কে অকারণে জাগিয়ে রাখে না)
_known_done = {}
# পাহারাদারের শেষ টিক — স্বাস্থ্য কার্ডের "শেষ চেক" (ডাটাবেসে লেখা হয় না)
_last_check_at = None


def run_due_jobs(trigger="scheduler", now=None):
    global _last_check_at
    now_bd = timezone.localtime(now) if now else timezone.localtime()
    for name, key, fn in due_jobs(now_bd):
        if _known_done.get(name) == key:
            continue
        # রিমাইন্ডার — কোনো ক্লাসের সময় না হলে ডাটাবেসে যাওয়াই হয় না
        if name == "reminders":
            try:
                if not reminders_due(now_bd):
                    continue
            except Exception:
                log.exception("reminder schedule could not be loaded")
                continue  # পরের টিকে আবার চেষ্টা
        try:
            status, _ = run_job(name, key, fn, trigger)
        except Exception:
            continue  # ত্রুটি লেখা হয়ে গেছে; পরের টিকে আবার চেষ্টা
        if status in ("ran", "done"):
            _known_done[name] = key
    _last_check_at = now_bd


_started = False
_start_lock = threading.Lock()


def start():
    """প্রতিটি ওয়েব worker-এ একবার — wsgi.py থেকে ডাকা হয়।

    ⚠️ wsgi.py থেকে, AppConfig.ready() থেকে নয়: Render-এর বিল্ডে যে
    migrate/collectstatic চলে সেখানেও ready() চলে — তখন চালু হলে বিল্ডের
    মাঝেই কাজ শুরু করে দিত।
    চালু হয় কেবল Render-এ (সেখানে RENDER=true নিজে থেকেই থাকে); অন্য
    কোথাও চালাতে TQA_SCHEDULER=1, Render-এ বন্ধ রাখতে TQA_SCHEDULER=0।
    """
    global _started
    default = "1" if os.environ.get("RENDER") else "0"
    if os.environ.get("TQA_SCHEDULER", default) != "1":
        return
    with _start_lock:
        if _started:
            return
        _started = True
    threading.Thread(target=_loop, name="tqa-scheduler", daemon=True).start()
    log.info("scheduler started")


def _loop():
    time.sleep(20)  # worker পুরোপুরি চালু হওয়ার সময়
    while True:
        try:
            run_due_jobs("scheduler")
        except Exception:
            log.exception("scheduler tick failed")
        finally:
            # দীর্ঘজীবী থ্রেড — প্রতি টিকে সংযোগ বন্ধ। নইলে ডাটাবেস নিষ্ক্রিয়
            # সংযোগ কেটে দেওয়ার পর পুরনো সংযোগে পরের কোয়েরি ব্যর্থ হতো।
            connection.close()
        time.sleep(TICK_SECONDS)
