import os
import unittest
from datetime import timedelta
from unittest.mock import patch

from app import create_app
from app.extensions import db
from flask_jwt_extended import create_access_token
from sqlalchemy import inspect
from app.models.user import User
from app.utils.password_utils import hash_password


def registration_payload(email="student@example.test", registration_number="REG-1001"):
    return {
        "registration_number": registration_number,
        "first_name": "Asha",
        "last_name": "Patel",
        "date_of_birth": "2002-05-17",
        "location": "Pune",
        "email": email,
        "contact_number": "+919876543210",
        "password": "Correct Horse Battery 42!",
        "education": [
            {
                "category": "12th",
                "institution": "Central College",
                "board_university": "State Board",
                "passing_year": 2020,
                "percentage": 88.5,
                "cgpa": None,
                "qualification_details": "Science",
            },
            {
                "category": "Graduation",
                "institution": "City University",
                "board_university": "City University",
                "passing_year": 2024,
                "percentage": None,
                "cgpa": 8.7,
                "qualification_details": "BSc Computer Science",
            },
        ],
        "experience_type": "Internship",
        "technical_skills": ["Python", "React"],
        "soft_skills": ["Communication"],
        "hobbies": ["Reading"],
        "interests": ["Data science"],
        "preferred_job_positions": ["Developer"],
        "preferred_job_locations": ["Pune"],
    }


class AuthWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.environment = patch.dict(
            os.environ,
            {
                "SECRET_KEY": "test-key-not-for-production-with-enough-bytes-123",
                "DB_HOST": "127.0.0.1",
                "DB_PORT": "3306",
                "DB_NAME": "test_db",
                "DB_USER": "test_user",
                "DB_PASSWORD": "",
                "FRONTEND_ORIGINS": "http://127.0.0.1:5173",
            },
        )
        self.environment.start()
        self.app = create_app(
            {
                "TESTING": True,
                "SQLALCHEMY_DATABASE_URI": "sqlite://",
                "SQLALCHEMY_ENGINE_OPTIONS": {},
                "JWT_COOKIE_SECURE": False,
            }
        )
        self.context = self.app.app_context()
        self.context.push()
        db.create_all()
        self.admin = User(
            email="admin@example.test",
            password_hash=hash_password("Admin Password Secure 45!"),
            role="admin",
            is_active=True,
        )
        db.session.add(self.admin)
        db.session.commit()
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()
        self.environment.stop()

    def login_admin(self):
        response = self.client.post(
            "/api/auth/admin/login",
            json={"email": "admin@example.test", "password": "Admin Password Secure 45!"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("HttpOnly", "\n".join(response.headers.getlist("Set-Cookie")))
        csrf = self.client.get_cookie("csrf_access_token")
        self.assertIsNotNone(csrf)
        return {"X-CSRF-TOKEN": csrf.value}

    def register(self, **kwargs):
        return self.client.post("/api/auth/register", json=registration_payload(**kwargs))

    def test_registration_hashes_password_and_rejects_duplicates(self):
        response = self.register()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json["data"]["approval_status"], "pending")

        user = User.query.filter_by(email="student@example.test").one()
        self.assertNotEqual(user.password_hash, "Correct Horse Battery 42!")
        self.assertTrue(user.password_hash.startswith("$2"))
        self.assertEqual(user.student.approval_status, "pending")
        self.assertEqual(len(user.student.education_records), 2)

        duplicate_email = self.register(registration_number="REG-1002")
        self.assertEqual(duplicate_email.status_code, 409)
        duplicate_registration_number = self.register(
            email="other@example.test",
            registration_number="REG-1001",
        )
        self.assertEqual(duplicate_registration_number.status_code, 409)

    def test_admin_approval_student_login_and_role_protection(self):
        registration = self.register()
        student_id = registration.json["data"]["student_id"]
        student_client = self.app.test_client()
        pending_login = student_client.post(
            "/api/auth/login",
            json={"email": "student@example.test", "password": "Correct Horse Battery 42!"},
        )
        self.assertEqual(pending_login.status_code, 403)

        admin_headers = self.login_admin()
        pending = self.client.get("/api/admin/students/pending", headers=admin_headers)
        self.assertEqual(pending.status_code, 200)
        self.assertEqual(len(pending.json["data"]["students"]), 1)

        details = self.client.get(
            f"/api/admin/students/{student_id}",
            headers=admin_headers,
        )
        self.assertEqual(details.status_code, 200)
        self.assertEqual(len(details.json["data"]["student"]["education"]), 2)

        approval = self.client.put(
            f"/api/admin/students/{student_id}/approval",
            json={"approval_status": "approved"},
            headers=admin_headers,
        )
        self.assertEqual(approval.status_code, 200)

        approved_login = student_client.post(
            "/api/auth/login",
            json={"email": "student@example.test", "password": "Correct Horse Battery 42!"},
        )
        self.assertEqual(approved_login.status_code, 200)
        student_csrf = student_client.get_cookie("csrf_access_token")
        forbidden = student_client.get(
            "/api/admin/students/pending",
            headers={"X-CSRF-TOKEN": student_csrf.value},
        )
        self.assertEqual(forbidden.status_code, 403)

    def test_rejection_invalid_credentials_and_invalid_token(self):
        registration = self.register()
        student_id = registration.json["data"]["student_id"]
        admin_headers = self.login_admin()

        rejected = self.client.put(
            f"/api/admin/students/{student_id}/approval",
            json={"approval_status": "rejected"},
            headers=admin_headers,
        )
        self.assertEqual(rejected.status_code, 200)

        student_client = self.app.test_client()
        rejected_login = student_client.post(
            "/api/auth/login",
            json={"email": "student@example.test", "password": "Correct Horse Battery 42!"},
        )
        self.assertEqual(rejected_login.status_code, 403)

        invalid_credentials = student_client.post(
            "/api/auth/login",
            json={"email": "student@example.test", "password": "Wrong password"},
        )
        self.assertEqual(invalid_credentials.status_code, 401)

        self.client.set_cookie("access_token_cookie", "not-a-valid-jwt", path="/api")
        csrf = self.client.get_cookie("csrf_access_token")
        response = self.client.get(
            "/api/admin/students/pending",
            headers={"X-CSRF-TOKEN": csrf.value if csrf else ""},
        )
        self.assertEqual(response.status_code, 401)

    def test_expired_jwt_is_rejected(self):
        expired_token = create_access_token(
            identity=str(self.admin.id),
            expires_delta=timedelta(seconds=-1),
        )
        self.client.set_cookie("access_token_cookie", expired_token, path="/api")
        self.client.set_cookie("csrf_access_token", "test-csrf-token")
        response = self.client.get(
            "/api/admin/students/pending",
            headers={"X-CSRF-TOKEN": "test-csrf-token"},
        )
        self.assertEqual(response.status_code, 401)

    def test_registration_validation_rejects_missing_education_score(self):
        payload = registration_payload()
        payload["education"][0]["percentage"] = None
        response = self.client.post("/api/auth/register", json=payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("errors", response.json)

    def test_database_migration_creates_authentication_tables(self):
        db.drop_all()
        result = self.app.test_cli_runner().invoke(args=["db", "upgrade"])
        self.assertEqual(result.exit_code, 0, result.output)
        with self.app.app_context():
            table_names = set(inspect(db.engine).get_table_names())
            student_columns = {
                column["name"] for column in inspect(db.engine).get_columns("students")
            }
        self.assertTrue({"users", "students", "student_education"}.issubset(table_names))
        self.assertTrue(
            {
                "resume_filename",
                "resume_path",
                "resume_mime_type",
                "resume_size_bytes",
                "resume_uploaded_at",
            }.issubset(student_columns)
        )
        self.assertTrue(
            {"jobs", "job_eligibility", "job_applications"}.issubset(table_names)
        )

    def test_create_admin_cli_prompts_for_password_and_hashes_it(self):
        result = self.app.test_cli_runner().invoke(
            args=["create-admin", "--email", "new.admin@example.test"],
            input="A Secure Admin Password 2026!\nA Secure Admin Password 2026!\n",
        )
        self.assertEqual(result.exit_code, 0, result.output)
        admin = User.query.filter_by(email="new.admin@example.test").one()
        self.assertEqual(admin.role, "admin")
        self.assertNotEqual(admin.password_hash, "A Secure Admin Password 2026!")
        self.assertIn("Admin account created.", result.output)


if __name__ == "__main__":
    unittest.main()
