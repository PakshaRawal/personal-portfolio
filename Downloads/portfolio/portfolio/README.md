# Your Name — Portfolio Website

A full-stack portfolio site: Flask backend, server-rendered Jinja templates,
vanilla HTML/CSS/JS frontend, and a real (validated + spam-protected)
contact form. All content lives in JSON files so you can update your
projects/skills/experience without touching Python.

```
portfolio/
├── app/
│   ├── __init__.py                # app factory, security headers, DB init
│   ├── blueprints/
│   │   ├── main/routes.py         # home page + resume download
│   │   └── contact/
│   │       ├── forms.py           # WTForms validation + honeypot
│   │       └── routes.py          # /contact POST handler, email + storage
│   ├── data/                      # <-- YOUR CONTENT GOES HERE (JSON files)
│   │   ├── profile.json
│   │   ├── projects.json
│   │   ├── skills.json
│   │   ├── experience.json
│   │   ├── education.json
│   │   └── testimonials.json
│   ├── static/
│   │   ├── css/style.css
│   │   ├── js/main.js
│   │   ├── images/                # <-- YOUR PHOTO + PROJECT SCREENSHOTS
│   │   └── files/cv.pdf           # <-- YOUR RESUME
│   └── templates/
│       ├── base.html
│       ├── index.html
│       └── partials/
├── config.py
├── run.py
├── requirements.txt
├── .env.example
└── instance/                      # created at runtime, holds the SQLite DB
```

## 1. Setup

```bash
# 1. Clone/copy the project, then create a virtual environment
cd portfolio
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create your local environment file
cp .env.example .env
# then open .env and fill in SECRET_KEY, OWNER_EMAIL, MAIL_* etc.

# 4. Run the dev server
python run.py
```

Visit **http://127.0.0.1:5000**.

Generate a real `SECRET_KEY` rather than leaving the placeholder:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

## 2. Adding your own content

Everything you listed as "placeholder" lives in `app/data/*.json`:

| File | Controls |
|---|---|
| `profile.json` | Name, title, bio, contact info, social links, resume filename |
| `projects.json` | Project cards — title, description, image, tags, links |
| `skills.json` | Skill categories and items |
| `experience.json` | Work history timeline |
| `education.json` | Education timeline |
| `testimonials.json` | Quotes from colleagues/clients |

