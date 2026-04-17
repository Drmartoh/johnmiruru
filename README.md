## John Miruru Campaign Website (Django)

Full-stack political campaign website for **John Miruru**, MCA candidate for **Gachui/Ruthimitu Ward, Kenya**.

### Features
- **Modern Tailwind UI** (CDN-based, PythonAnywhere-friendly)
- **Pages**: Home, About, Achievements, Manifesto, News/Blog, Events + RSVP, Get Involved (Supporter + Volunteer), Donations (M-Pesa instructions + simulated pledge), Gallery (lightbox), Contact (form + map)
- **Backend** (Django admin):
  - Supporters, Volunteers
  - Blog posts (list + detail)
  - Events + RSVPs
  - Achievements, Gallery
  - Contact messages
  - Homepage poll (question + choices)
- **CSV export** for supporters (admin action)
- **Seed command** to generate realistic sample content + placeholder images into `media/`

---

### Local setup (Windows / PowerShell)

Create a virtualenv (recommended), install dependencies, migrate, seed data, run server:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt

python manage.py migrate
python manage.py seed_campaign

python manage.py createsuperuser
python manage.py runserver
```

Open:
- Site: `http://127.0.0.1:8000/`
- Admin: `http://127.0.0.1:8000/admin/`

---

### Project structure
- `john_miruru_campaign/` – Django project settings/urls/wsgi
- `campaign/` – Main app (models, views, admin, forms, seed command)
- `templates/campaign/` – All site templates
- `static/` – CSS/JS/images (Tailwind is loaded via CDN)
- `media/` – Uploaded and generated images (created after seeding/uploads)

---

### PythonAnywhere deployment notes (SQLite → PostgreSQL later)

**1) Upload code**
- Zip your project folder and upload, or clone from a git repo (recommended).

**2) Create a virtualenv on PythonAnywhere**
- Use the PythonAnywhere console:

```bash
mkvirtualenv --python=python3.12 johnmiruru
pip install -r requirements.txt
```

**3) Configure the web app**
- In the Web tab, set the WSGI file to your project’s WSGI module:
  - `john_miruru_campaign.wsgi`

**4) Static files**
- This project uses:
  - `STATIC_ROOT = <project>/staticfiles`
  - `STATICFILES_DIRS = <project>/static`

Collect static:

```bash
python manage.py collectstatic
```

In PythonAnywhere Web tab → Static files:
- URL: `/static/`
- Directory: `/home/<your_username>/<your_project>/staticfiles`

**5) Media files**
- Add a mapping for media uploads:
  - URL: `/media/`
  - Directory: `/home/<your_username>/<your_project>/media`

**6) Database**
- Default is SQLite (`db.sqlite3`) for fast start.
- When scaling, switch `DATABASES` in `john_miruru_campaign/settings.py` to PostgreSQL (PythonAnywhere provides a managed Postgres option).

**7) Seed content (optional)**

```bash
python manage.py migrate
python manage.py seed_campaign
```

---

### Customization checklist
- Replace placeholder WhatsApp number in `templates/campaign/base.html`
- Replace Paybill/Account placeholders in `templates/campaign/donations.html`
- Replace the YouTube embed in `templates/campaign/about.html` with the official campaign video
- Upload real photos in Admin for:
  - Events (`Event.cover_image`)
  - Achievements (`Achievement.image`)
  - Gallery (`GalleryItem.image`)

