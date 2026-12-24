# Prince Tanwar • Software Engineer

Django 6.1.4, server-rendered templates, local Poppins fonts and Bootstrap Icons, WhiteNoise and Gunicorn. The public origin is [portfolio-ae6x.onrender.com](https://portfolio-ae6x.onrender.com/). A local checkout does not update that site.

## Start a clean local copy

Use Python 3.12 (tested on 3.12.16) and run these commands from the directory containing manage.py. Do not use production environment variables or an existing production database for tests.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate --noinput
python manage.py runserver 127.0.0.1:8000
```

Open [the local homepage](http://127.0.0.1:8000/). Use Ctrl+C to stop it. If needed, run `python manage.py createsuperuser` interactively in the same environment. Use the footer staff login at `/admin-login/` and the Django dashboard at `/admin/`. Logout submits a CSRF-protected POST.

The default local database is a new, ignored `local.sqlite3`. Set `SQLITE_PATH` for a different local file. Local development generates a temporary key when none is configured, so sessions can expire on restart. Use a private, persistent `DJANGO_SECRET_KEY` for session continuity. Environment variables are read from the process, without an automatic .env loader.

## Run the checks

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py collectstatic --noinput
python manage.py test -v 2
python -m pip install -r requirements-qa.txt
python -m playwright install --with-deps chromium firefox webkit
python manage.py test qa.browser -v 2
```

The browser suite starts an isolated local Django server and test database with a temporary staff account. It uses in-memory email. Each engine checks ten routes at nine widths, then navigation, deep links, theme, filters, PDF bytes, form submission, staff access and console errors. Set CHROMIUM_PATH only to select a compatible local Chromium executable. Use a desktop browser for additional visual review of motion, touch emulation, text zoom and small landscape screens.

For an already-running development server use `python qa/smoke.py http://127.0.0.1:8000`. This script performs GET requests only. It checks public content, status codes, metadata and the exact PDF.

## Maintain the site

- `website/content.py` holds résumé facts, ordered projects, links, skill groups and experience. Templates share these definitions. Keep project slugs stable for old bookmarks. The admin inbox is the only site-specific database model. Editing public content requires a code release.
- The homepage features STAYCORE, Trustworthy AI and Critical Infrastructure, and AEGIS. The [projects page](https://portfolio-ae6x.onrender.com/projects/) also shows EVEXA and CodeHub. Project pages are under `/projects/<slug>/`. No speculative demos or progress scores are included.
- The public download at `/resume/download/` streams the versioned PDF in `media/resume/`. It includes the contact information in the supplied PDF. Before release, review that information. To change it, add the approved PDF, adjust the .gitignore exception, RESUME_FILE, the QA smoke filename, and the expected filename and SHA-256 in website/tests.py. Run `sha256sum media/resume/*.pdf` to verify. Remove superseded copies from the release. Update the social preview asset if the headline changes.
- Contact submissions save to the database. Each rendered form has a unique submission ID. A retry of the same form reuses the row. New forms can submit a new message. Email is an optional notification to the owner. The success state confirms inbox storage.
- To enable notifications, provide CONTACT_NOTIFY_TO, DEFAULT_FROM_EMAIL, EMAIL_HOST, EMAIL_PORT, EMAIL_HOST_USER and EMAIL_HOST_PASSWORD using a trusted SMTP service. EMAIL_USE_TLS defaults to true for STARTTLS, and the port defaults to 587. Verify provider and hosting plan support first. With notifications off, check messages in the admin inbox. Delivery failure after a save logs the record ID, and the database remains authoritative.
- The fonts and icon subset are distributed under the notices in static/fonts/OFL.txt and static/images/Bootstrap-Icons-LICENSE.txt. Third-party browser CDNs are unnecessary.

## Preserve data before a release

The previous branch tracked SQLite and compiled Python files. Back up private data outside any checkout before switching branches. Use a fresh clone for review. Removing files from a new commit leaves older revisions intact. Rotate any exposed secrets and affected passwords, invalidate old sessions and review [GitHub's sensitive-data guidance](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository). Do not restore the historical database from Git or reuse old login data.

Before restarting or redeploying Render, identify and back up the current live database. The [default filesystem is ephemeral](https://render.com/docs/disks). Confirm whether a persistent disk or external database is already configured. If the source is SQLite, pause writes during final export. On the existing server, use its current settings and a private destination, with umask 077. Export only the needed contact rows using `python manage.py dumpdata website.ContactMessage --indent 2 --output /private/path/contacts.json` with a real private path. Transfer the backup to secure storage and verify the count before changing the service. Never put the export in the repository. Keep a separate recoverable backup of the original database.

For a new, empty Postgres target, rehearse on an isolated copy, apply migrations, confirm zero existing contacts, then run `python manage.py loaddata /private/path/contacts.json` once against the empty target. Reconcile counts and timestamps. Recreate staff accounts with new passwords and the minimum needed permissions. For a nonempty target, reconcile rows separately before any import. Never load a fixture over existing IDs. No automatic copy from SQLite occurs.

## Deploy to Render after approval

1. Use a separate review branch and a staging service first. Keep automatic deployment off until the release is approved. Back up current data before any settings change that can restart the service.
2. Provision a persistent PostgreSQL database in the service region. Use its internal URL for DATABASE_URL. The production settings require PostgreSQL and a stable DJANGO_SECRET_KEY. Generate the key privately. Do not commit secrets or share them in logs.
3. Use a Python web service with the repository root as its working directory. Keep .python-version or set PYTHON_VERSION to 3.12.16. Set DJANGO_ENV=production and SITE_URL to the final HTTPS origin without a trailing path. Render provides RENDER and RENDER_EXTERNAL_HOSTNAME. For other domains, use DJANGO_ALLOWED_HOSTS as a comma-separated list if needed. Set TRUST_HTTPS_PROXY=true outside Render only behind a trusted proxy that replaces X-Forwarded-Proto.
4. Use build command `./build.sh`, start command `./start.sh`, and health check `/healthz/`. If an unzip tool loses executable permissions, use `chmod +x build.sh start.sh`. The build installs pinned dependencies, collects fingerprinted assets and runs Django checks. Startup runs additive migrations and binds Gunicorn to PORT. For multiple replicas, run migrations once in a pre-deploy job and start each replica with the Gunicorn command in start.sh. Logs go to standard output and standard error.
5. Use `python manage.py check --deploy` with actual production settings and review the output. The supplied Render origin preserves its previous HSTS settings. Custom domains default to shorter HSTS without subdomain coverage or preload. Enable these only after reviewing HTTPS coverage for every affected host. The related settings are DJANGO_SECURE_HSTS_SECONDS, DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS and DJANGO_SECURE_HSTS_PRELOAD.
6. Verify the staging database, sign in as approved staff and confirm the inbox. There are no runtime user uploads. The résumé and static assets ship with the release. If adding uploads later, configure durable media storage separately.
7. After authorized promotion, confirm the deployed commit in Render. Run `python qa/smoke.py https://portfolio-ae6x.onrender.com` and open `/projects/#codehub` on mobile. Check the download, theme, navigation and links. Avoid sending test messages to the production inbox. Review logs and verify the same database remains available after the next planned restart.

See [Render's Django deployment guide](https://render.com/docs/deploy-django) and [Python runtime settings](https://render.com/docs/python-version).

## Rollback

Keep the pre-release backup, release SHA and prior environment configuration privately. If the release fails, pause writes and snapshot new messages. Restore a previously verified build compatible with the same PostgreSQL database, or deploy a corrected release. The original SQLite-only build does not read PostgreSQL. Do not roll back to its tracked database. The new submission ID field is nullable, so leave it in place for a compatible code rollback. For a data recovery, restore to a separate database, reconcile new messages, run smoke checks and switch over only after verification.
