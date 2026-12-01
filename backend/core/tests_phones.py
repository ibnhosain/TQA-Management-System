"""ফোন নম্বরের দুটি পরিচিত ভুল শোধরানো — core/phones.py"""
from django.test import SimpleTestCase

from .phones import fix_phone
from .serializers import UserSerializer


class FixPhone(SimpleTestCase):
    def test_us_code_typed_twice(self):
        # লাইভের আসল ঘটনা: +1 এর পরে আবার 1
        self.assertEqual(fix_phone("117742758612"), "17742758612")
        self.assertEqual(fix_phone("+1 1 774 275 8612"), "17742758612")

    def test_bangladesh_trunk_zero(self):
        self.assertEqual(fix_phone("88001712345678"), "8801712345678")

    def test_good_numbers_untouched(self):
        for n in ("17742758612", "8801712345678", "447700900123", "61414230700",
                  "919123456789", "+880 1712-345678", "", None):
            self.assertEqual(fix_phone(n), n)

    def test_serializer_fixes_on_save(self):
        s = UserSerializer(data={"phone": "117742758612", "guardian_phone": "88001712345678"}, partial=True)
        self.assertTrue(s.is_valid(), s.errors)
        self.assertEqual(s.validated_data["phone"], "17742758612")
        self.assertEqual(s.validated_data["guardian_phone"], "8801712345678")
