from django.test import TestCase
from django.urls import reverse

from .models import CustomUser, InsuranceProfile


class InsuranceProfileTests(TestCase):
    def test_profile_requires_login_and_keeps_one_private_result_per_student(self):
        student = CustomUser.objects.create_user("student", email="student@example.test")
        other = CustomUser.objects.create_user("other", email="other@example.test")
        url = reverse("insurance_profile")
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(student)
        data = {"responsibilities": 2, "expenses": 2, "priorities": 2}
        self.assertContains(self.client.post(url, data | {"expenses": 9}), "Select a valid choice")
        self.assertFalse(InsuranceProfile.objects.exists())
        self.assertRedirects(self.client.post(url, data), url)
        self.assertContains(self.client.get(url), "Reviewing wider responsibilities")
        self.assertRedirects(self.client.post(url, dict.fromkeys(data, 0)), url)
        self.assertEqual(InsuranceProfile.objects.get(user=student).score, 0)
        self.assertEqual(InsuranceProfile.objects.count(), 1)
        self.client.force_login(other)
        self.assertNotContains(self.client.get(url), "Saved profile score")
