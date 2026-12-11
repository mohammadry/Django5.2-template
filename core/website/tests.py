from django.test import TestCase
from django.urls import reverse


class WebsiteTests(TestCase):
    def test_index_renders(self):
        response = self.client.get(reverse("website:index"))
        self.assertEqual(response.status_code, 200)

    def test_custom_404_template_is_used(self):
        response = self.client.get("/this-page-does-not-exist/")
        self.assertEqual(response.status_code, 404)
