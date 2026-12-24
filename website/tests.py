import hashlib
import json
import re
import uuid
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core import mail
from django.db import DatabaseError
from django.test import Client, RequestFactory, TestCase, override_settings
from django.urls import reverse

from . import content, views
from .models import ContactMessage


@override_settings(SECURE_SSL_REDIRECT=False)
class PortfolioViewTests(TestCase):
    def setUp(self):
        self.user_model = get_user_model()
        self.staff_user = self.user_model.objects.create_user(
            username="adminstaff",
            password="SafePass123!",
            is_staff=True,
        )
        self.normal_user = self.user_model.objects.create_user(
            username="regularuser",
            password="SafePass123!",
            is_staff=False,
        )

    def test_contact_form_valid_submission_is_saved(self):
        payload = {
            "name": "Prince",
            "email": "prince@example.com",
            "subject": "Opportunity",
            "message": "I would like to connect.",
        }
        response = self.client.post(reverse("contact"), data=payload, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.assertContains(response, "Your message has been sent successfully")

    def test_contact_form_invalid_data_shows_errors(self):
        payload = {
            "name": "",
            "email": "invalid-email",
            "subject": "",
            "message": "",
        }
        response = self.client.post(reverse("contact"), data=payload)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please review the form and correct the highlighted fields.")
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_social_links_render_real_profiles_with_safe_target_attributes(self):
        response = self.client.get(reverse("home"))

        self.assertContains(response, "https://github.com/prrincetanwar")
        self.assertContains(response, "https://www.linkedin.com/in/princetanwar/")
        self.assertContains(response, "https://leetcode.com/u/prrincetanwar/")
        self.assertContains(response, 'target="_blank" rel="noopener noreferrer"')

    def test_admin_login_staff_redirects_to_admin_dashboard(self):
        response = self.client.post(
            reverse("admin_login"),
            data={"username": "adminstaff", "password": "SafePass123!"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith("/admin/"))

    def test_admin_login_non_staff_is_rejected(self):
        response = self.client.post(
            reverse("admin_login"),
            data={"username": "regularuser", "password": "SafePass123!"},
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "You are authenticated, but admin access is restricted to authorized staff accounts.",
        )

    def test_resume_download_endpoint_returns_pdf(self):
        response = self.client.get(reverse("download_resume"))
        self.addCleanup(response.close)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")

    def test_robots_and_sitemap_endpoints(self):
        robots_response = self.client.get(reverse("robots_txt"))
        sitemap_response = self.client.get(reverse("sitemap_xml"))

        self.assertEqual(robots_response.status_code, 200)
        self.assertIn(f"Sitemap: {settings.SITE_URL}/sitemap.xml", robots_response.content.decode())
        self.assertEqual(sitemap_response.status_code, 200)
        self.assertIn("<urlset", sitemap_response.content.decode())


class PublicContentTests(TestCase):
    def test_all_pages_and_canonical_urls(self):
        for name in ["home", "about", "contact", "projects", "admin_login"]:
            path = reverse(name)
            with self.subTest(path=path):
                response = self.client.get(path + "?ref=testing")
                self.assertContains(response, "<h1", count=1)
                self.assertContains(response, "/resume/download/")
                self.assertNotContains(response, "coming soon")
                self.assertNotContains(response, "94%")
                for _, _, link in content.SOCIAL:
                    self.assertContains(response, link)
                if name != "admin_login":
                    self.assertContains(response, f'rel="canonical" href="{settings.SITE_URL}{path}"')
                else:
                    self.assertContains(response, "noindex")

    def test_home_copy_and_person(self):
        response = self.client.get("/")
        for text in [
            "Software Engineer",
            "Java (primary)",
            "Eduskill",
            "Nov 2026",
            "Jun 2026",
            "Inderprastha Engineering College",
            "Sarvodaya Bal Vidyalaya",
            "85%",
            "70%",
            "iHUB DivyaSampark",
            "2023–24",
            "CUET",
            "SIG Java",
            "pt534855@gmail.com",
        ]:
            self.assertContains(response, text)
        data = json.loads(
            re.search(r'application/ld\+json">(.+?)</script>', response.content.decode()).group(1)
        )
        self.assertEqual(data["jobTitle"], "Software Engineer")
        self.assertEqual(data["sameAs"], [row[2] for row in content.SOCIAL])
        for label in content.SECTIONS:
            self.assertContains(response, f'id="{label.lower()}"', count=1)

    def test_project_links_and_content(self):
        home = self.client.get("/")
        page = self.client.get("/projects/")
        self.assertEqual(list(content.PROJECTS), ["staycore", "nexora", "aegis", "evexa", "codehub"])
        for slug, item in content.PROJECTS.items():
            with self.subTest(slug=slug):
                url = reverse("project_detail", args=[slug])
                self.assertContains(page, f'id="{slug}"', count=1)
                self.assertContains(page, f'href="{url}"')
                detail = self.client.get(url)
                self.assertContains(detail, item["features"][0])
                self.assertContains(detail, "/projects/#" + slug)
                if item in content.FEATURED:
                    for r in (home, page, detail):
                        self.assertContains(r, item["github"])
                else:
                    self.assertNotContains(home, f'id="{slug}"')
        self.assertContains(self.client.get("/projects/staycore/"), "HTTP 409")
        self.assertContains(self.client.get("/projects/aegis/"), "10 replayed incidents")

    def test_public_resume_exact_content_and_headers(self):
        r = self.client.get("/resume/download/")
        pdf = b"".join(r.streaming_content)
        self.assertEqual(r.status_code, 200)
        self.assertTrue(pdf.startswith(b"%PDF-"))
        self.assertIn("no-store", r["Cache-Control"])
        self.assertEqual(r["Content-Disposition"], 'attachment; filename="PRINCE-TANWAR-22-12-2026.pdf"')
        self.assertEqual(
            hashlib.sha256(pdf).hexdigest(),
            "1c98703b16ab6ccbf6ee60b3c5ba756f911f04776cd33153ee1e33bafb4c5585",
        )

    @override_settings(RESUME_FILE=Path("nonexistent-file-for-test.pdf"))
    def test_no_silent_substitute(self):
        self.assertEqual(self.client.get("/resume/download/").status_code, 404)
        self.assertEqual(self.client.get("/healthz/").status_code, 503)

    def test_health_and_errors(self):
        self.assertEqual(self.client.get("/healthz/").json(), {"status": "ok"})
        self.assertContains(self.client.get("/projects/missing/"), "Page not found", status_code=404)
        request = RequestFactory().get("/")
        self.assertContains(views.custom_403(request, None), "Access denied", status_code=403)
        self.assertContains(views.custom_500(request), "Something went wrong", status_code=500)
        with patch.object(ContactMessage.objects, "only", side_effect=DatabaseError):
            self.assertEqual(self.client.get("/healthz/").status_code, 503)

    def test_sitemap_covers_all_public_pages_only(self):
        sitemap = ElementTree.fromstring(self.client.get("/sitemap.xml").content)
        urls = [u.text for u in sitemap.findall(".//{*}loc")]
        self.assertEqual(len(set(urls)), 9)
        for url in urls:
            self.assertTrue(url.startswith(settings.SITE_URL + "/"))
            self.assertNotIn("/admin", url)
            self.assertContains(
                self.client.get(url[len(settings.SITE_URL) :]), f'rel="canonical" href="{url}"'
            )


@override_settings(
    CONTACT_NOTIFY_TO="owner@example.org",
    MAILERS={"default": {"BACKEND": "django.core.mail.backends.locmem.EmailBackend"}},
)
class InboxTests(TestCase):
    def setUp(self):
        self.data = {
            "name": "  Test Visitor  ",
            "email": "test@example.com",
            "subject": " Intern role ",
            "message": "Can we connect?",
            "submission_id": str(uuid.uuid4()),
        }

    def test_success_and_repeated_submission(self):
        for _ in range(2):
            self.assertRedirects(self.client.post("/contact/", self.data), "/contact/")
        self.assertEqual(ContactMessage.objects.get().name, "Test Visitor")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].reply_to, ["test@example.com"])
        self.assertEqual(mail.outbox[0].to, ["owner@example.org"])
        self.assertIn(self.data["message"], mail.outbox[0].body)

    def test_changed_message_using_old_token(self):
        self.client.post("/contact/", self.data)
        r = self.client.post("/contact/", {**self.data, "message": "Changed text"})
        self.assertContains(r, "already used")
        self.assertContains(r, "Changed text")
        self.assertNotContains(r, self.data["submission_id"])
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_invalid_fields(self):
        for key, value in [
            ("email", "x"),
            ("name", "   "),
            ("subject", "\t"),
            ("message", "  "),
            ("message", "x" * 5001),
            ("name", "a" * 121),
            ("subject", "b" * 181),
        ]:
            with self.subTest(field=key):
                response = self.client.post("/contact/", {**self.data, key: value})
                self.assertIn(key, response.context["contact_form"].errors)
        self.assertTrue(self.client.post("/contact/", {}).context["contact_form"].errors)
        self.assertEqual(ContactMessage.objects.count(), 0)
        self.assertFalse(mail.outbox)

    def test_email_failure_does_not_lose_message(self):
        with (
            patch("website.views.EmailMessage.send", side_effect=OSError),
            self.assertLogs("website.views", level="WARNING"),
        ):
            self.assertRedirects(self.client.post("/contact/", self.data), "/contact/")
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_save_failure_is_visible_and_no_mail_sent(self):
        with (
            patch.object(ContactMessage.objects, "get_or_create", side_effect=DatabaseError),
            self.assertLogs("website.views", level="ERROR"),
        ):
            r = self.client.post("/contact/", self.data)
        self.assertContains(r, "Could not save", status_code=503)
        self.assertContains(r, "Can we connect?", status_code=503)
        self.assertFalse(mail.outbox)

    def test_require_csrf(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post("/contact/", self.data).status_code, 403)
        self.assertFalse(ContactMessage.objects.exists())


class AdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.admin = users.create_superuser("testowner", password=uuid.uuid4().hex)
        cls.staff = users.create_user("editor", is_staff=True)
        cls.path = "/admin/website/contactmessage/"

    def test_admin_crud_in_isolated_database(self):
        self.client.force_login(self.admin)
        self.assertContains(self.client.get("/admin/"), "Contact messages")
        data = {
            "name": "Tester",
            "email": "qa@example.com",
            "subject": "Test inbox",
            "message": "Sample",
        }
        self.assertEqual(self.client.post(self.path + "add/", data).status_code, 302)
        row = ContactMessage.objects.get()
        self.assertContains(self.client.get(self.path + "?q=Tester"), "Test inbox")
        self.assertEqual(
            self.client.post(f"{self.path}{row.pk}/change/", {**data, "is_read": "on"}).status_code, 302
        )
        row.refresh_from_db()
        self.assertTrue(row.is_read)
        self.assertNotContains(self.client.get("/"), "Test inbox")
        self.assertNotContains(Client().get("/"), "Test inbox")
        self.assertEqual(
            self.client.post(f"{self.path}{row.pk}/delete/", {"post": "yes"}).status_code, 302
        )
        self.assertFalse(ContactMessage.objects.exists())

    def test_admin_session_and_logout(self):
        self.assertEqual(self.client.get("/admin/").status_code, 302)
        self.client.force_login(self.admin)
        self.assertRedirects(self.client.get("/admin-login/"), "/admin/")
        self.assertEqual(self.client.get("/admin-logout/").status_code, 405)
        self.assertRedirects(self.client.post("/admin-logout/"), "/admin-login/")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_limited_staff_permissions(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(self.path).status_code, 403)
        self.staff.user_permissions.add(Permission.objects.get(codename="view_contactmessage"))
        self.assertEqual(self.client.get(self.path).status_code, 200)
        self.assertEqual(self.client.get(self.path + "add/").status_code, 403)

    def test_wrong_credentials(self):
        r = self.client.post("/admin-login/", {"username": "editor", "password": "incorrect"})
        self.assertTrue(r.context["auth_form"].errors)
        self.assertNotIn("_auth_user_id", self.client.session)
