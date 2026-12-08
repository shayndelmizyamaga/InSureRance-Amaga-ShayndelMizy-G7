from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser

from .models import InsuranceResource


class InsuranceCornerTests(TestCase):
    def test_admin_can_publish_edit_and_hide_a_resource(self):
        student = CustomUser.objects.create_user("student", email="student@example.test")
        admin = CustomUser.objects.create_user(
            "admin", email="admin@example.test", role=CustomUser.Role.ADMIN
        )
        create_url = reverse("resource_create")
        corner_url = reverse("insurance_corner")
        self.client.force_login(student)
        self.assertContains(self.client.get(corner_url), "Insurance Commission consumer FAQs")
        self.assertEqual(self.client.post(create_url).status_code, 403)
        self.client.force_login(admin)
        self.assertEqual(self.client.post(corner_url).status_code, 405)
        self.assertNotContains(self.client.get(corner_url), create_url)
        data = {
            "title": "Sample guide", "category": "links", "content": "Read the guide.",
            "url": "https://example.test/guide", "is_published": "on",
        }
        self.assertContains(self.client.post(create_url, data | {"url": ""}), "Enter a link")
        self.assertEqual(self.client.post(create_url, data | {"url": "ftp://example.test"}).status_code, 200)
        self.assertRedirects(self.client.post(create_url, data), reverse("manage_resources"))
        resource = InsuranceResource.objects.get(title="Sample guide")
        self.assertContains(self.client.get(corner_url), resource.url)
        edit_url = reverse("resource_update", args=[resource.pk])
        self.assertRedirects(self.client.post(edit_url, data | {"is_published": ""}), reverse("manage_resources"))
        self.assertNotContains(self.client.get(corner_url), "Sample guide")
        resource.refresh_from_db()
        self.assertFalse(resource.is_published)
