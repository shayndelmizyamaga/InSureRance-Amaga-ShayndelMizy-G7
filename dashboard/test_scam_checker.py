from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser


class ScamCheckerTests(TestCase):
    def test_risk_levels_and_invalid_choices(self):
        student = CustomUser.objects.create_user("student", email="student@example.test")
        self.client.force_login(student)
        url = reverse("scam_checker")
        self.assertNotContains(self.client.get(url), "Low risk")
        self.assertContains(self.client.post(url, {}), "Low risk")
        self.assertContains(self.client.post(url, {"signs": ["pressure"]}), "Moderate risk")
        self.assertContains(self.client.post(url, {"signs": ["secret"]}), "High risk")
        response = self.client.post(url, {"signs": ["invalid"]})
        self.assertContains(response, "Select a valid choice")
        self.assertNotContains(response, "Low risk")
