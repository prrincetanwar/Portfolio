"""Read-only release checks. Pass the origin explicitly. Never log in or submit a form."""

import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

PDF = Path(__file__).resolve().parents[1] / "media" / "resume" / "PRINCE-TANWAR-22-12-2026.pdf"


def verify(origin):
    dest = urlsplit(origin)
    if (
        not dest.netloc
        or dest.path
        or dest.query
        or dest.fragment
        or dest.scheme not in ("http", "https")
    ):
        raise SystemExit("Expected an HTTP(S) origin without a path.")

    def fetch(route, kind="text/html"):
        with urlopen(origin + route, timeout=45) as response:
            if (
                response.status != 200
                or response.headers.get_content_type() != kind
                or response.geturl() != origin + route
            ):
                raise SystemExit(f"Unexpected response at {route}")
            return response.read()

    pages = {
        "/": ["Software Engineer", "Eduskill", "2027", "#experience"],
        "/about/": ["Java", "Eduskill"],
        "/projects/": ['id="codehub"', 'id="evexa"', "Additional projects"],
        "/contact/": ["contactForm"],
        "/admin-login/": ["id_username"],
    }
    for slug in ("staycore", "nexora", "aegis", "codehub", "evexa"):
        pages[f"/projects/{slug}/"] = ["How it works", f"/projects/#{slug}"]
    for page, expected in pages.items():
        html = fetch(page).decode()
        if any(word not in html for word in expected + ["/resume/download/"]):
            raise SystemExit(f"Content mismatch at {page}")
        print("PASS", page)
    if fetch("/resume/download/", "application/pdf") != PDF.read_bytes():
        raise SystemExit("Unexpected resume bytes")
    if json.loads(fetch("/healthz/", "application/json")) != {"status": "ok"}:
        raise SystemExit("Health check failed")
    if b"projects/aegis/" not in fetch(
        "/sitemap.xml", "application/xml"
    ) or b"Sitemap: https://" not in fetch("/robots.txt", "text/plain"):
        raise SystemExit("Crawler metadata mismatch")
    print("PASS resume, health, sitemap and robots")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    verify(parser.parse_args().origin.rstrip("/"))
