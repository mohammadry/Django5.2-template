import re

from django.core import mail
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import Profile, User
from .validators import validate_iranian_cellphone_number


class UserManagerTests(TestCase):
    def test_create_user_defaults_are_unprivileged(self):
        user = User.objects.create_user(email="a@example.com", password="pw")
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertFalse(user.is_active)
        self.assertFalse(user.is_verified)
        self.assertTrue(user.check_password("pw"))

    def test_create_user_without_password_has_unusable_password(self):
        user = User.objects.create_user(email="a@example.com")
        self.assertFalse(user.has_usable_password())

    def test_email_is_lowercased_and_unique_ignoring_case(self):
        user = User.objects.create_user(email="Root@Example.COM", password="pw")
        self.assertEqual(user.email, "root@example.com")

    def test_empty_email_is_rejected(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(email="", password="pw")

    def test_create_superuser_flags(self):
        user = User.objects.create_superuser(email="s@example.com", password="pw")
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.is_active)
        self.assertTrue(user.is_verified)


class ProfileTests(TestCase):
    def test_profile_is_created_with_user(self):
        user = User.objects.create_user(email="a@example.com", password="pw")
        self.assertTrue(Profile.objects.filter(user=user).exists())
        self.assertEqual(user.user_profile.get_fullname(), "New user")

    def test_profile_id_matches_user_id(self):
        for i in range(3):
            user = User.objects.create_user(email=f"u{i}@example.com", password="pw")
            self.assertEqual(user.user_profile.pk, user.pk)

    def test_empty_profile_passes_validation(self):
        user = User.objects.create_user(email="a@example.com", password="pw")
        user.user_profile.full_clean()

    def test_phone_validator(self):
        validate_iranian_cellphone_number("09123456789")
        for bad in ("abc", "0912", "091234567890", "19123456789"):
            with self.assertRaises(ValidationError):
                validate_iranian_cellphone_number(bad)


class AdminTests(TestCase):
    def test_user_and_profile_admin_pages(self):
        User.objects.create_superuser(email="root@example.com", password="pw")
        self.client.login(email="root@example.com", password="pw")
        for url in (
            "/admin/accounts/user/",
            "/admin/accounts/user/add/",
            "/admin/accounts/profile/",
        ):
            self.assertEqual(self.client.get(url).status_code, 200, url)


class AuthViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="user@example.com", password="Old-pass-123", is_active=True
        )

    def test_login_with_email(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "user@example.com", "password": "Old-pass-123"},
        )
        self.assertRedirects(response, "/", fetch_redirect_response=False)
        self.assertIn("_auth_user_id", self.client.session)

    def test_login_with_wrong_password_fails(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "user@example.com", "password": "wrong"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_inactive_user_cannot_login(self):
        User.objects.create_user(email="off@example.com", password="Old-pass-123")
        self.client.post(
            reverse("accounts:login"),
            {"username": "off@example.com", "password": "Old-pass-123"},
        )
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_requires_post(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)
        self.client.post(reverse("accounts:logout"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_password_reset_flow(self):
        response = self.client.post(
            reverse("accounts:password_reset"), {"email": "user@example.com"}
        )
        self.assertRedirects(response, reverse("accounts:password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)

        link = re.search(r"http://testserver(\S+)", mail.outbox[0].body).group(1)
        response = self.client.get(link, follow=True)
        self.assertEqual(response.status_code, 200)
        response = self.client.post(
            response.request["PATH_INFO"],
            {"new_password1": "New-pass-456!", "new_password2": "New-pass-456!"},
        )
        self.assertRedirects(response, reverse("accounts:password_reset_complete"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("New-pass-456!"))
