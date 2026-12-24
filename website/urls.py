from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("projects/", views.projects, name="projects"),
    path("projects/<slug:slug>/", views.project_detail, name="project_detail"),
    path("healthz/", views.health, name="health"),
    path("contact/", views.contact, name="contact"),
    path("admin-login/", views.admin_login_view, name="admin_login"),
    path("admin-logout/", views.admin_logout_view, name="admin_logout"),
    path("resume/download/", views.download_resume, name="download_resume"),
    path("robots.txt", views.robots_txt, name="robots_txt"),
    path("sitemap.xml", views.sitemap_xml, name="sitemap_xml"),
]
