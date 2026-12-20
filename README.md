<<<<<<< HEAD
# Student Placement Management System

A student placement management application with a React/Vite frontend and a Flask REST API. It supports student registration and profiles, job listings and applications, and an admin workflow for student approvals and application/job management.

## Technology


- **Frontend:** React, JavaScript, Vite, React Router, CSS
- **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-Migrate, Flask-JWT-Extended
- **Database:** MySQL via PyMySQL

## Project structure

```text
backend/
  app/
    config/
    controllers/
    middleware/
    migrations/
    models/
    repositories/
    schemas/
    services/
    uploads/resumes/
  tests/
  .env.example
  requirements.txt
  run.py
frontend/
  public/
  src/
    assets/
    components/
    context/
    layouts/
    pages/
    routes/
    services/
  .env.example
  package.json
  vite.config.js
```

## Requirements

- Python 3.10 or newer
- Node.js 18 or newer, with npm
- MySQL 8 or a compatible MySQL server

## Local setup (Windows PowerShell)

### 1. Configure MySQL

Create a database and a dedicated MySQL account. For example, run the following in a MySQL client, replacing the sample password with a strong one:

```sql
CREATE DATABASE student_placement
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER 'placement_user'@'127.0.0.1'
  IDENTIFIED BY 'replace-with-a-strong-password';

GRANT ALL PRIVILEGES ON student_placement.* TO 'placement_user'@'127.0.0.1';
```

### 2. Set up and start the backend

From the project root:

```powershell
Set-Location .\backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Edit `backend\.env` with the MySQL database name, user, password, and host. Generate a secret key locally with:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Set the generated value as `SECRET_KEY` in `backend\.env`. Do not commit `.env` or share its contents. Keep the frontend origin list aligned with the URL Vite uses; the example includes `http://localhost:5173` and `http://127.0.0.1:5173`.

Apply database migrations and create the initial admin account:

```powershell
flask --app run.py db upgrade
flask --app run.py create-admin
```

The admin command prompts for an email and then asks for the password twice without echoing it. Use a unique password of at least 12 characters. Start Flask in this terminal:

```powershell
python run.py
```

The backend runs at `http://127.0.0.1:5000`. Its health endpoint is `http://127.0.0.1:5000/api/health`.

### 3. Set up and start the frontend

Open a second PowerShell terminal at the project root:

```powershell
Set-Location .\frontend
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
npm ci
npm run dev
```

The frontend API base URL is configured by `VITE_API_BASE_URL` in `frontend\.env`; the example points to `http://127.0.0.1:5000`. Open the Vite URL shown in the terminal (normally `http://localhost:5173`).

## Application routes

- Student registration: `/register`
- Student login: `/login`
- Admin login: `/admin/login`
- Admin workspace: `/admin`

Students need admin approval before using the protected student features.

## Tests and production build

Backend tests are in `backend/tests`. With the backend virtual environment activated, install pytest if needed and run:

```powershell
python -m pip install pytest
python -m pytest
```

To create a production frontend build:

```powershell
Set-Location .\frontend
npm run build
```

## Push to GitHub

Create an **empty** repository on GitHub (do not initialize it with another README or `.gitignore`). The local project repository is already initialized. From the project root, stage and inspect the files:

```powershell
git add .
git status
```

Before committing, confirm that local `.env` files and uploaded resumes are not listed as staged files. Then commit and push:

```powershell
git commit -m "Initial project setup"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

If GitHub prompts for authentication, use the Git credential manager or a GitHub-supported authentication method; do not put access tokens in this README or i


n the remote URL.
=======
# Student-Placement-And-Recruitment-Management-System
>>>>>>> 339f12da89ea29ee2f2c50ea38f050bb0812acf0
