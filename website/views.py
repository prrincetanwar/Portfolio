import json
import logging
from email.errors import MessageError
from smtplib import SMTPException
from xml.etree import ElementTree

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.core.mail import EmailMessage
from django.db import DatabaseError
from django.http import FileResponse, Http404, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import (
    require_http_methods,
    require_POST,
    require_safe,
)

from . import content
from .forms import ContactForm
from .models import ContactMessage

logger = logging.getLogger(__name__)
PAGES = {
    "home": (content.PROFILE["title"], content.PROFILE["intro"]),
    "about": (
        "About",
        "Prince Tanwar’s education, experience at Eduskill and approach to backend development.",
    ),
    "projects": (
        "Projects",
        "Explore STAYCORE, Trustworthy AI and Critical Infrastructure, AEGIS and other software projects by Prince Tanwar.",
    ),
    "contact": (
        "Contact",
        "Contact Prince Tanwar about software engineering roles, internships and collaboration.",
    ),
}


def context(page, project=None):
    profile = content.PROFILE
    title, description = PAGES.get(page, ("Portfolio", profile["intro"]))
    canonical = settings.SITE_URL + reverse(page) if page in PAGES else ""
    if project:
        title, description = project["name"], project["description"]
        canonical = settings.SITE_URL + reverse("project_detail", args=[project["slug"]])
    person = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": profile["name"],
        "jobTitle": profile["title"],
        "url": settings.SITE_URL + "/",
        "sameAs": [url for _, _, url in content.SOCIAL],
    }
    return {
        "profile": profile,
        "social": content.SOCIAL,
        "active_page": page,
        "sections": content.SECTIONS,
        "experience": content.EXPERIENCE,
        "skills": content.SKILLS,
        "featured": content.FEATURED,
        "additional": content.ADDITIONAL,
        "filters": content.FILTERS,
        "education": content.EDUCATION,
        "certifications": content.CERTIFICATIONS,
        "achievements": content.ACHIEVEMENTS,
        "meta_title": f"{profile['name']} | {title}",
        "meta_description": description,
        "canonical": canonical,
        "origin": settings.SITE_URL,
        "person": json.dumps(person).replace("<", r"\u003c"),
        "project": project,
    }


@require_safe
def home(request):
    return render(request, "index.html", {**context("home"), "contact_form": ContactForm()})


@require_safe
def about(request):
    return render(request, "about.html", context("about"))


@require_safe
def projects(request):
    return render(request, "projects.html", context("projects"))


@require_safe
def project_detail(request, slug):
    project = content.PROJECTS.get(slug)
    if not project:
        raise Http404
    return render(request, "project_detail.html", context("projects", project))


def notify_owner(message):
    if not settings.CONTACT_NOTIFY_TO:
        return
    try:
        sent = EmailMessage(
            subject="New portfolio message",
            body=f"{message.name}\n{message.subject}\n\n{message.message}",
            to=[settings.CONTACT_NOTIFY_TO],
            reply_to=[message.email],
        ).send()
        if not sent:
            logger.warning("No notification sent for message %s", message.pk)
    except (SMTPException, OSError, ValueError, MessageError):
        logger.warning("Notification failed for saved message %s", message.pk)


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def contact(request):
    form = ContactForm(request.POST if request.method == "POST" else None)
    status = 200
    if request.method == "POST":
        if form.is_valid():
            data = form.cleaned_data.copy()
            token = data.pop("submission_id")
            try:
                message, created = ContactMessage.objects.get_or_create(
                    submission_id=token, defaults=data
                )
            except DatabaseError:
                logger.error("Contact inbox unavailable")
                form.add_error(None, "Could not save your message. Please try again or use email.")
                status = 503
            else:
                if created:
                    notify_owner(message)
                if created or all(getattr(message, k) == v for k, v in data.items()):
                    messages.success(request, "Your message has been sent successfully. Thank you!")
                    return redirect("contact")
                # A modified form restored from browser history needs a new token.
                form = ContactForm(initial=data)
                messages.error(
                    request, "This form was already used. Review your changes and send again."
                )
        else:
            messages.error(request, "Please review the form and correct the highlighted fields.")
    return render(request, "contact.html", {**context("contact"), "contact_form": form}, status=status)


@never_cache
@require_safe
def download_resume(request):
    try:
        pdf = settings.RESUME_FILE.open("rb")
    except FileNotFoundError:
        raise Http404("Resume unavailable") from None
    return FileResponse(
        pdf, as_attachment=True, filename=settings.RESUME_FILE.name, content_type="application/pdf"
    )


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def admin_login_view(request):
    if request.user.is_authenticated:
        return redirect("admin:index" if request.user.is_staff else "home")
    form = AuthenticationForm(request, data=request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        if not user.is_staff:
            messages.error(
                request,
                "You are authenticated, but admin access is restricted to authorized staff accounts.",
            )
            return redirect("admin_login")
        login(request, user)
        return redirect("admin:index")
    return render(request, "login.html", {**context("admin_login"), "auth_form": form})


@require_POST
def admin_logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect("admin_login")


@require_safe
def robots_txt(request):
    return HttpResponse(
        "User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /admin-login/\nDisallow: /admin-logout/\n"
        f"Sitemap: {settings.SITE_URL}{reverse('sitemap_xml')}\n",
        content_type="text/plain",
    )


@require_safe
def sitemap_xml(request):
    root = ElementTree.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    paths = [reverse(page) for page in PAGES]
    paths.extend(reverse("project_detail", args=[slug]) for slug in content.PROJECTS)
    for path in paths:
        ElementTree.SubElement(ElementTree.SubElement(root, "url"), "loc").text = (
            settings.SITE_URL + path
        )
    return HttpResponse(
        ElementTree.tostring(root, encoding="utf-8", xml_declaration=True),
        content_type="application/xml",
    )


@require_safe
def health(request):
    try:
        ContactMessage.objects.only("submission_id").first()
    except DatabaseError:
        return JsonResponse({"status": "unavailable"}, status=503)
    ready = settings.RESUME_FILE.is_file()
    return JsonResponse({"status": "ok" if ready else "unavailable"}, status=200 if ready else 503)


def custom_404(request, exception):
    return render(request, "404.html", context("404"), status=404)


def custom_403(request, exception):
    return render(request, "403.html", context("403"), status=403)


def custom_500(request):
    return render(request, "500.html", context("500"), status=500)
