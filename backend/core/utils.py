"""TQA-MS — সহায়ক ফাংশন (core/utils.py)"""
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django.utils.crypto import get_random_string
from rest_framework import serializers


def clean_timezone(value):
    """IANA বলয় যাচাই — খালি চলবে (মানে "অটো/বাংলাদেশ"), ভুল নাম নয়।
    ভুল নাম ঢুকলে ব্রাউজারের Intl.DateTimeFormat পুরো পাতাই ভেঙে দিত।"""
    value = (value or "").strip()
    if not value:
        return ""
    try:
        ZoneInfo(value)
    except (ZoneInfoNotFoundError, ValueError):
        raise serializers.ValidationError(
            f"Unknown timezone '{value}' — use an IANA name like Europe/London")
    return value

# বিভ্রান্তিকর অক্ষর বাদ (0/O, 1/l/I) — WhatsApp এ পাঠানো ও টাইপ করা সহজ হয়
_PW_CHARS = "abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def make_password_str(length=8):
    """র‍্যান্ডম পাসওয়ার্ড — Django 5.1+ এ সরিয়ে দেওয়া User.objects.make_random_password() এর বিকল্প"""
    return get_random_string(length, _PW_CHARS)


def make_trial_username(User):
    """ট্রায়ালের সাময়িক আইডি — TQ-TRIAL-0007 ধাঁচে।

    সংখ্যাটা বর্তমান ট্রায়াল সংখ্যার পরেরটা থেকে শুরু, আর ওই নামে কেউ থাকলে
    (পুরনো ট্রায়াল মুছে গেলে বা নাম বদলালে) এগিয়ে গিয়ে পরের খালি নম্বর নেয় —
    তাই দুজনের আইডি কখনো এক হবে না।
    """
    n = User.objects.filter(role="trial").count() + 1
    for _ in range(1000):
        name = f"TQ-TRIAL-{n:04d}"
        if not User.objects.filter(username__iexact=name).exists():
            return name
        n += 1
    raise RuntimeError("Could not generate a trial ID")


APP_URL = "https://app.tarbiyatulquran.org"
ACADEMY_WA = "8801402499027"
_LOGIN_ROLE_EN = {"teacher": "Teacher", "student": "Student", "admin": "Admin", "director": "Director"}


def login_message(*, role="student", name="", to="", username, password, intro=""):
    """লগইনের বার্তা (ইংরেজি) — অ্যাপের loginMessage()-এর হুবহু একই লেখা
    (frontend/src/tqa-management-system.jsx)। একটা বদলালে অন্যটাও বদলাবেন।

    লিংকে ?role= থাকে, তাই ইনস্টল করা অ্যাপ সেই পদের লগইন নিয়েই খোলে।
    `to` আলাদা হলে (অভিভাবক) বার্তা তাঁকে উদ্দেশ করে, শিক্ষার্থীর নামে।
    """
    r = role if role in _LOGIN_ROLE_EN else "student"
    name, to = (name or "").strip(), (to or "").strip()
    for_other = bool(to and name and to != name)
    the = "the" if for_other else "your"
    lines = ["Assalamu Alaikum."]
    if intro:
        lines.append(intro)
    lines.append(f"{to}, here is {name}'s login for the Tarbiyatul Quran Academy app:" if for_other
                 else f"{name or to or 'Dear'}, here is your login for the Tarbiyatul Quran Academy app:")
    lines += [f"Role: {_LOGIN_ROLE_EN[r]}", f"ID: {username}", f"Password: {password}",
              f"App: {APP_URL}/?role={r}",
              f'Open the link and tap "Install", then log in with {the} ID and Password.',
              f"Do not share {the} ID and Password with anyone.",
              f"Any problem? WhatsApp: +{ACADEMY_WA}"]
    return "\n".join(lines)
