# PC Recommendation System - Complete Project Guide

This is the single source of truth for this project.

## 1) What this project does

The app helps users build a PC by:
- browsing components by category,
- generating recommended builds from budget/use-case,
- adding items to cart,
- saving generated builds.

It also has an admin panel to add, update, and delete components.

## 2) Tech stack

- Backend: Flask
- Database: MySQL
- Python connector: mysql-connector-python
- Frontend: Jinja templates + Bootstrap

## 3) Current architecture (organized for beginners)

Code is split into small modules:

- app.py
  - Thin startup entrypoint only.
- pc_app/__init__.py
  - Flask app factory.
- pc_app/config.py
  - Reads all environment settings.
- pc_app/db.py
  - Database connection and query helper.
- pc_app/routes/public.py
  - User-facing routes.
- pc_app/routes/admin.py
  - Admin routes.
- pc_app/image_utils.py
  - Image fallback utility.
- setup_db.py
  - Database setup, schema updates, sample seed, image migration.
- run.sh
  - One-command bootstrap and run.

## 4) Database design summary

Database name: pc

Tables:
- users
- components
- cart
- saved_builds

Important columns in components:
- image (legacy filename)
- image_data (LONGBLOB)
- image_mime (VARCHAR)

Images are served from DB through /component-image/<id>.

## 5) Image system (important)

Goal achieved: images should be in database, not folder for runtime use.

How it works now:
- Admin upload stores image bytes in components.image_data.
- UI reads images via /component-image/<id> route.
- setup_db.py migrates matching files from static/uploads into DB blobs.

The static/uploads folder can remain as migration source/archive, but runtime display is DB-driven.

## 6) Quick start (recommended)

From project root:

```bash
chmod +x run.sh
./run.sh
```

What run.sh does:
1. Creates venv if missing
2. Installs dependencies
3. Runs setup_db.py
4. Starts Flask on http://127.0.0.1:3000

## 7) Manual setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 setup_db.py
python3 app.py
```

## 8) Environment variables

Defaults are beginner-safe. Override when needed:

```bash
# App
export APP_SECRET_KEY="change-me"
export ADMIN_USERNAME="admin"
export ADMIN_PASSWORD="admin123"

# App DB connection
export DB_HOST="localhost"
export DB_PORT="3306"
export DB_NAME="pc"
export DB_USER="pcapp"
export DB_PASSWORD="jaat"

# Setup admin DB access
export DB_ADMIN_USER="root"
export DB_ADMIN_PASSWORD=""

# Setup-created app user
export APP_DB_USER="pcapp"
export APP_DB_PASSWORD="jaat"
```

## 9) First-time MySQL troubleshooting

If setup_db.py shows access denied (1045/1698), run:

```bash
sudo mysql -e "CREATE DATABASE IF NOT EXISTS pc;"
sudo mysql -e "CREATE USER IF NOT EXISTS 'pcapp'@'localhost' IDENTIFIED BY 'jaat';"
sudo mysql -e "GRANT ALL PRIVILEGES ON pc.* TO 'pcapp'@'localhost'; FLUSH PRIVILEGES;"
```

Then run:

```bash
python3 setup_db.py
```

## 10) Verify project health

### Verify DB image coverage

```sql
USE pc;
SELECT COUNT(*) AS total_components FROM components;
SELECT COUNT(*) AS with_images
FROM components
WHERE image_data IS NOT NULL AND OCTET_LENGTH(image_data) > 0;
```

### Verify app starts

```bash
python3 app.py
```

If port 3000 is busy, stop old process or run with another port.

## 11) Main routes

Public:
- /
- /register
- /login
- /logout
- /components/<category>
- /component-image/<id>
- /add_to_cart/<id>
- /cart
- /recommend
- /saved_builds

Admin:
- /admin/login
- /admin/components
- /admin/dashboard
- /admin/add_component
- /admin/update_component/<id>
- /admin/delete_component/<id>
- /admin/logout

## 12) Beginner workflow (daily)

1. Start MySQL if needed.
2. Activate venv.
3. Run python3 app.py.
4. Use UI and admin panel.
5. Re-run python3 setup_db.py only when you need schema/seed/migration updates.

## 13) Security and production notes

Current auth is demo-style in user login/register.
Before production:
- implement real user auth,
- hash passwords,
- rotate admin credentials from env,
- run with production WSGI server,
- disable debug mode.

## 14) Single-document policy

All previous auxiliary markdown files were removed.
Maintain this README as the only project documentation file.
