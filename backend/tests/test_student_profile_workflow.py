import io
import os
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from app import create_app
from app.extensions import db
from app.models.student import Student
from app.models.student_education import StudentEducation
from app.models.user import User
from app.utils.password_utils import hash_password


class StudentProfileWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.environment = patch.dict(
            os.environ,
            {
                "SECRET_KEY": "test-step-three-secret-key-at-least-32-bytes",
                "DB_HOST": "127.0.0.1",
                "DB_PORT": "3306",
                "DB_NAME": "test_db",
                "DB_USER": "test_user",
                "DB_PASSWORD": "",
                "FRONTEND_ORIGINS": "http://127.0.0.1:5173",
            },
        )
        self.environment.start()
        self.upload_directory = tempfile.TemporaryDirectory()
        self.app = create_app(
            {
                "TESTING": True,
                "SQLALCHEMY_DATABASE_URI": "sqlite://",
                "SQLALCHEMY_ENGINE_OPTIONS": {},
                "JWT_COOKIE_SECURE": False,
                "RESUME_UPLOAD_DIR": self.upload_directory.name,
            }
        )
        self.context = self.app.app_context()
        self.context.push()
        db.create_all()

        user = User(
            email="approved.student@example.test",
            password_hash=hash_password("Student Password 2026!"),
            role="student",
            is_active=True,
        )
        student = Student(
            user=user,
            registration_number="STEP3-001",
            first_name="Asha",
            last_name="Patel",
            date_of_birth=date(2002, 5, 17),
            location="Pune",
            contact_number="+919876543210",
            experience_type="Fresher",
            technical_skills=["Python"],
            soft_skills=["Communication"],
            hobbies=["Reading"],
            interests=["Data science"],
            preferred_job_positions=["Developer"],
            preferred_job_locations=["Pune"],
            approval_status="approved",
        )
        student.education_records = [
            StudentEducation(
                category="12th",
                institution="Central College",
                board_university="State Board",
                passing_year=2020,
                percentage=88,
                qualification_details="Science",
            )
        ]
        db.session.add(user)
        db.session.commit()
        self.student_id = student.id

        admin = User(
            email="step3.admin@example.test",
            password_hash=hash_password("Admin Password 2026!"),
            role="admin",
            is_active=True,
        )
        db.session.add(admin)
        db.session.commit()
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()
        self.upload_directory.cleanup()
        self.environment.stop()

    def login_student(self):
        response = self.client.post(
            "/api/auth/login",
            json={
                "email": "approved.student@example.test",
                "password": "Student Password 2026!",
            },
        )
        self.assertEqual(response.status_code, 200)
        csrf = self.client.get_cookie("csrf_access_token")
        return {"X-CSRF-TOKEN": csrf.value}

    def test_profile_education_and_completion(self):
        headers = self.login_student()
        profile = self.client.get("/api/students/me/profile", headers=headers)
        self.assertEqual(profile.status_code, 200)
        self.assertGreater(profile.json["data"]["student"]["profile_completion_percentage"], 0)

        update = self.client.put(
            "/api/students/me/profile",
            json={
                "first_name": "Asha",
                "last_name": "Patel",
                "date_of_birth": "2002-05-17",
                "location": "Mumbai",
                "contact_number": "+919876543210",
                "experience_type": "Internship",
                "technical_skills": ["Python", "React"],
                "soft_skills": ["Communication", "Teamwork"],
                "hobbies": ["Reading"],
                "interests": ["Data science"],
                "preferred_job_positions": ["Developer"],
                "preferred_job_locations": ["Mumbai", "Pune"],
            },
            headers=headers,
        )
        self.assertEqual(update.status_code, 200)
        self.assertEqual(update.json["data"]["student"]["location"], "Mumbai")

        education = self.client.post(
            "/api/students/me/education",
            json={
                "category": "Graduation",
                "institution": "City University",
                "board_university": "City University",
                "passing_year": 2024,
                "percentage": None,
                "cgpa": 8.7,
                "qualification_details": "BSc Computer Science",
            },
            headers=headers,
        )
        self.assertEqual(education.status_code, 201)
        education_id = education.json["data"]["education"]["id"]

        deleted = self.client.delete(
            f"/api/students/me/education/{education_id}",
            headers=headers,
        )
        self.assertEqual(deleted.status_code, 200)

        dashboard = self.client.get("/api/students/me/dashboard", headers=headers)
        self.assertEqual(dashboard.status_code, 200)
        self.assertEqual(dashboard.json["data"]["available_jobs"], 0)
        self.assertEqual(dashboard.json["data"]["companies_applied"], 0)
        self.assertTrue(dashboard.json["data"]["job_application_data_available"])

    def test_pdf_resume_validation_upload_replacement_and_download(self):
        headers = self.login_student()
        invalid = self.client.post(
            "/api/students/me/resume",
            data={"resume": (io.BytesIO(b"not a pdf"), "resume.txt")},
            content_type="multipart/form-data",
            headers=headers,
        )
        self.assertEqual(invalid.status_code, 400)

        pdf_one = b"%PDF-1.4\nstudent resume\n%%EOF"
        uploaded = self.client.post(
            "/api/students/me/resume",
            data={"resume": (io.BytesIO(pdf_one), "resume.pdf")},
            content_type="multipart/form-data",
            headers=headers,
        )
        self.assertEqual(uploaded.status_code, 201)
        uploaded_name = uploaded.json["data"]["resume"]["filename"]
        self.assertTrue(uploaded_name.endswith(".pdf"))
        self.assertNotEqual(uploaded_name, "resume.pdf")

        pdf_two = b"%PDF-1.7\nreplacement resume\n%%EOF"
        replaced = self.client.post(
            "/api/students/me/resume",
            data={"resume": (io.BytesIO(pdf_two), "new_resume.pdf")},
            content_type="multipart/form-data",
            headers=headers,
        )
        self.assertEqual(replaced.status_code, 201)
        self.assertNotEqual(replaced.json["data"]["resume"]["filename"], uploaded_name)

        download = self.client.get("/api/students/me/resume/download", headers=headers)
        self.assertEqual(download.status_code, 200)
        self.assertEqual(download.mimetype, "application/pdf")
        self.assertIn(b"replacement resume", download.data)
        download.close()

    def test_admin_and_unauthenticated_users_cannot_access_profile(self):
        unauthenticated = self.app.test_client()
        response = unauthenticated.get("/api/students/me/profile")
        self.assertEqual(response.status_code, 401)

        admin_login = self.client.post(
            "/api/auth/admin/login",
            json={
                "email": "step3.admin@example.test",
                "password": "Admin Password 2026!",
            },
        )
        self.assertEqual(admin_login.status_code, 200)
        csrf = self.client.get_cookie("csrf_access_token")
        admin_profile = self.client.get(
            "/api/students/me/profile",
            headers={"X-CSRF-TOKEN": csrf.value},
        )
        self.assertEqual(admin_profile.status_code, 403)


if __name__ == "__main__":
    unittest.main()
