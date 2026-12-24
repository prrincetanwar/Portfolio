"""Run explicitly with python manage.py test qa.browser. Django creates a private test server and DB."""

import os
import secrets
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings
from playwright.sync_api import expect, sync_playwright

from website.content import PROJECTS, SECTIONS
from website.models import ContactMessage

WIDTHS = [320, 375, 390, 425, 768, 1024, 1366, 1440, 1920]
ROUTES = ["/", "/about/", "/projects/", "/contact/", "/admin-login/"] + [
    f"/projects/{s}/" for s in PROJECTS
]


@override_settings(
    MAILERS={"default": {"BACKEND": "django.core.mail.backends.locmem.EmailBackend"}},
    CONTACT_NOTIFY_TO="qa@example.org",
)
class BrowserTests(StaticLiveServerTestCase):
    def test_site(self):
        password = secrets.token_urlsafe(20)
        get_user_model().objects.create_superuser(username="qaowner", password=password)
        for engine in ("chromium", "firefox", "webkit"):
            with self.subTest(engine=engine), sync_playwright() as playwright:
                options = {}
                if engine == "chromium" and os.getenv("CHROMIUM_PATH"):
                    options["executable_path"] = os.environ["CHROMIUM_PATH"]
                browser = getattr(playwright, engine).launch(**options)
                try:
                    self.check_browser(browser, engine, password)
                finally:
                    browser.close()
        self.assertEqual(ContactMessage.objects.count(), 3)

    def check_browser(self, browser, engine, password):
        errors = []
        page = browser.new_page(base_url=self.live_server_url, reduced_motion="reduce")
        page.set_default_timeout(4500)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("response", lambda r: errors.append((r.status, r.url)) if r.status >= 400 else None)
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)

        def visit(path, width=1366):
            page.set_viewport_size({"width": width, "height": 850})
            r = page.goto(path)
            if r is None:  # Browsers reuse a document for fragment-only navigation.
                self.assertEqual(page.url, self.live_server_url + path)
                r = page.reload()
            self.assertEqual(r.status, 200, path)
            page.evaluate("document.fonts.ready")

        print(f"{engine} {browser.version}", flush=True)
        for route in ROUTES:
            visit(route)
            expect(page.locator("h1")).to_have_count(1)
            for width in WIDTHS:
                page.set_viewport_size({"width": width, "height": 850})
                layout = page.evaluate("""() => {
                 const bad=[...document.querySelectorAll('h1,h2,h3,.btn,.glass-card,.node,.chips li,.bar,.highlights')].filter(
                  el=>el.clientWidth && el.scrollWidth>el.clientWidth+1).map(el=>el.outerHTML.slice(0,100));
                 const siblings=[...document.querySelectorAll('.bar,.actions,.social,.grid,.chips,.highlights,.split,.tools,.hero-grid,.filters')];
                 for (const parent of siblings) {
                   const boxes=[...parent.children].map(x=>x.getBoundingClientRect()).filter(x=>x.width && x.height);
                   boxes.forEach((a,i)=>boxes.slice(i+1).forEach(b=>{
                      if (Math.min(a.right,b.right)-Math.max(a.left,b.left)>1 &&
                          Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1) bad.push(parent.className);
                   }));
                 }
                 return [document.documentElement.scrollWidth>innerWidth,bad]
                }""")
                self.assertEqual(layout, [False, []], (engine, route, width, layout))
                self.assertEqual(page.locator("#menu").is_visible(), width < 1200)
                self.assertEqual(page.locator("#mainNav").is_visible(), width >= 1200)
        print(f"{engine}: {len(WIDTHS) * len(ROUTES)} layouts passed", flush=True)

        for width in (375, 1440):
            visit("/", width)
            page.keyboard.press("Tab")
            expect(page.locator(".skip-link")).to_be_focused()
            page.keyboard.press("Enter")
            expect(page.locator("main")).to_be_focused()
            if width == 375:
                page.click("#menu")
                page.keyboard.press("Escape")
                expect(page.locator("#menu")).to_be_focused()
                expect(page.locator("#mainNav")).to_be_hidden()
            for section in SECTIONS:
                if width < 1200:
                    page.click("#menu")
                slug = section.lower()
                nav = page.locator(f'#mainNav a[href="/#{slug}"]')
                nav.click()
                page.wait_for_url(f"**/#{slug}")
                expect(nav).to_have_attribute("aria-current", "location")
                rect = page.locator("#" + slug).bounding_box()
                self.assertGreaterEqual(
                    rect["y"], page.locator(".mast").bounding_box()["height"] - 2, (section, rect)
                )
                self.assertLess(rect["y"], 500)
            page.click("#backToTop")
            page.wait_for_function("scrollY < 2")
            page.click("[data-theme-toggle]")
            page.reload()
            expect(page.locator("html")).to_have_attribute("data-theme", "light")
            page.click("[data-theme-toggle]")
            expect(page.locator("html")).to_have_attribute("data-theme", "dark")
            page.click(".brand[aria-label]")
            expect(page.locator(".hero")).to_be_visible()
        page.set_viewport_size({"width": 375, "height": 850})
        page.goto("/#codehub")
        page.wait_for_url("**/projects/#codehub")
        expect(page.locator("#codehub")).to_be_in_viewport()
        visit("/projects/#codehub", 375)
        page.reload()
        expect(page.locator("#codehub")).to_be_in_viewport()
        page.click("#codehub .btn")
        expect(page.locator("h1")).to_have_text("CodeHub")
        page.go_back()
        expect(page.locator("#codehub")).to_be_in_viewport()
        page.go_forward()
        page.click("main .link")
        expect(page.locator("#codehub")).to_be_in_viewport()
        for slug in PROJECTS:
            visit("/projects/#" + slug)
            expect(page.locator("#" + slug)).to_be_in_viewport()
            page.click("#" + slug + " .btn")
            page.reload()
            expect(page.locator("h1")).to_have_text(PROJECTS[slug]["name"])
        visit("/projects/")
        for category, count in {
            "java": 1,
            "python": 3,
            "frontend": 3,
            "ai": 2,
            "backend": 3,
            "django": 1,
            "all": 5,
        }.items():
            page.click(f'[data-filter="{category}"]')
            expect(page.locator(".project-card:visible")).to_have_count(count)
        with page.expect_download() as d:
            page.click(".tools a")
        self.assertEqual(d.value.suggested_filename, settings.RESUME_FILE.name)
        self.assertEqual(Path(d.value.path()).read_bytes(), settings.RESUME_FILE.read_bytes())

        visit("/", 375)
        form = page.locator("#contactForm")
        send = form.locator("button")
        send.click()
        expect(form.locator("input:invalid").first).to_be_visible()
        for key, value in {
            "name": "   ",
            "email": "testing@example.org",
            "subject": engine,
            "message": "Browser test",
        }.items():
            form.locator(f'[name="{key}"]').fill(value)
        send.click()
        expect(page.locator(".notice")).to_contain_text("review")
        form.locator('[name="name"]').fill("Example")
        page.evaluate("""() => {
          const form=document.querySelector('#contactForm');
          form.addEventListener('submit',()=>{
            const b=form.querySelector('button');
            sessionStorage.setItem('busy', String(b.disabled && b.innerText.includes('Sending')));
          })
        }""")
        send.click()
        expect(page.locator(".notice")).to_contain_text("sent successfully")
        self.assertEqual(page.evaluate("sessionStorage.getItem('busy')"), "true")
        page.locator(".notice button").click()
        expect(page.locator(".notice")).to_have_count(0)
        visit("/admin-login/")
        page.fill("#id_username", "qaowner")
        page.fill("#id_password", password)
        page.click("button[type=submit]")
        page.wait_for_url("**/admin/")
        page.get_by_role("link", name="Contact messages", exact=True).click()
        expect(page.locator("#result_list")).to_contain_text(engine)
        visit("/")
        page.locator("footer button").click()
        expect(page.locator("#id_username")).to_be_visible()
        visit("/")
        page.set_viewport_size({"width": 1920, "height": 1200})
        page.locator('#mainNav a[href="/#contact"]').click()
        expect(page.locator('#mainNav a[href="/#contact"]')).to_have_attribute(
            "aria-current", "location"
        )
        self.assertEqual(errors, [])
        print(f"{engine}: navigation, filters, resume, contact, admin and console passed", flush=True)
