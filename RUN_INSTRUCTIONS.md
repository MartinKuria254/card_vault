# Credit Card Vault — Run Instructions

## 1. Prerequisites

- Python 3.11+ recommended
- `pip` available

## 2. Install dependencies

```bash
cd c:\Users\user\Desktop\cryptography\project
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 3. Configure encryption (production)

For local development, if `CARD_ENCRYPTION_KEY` is not set, the app derives a Fernet key from `SECRET_KEY`.

For production, generate a dedicated key and set it in the environment:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
set CARD_ENCRYPTION_KEY=<paste-output>
set DJANGO_SECRET_KEY=<long-random-string>
set DJANGO_DEBUG=false
```

## 4. Migrate database

```bash
python manage.py makemigrations accounts vault
python manage.py migrate
```

## 5. Create sample admin user

Either:

```bash
python create_sample_admin.py
```

or:

```bash
python manage.py create_sample_admin
```

Default credentials: username `admin`, password `ChangeMeNow!` — change immediately.

## 6. Run the server

```bash
python manage.py runserver
```

## 7. URLs to verify

| Path | Purpose |
|------|---------|
| `/signup/` | Customer registration (VIEWER + `Customer` profile) |
| `/login/` | Login (all roles) |
| `/admin-login/` | Same login, admin-branded page |
| `/dashboard/` | Role-based hub |
| `/add-card/` | Encrypted card storage |
| `/cards/` | Masked PAN (last 4) for all roles on this page |
| `/admin-dashboard/` | ADMIN only — full decrypt |
| `/customers/` | STAFF + ADMIN — customer PII list |
| `/manage-users/` | ADMIN — create users by role |

## 8. Optional: Django admin

Create a superuser (sets `is_staff` for `/admin/` site; vault role is separate):

```bash
python manage.py createsuperuser
```

Set `role` to `ADMIN` in Django admin for vault pages, or use `create_sample_admin` for vault-only admin.