Edit these files directly — no code changes, no restart needed in dev
mode (Flask's reloader picks it up).

**Media files:**
- Replace `app/static/images/profile.jpg` with your headshot.
- Replace `app/static/images/projects/project1.jpg` (etc.) with real
  screenshots — filenames must match the `"image"` field in `projects.json`.
- Replace `app/static/files/cv.pdf` with your actual CV.
- Replace `app/static/images/favicon.png` with your own icon.

Add more projects/jobs/testimonials by adding more objects to the
respective JSON array — the templates loop over whatever is there.

## 3. The contact form — how it works

- **Client side** (`main.js`): submits via `fetch()` so the page doesn't
  reload, and shows a status message.
- **Server side** (`app/blueprints/contact/`):
  - `forms.py` defines validation rules with Flask-WTF (required fields,
    length limits, email format) and a CSRF token.
  - `routes.py` re-validates everything server-side (**never trust the
    client** — anyone can bypass HTML/JS validation with a raw HTTP
    request), rejects obvious bots via a hidden honeypot field, rate-limits
    to 5 submissions/minute/IP, saves the message to a local SQLite
    database (`instance/contact_messages.sqlite3`) as a durable backup,
    then attempts to email you a notification via SMTP.
- If you don't configure `MAIL_SERVER` in `.env`, the app just logs
  the message and stores it in SQLite — handy for local development
  without setting up email.

**To enable real email notifications:** fill in `MAIL_SERVER`,
`MAIL_USERNAME`, `MAIL_PASSWORD` in `.env`. For Gmail, you'll need an
[App Password](https://myaccount.google.com/apppasswords) (not your
normal password) since Google blocks plain SMTP login for regular
accounts. Alternatively use a transactional email provider (SendGrid,
Mailgun, Postmark, Amazon SES) — swap in their SMTP credentials the
same way.

## 4. Security practices already built in

- **Secrets in environment variables** — `config.py` reads everything
  from `os.environ`/`.env`, never hard-coded. `.env` is gitignored.
- **CSRF protection** on the contact form via Flask-WTF.
- **Server-side validation** for every field (length, required, email
  format) — this is the actual security boundary; the HTML5 `required`
  attributes are just UX.
- **Honeypot anti-spam field**, invisible to real users via CSS.
- **Rate limiting** (`Flask-Limiter`) — 5 contact submissions/minute/IP.
- **Security headers** on every response (`X-Content-Type-Options`,
  `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, and HSTS
  when `FORCE_HTTPS=True`).
- **No secrets or debug mode in production** — `DEBUG` is only true
  when `FLASK_ENV=development`.

Before going live, also:
- Set `FLASK_ENV=production` and `FORCE_HTTPS=True` in your production
  environment's env vars.
- Never commit `.env` — only `.env.example` should be in version control.
- Consider adding a real CAPTCHA (e.g. hCaptcha/Turnstile) if spam gets
  past the honeypot.

## 5. Running in production

Flask's built-in server (`python run.py`) is for development only. Use
a real WSGI server:

```bash
gunicorn "app:create_app()" --bind 0.0.0.0:8000 --workers 3
```

(`gunicorn` is already in `requirements.txt`.)

### Hosting options

**PythonAnywhere** — simplest for a small Flask app with zero DevOps:
1. Upload your code (or `git clone` it) in a Bash console.
2. Create a virtualenv and `pip install -r requirements.txt`.
3. In the **Web** tab, create a new web app → "Manual configuration" →
   point the WSGI file at `app:create_app()`.
4. Set your environment variables in the WSGI config file or a `.env`
   file read by `python-dotenv`.

**Render / Railway / Heroku** (any Git-based PaaS) — very similar flow:
1. Add a `Procfile`:
   ```
   web: gunicorn "app:create_app()"
   ```
2. Push your repo; set env vars (`SECRET_KEY`, `MAIL_*`, etc.) in the
   platform's dashboard, not in the repo.
3. Note: on most of these, the local filesystem is ephemeral — SQLite
   contact-message storage may reset on redeploy. For anything beyond a
   personal portfolio's contact form, consider swapping the SQLite file
   for the platform's managed Postgres (a couple of lines change in
   `app/__init__.py` and the `sqlite3` calls in `routes.py`).

**Vercel** — Vercel's Python support targets serverless functions, not
long-running Flask apps with local file storage; if you want to deploy
there you'd adapt the contact-form storage to an external database
(e.g. Vercel Postgres) rather than local SQLite. For a Flask app like
this, PythonAnywhere or Render/Railway is a more direct fit.

## 6. SEO & performance tips

- `base.html` already includes title/description/Open Graph/Twitter
  meta tags pulled from `profile.json` — keep `tagline` under ~160
  characters so it reads well as a search snippet.
- Add a `robots.txt` and `sitemap.xml` in `app/static/` once you have a
  real domain.
- Images: the placeholders are small JPEGs; when you add real photos,
  compress them (e.g. via [Squoosh](https://squoosh.app)) and keep
  project screenshots under ~200KB. `loading="lazy"` is already set on
  project images; the hero photo intentionally loads eager since it's
  above the fold.
- Fonts are loaded from Google Fonts with `preconnect` hints already in
  `base.html` to reduce render-blocking delay.
- Run your live site through [PageSpeed Insights](https://pagespeed.web.dev/)
  once deployed and address anything it flags.
- Use a real custom domain + HTTPS (most hosts above provide free TLS
  certificates automatically).

## 7. Customizing the design

The visual design (`app/static/css/style.css`) uses a "technical
blueprint" direction — deep navy, faint grid paper, monospace section
labels styled like drafting-sheet annotations. All colors and fonts are
CSS custom properties at the top of the file (`:root { ... }`), so you
can reskin the whole site by changing a handful of values there.
