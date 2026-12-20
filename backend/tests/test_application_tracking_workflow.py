import os
import unittest
from datetime import date, datetime, timedelta, timezone
from unittest.mock import patch

from app import create_app
from app.extensions import db
from app.models.job import Job
from app.models.job_application import JobApplication
from app.models.student import Student
from app.models.student_education import StudentEducation
from app.models.user import User
from app.utils.password_utils import hash_password


class ApplicationTrackingWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.environment = patch.dict(
            os.environ,
            {
                "SECRET_KEY": "step-five-test-secret-key-at-least-32-bytes",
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

        admin = User(email="track.admin@example.test", password_hash=hash_password("Admin Password 2026!"), role="admin", is_active=True)
        student_user = User(email="track.student@example.test", password_hash=hash_password("Student Password 2026!"), role="student", is_active=True)
        other_user = User(email="other.student@example.test", password_hash=hash_password("Student Password 2026!"), role="student", is_active=True)
        student = Student(
            user=student_user,
            registration_number="TRACK-001",
            first_name="Asha",
            last_name="Patel",
            date_of_birth=date(2002, 5, 17),
            location="Pune",
            contact_number="+919876543210",
            experience_type="Fresher",
            technical_skills=["Python"],
            soft_skills=["Communication"],
            hobbies=["Reading"],
            interests=["Technology"],
            preferred_job_positions=["Developer"],
            preferred_job_locations=["Pune"],
            approval_status="approved",
        )
        student.education_records = [
            StudentEducation(
                category="Graduation",
                institution="City University",
                board_university="City University",
                passing_year=2024,
                cgpa=8.5,
                qualification_details="BSc Computer Science",
            )
        ]
        other = Student(
            user=other_user,
            registration_number="TRACK-002",
            first_name="Other",
            last_name="Student",
            date_of_birth=date(2001, 5, 17),
            location="Mumbai",
            contact_number="+919876543211",
            experience_type="Fresher",
            technical_skills=["Python"],
            soft_skills=["Communication"],
            hobbies=[],
            interests=[],
            preferred_job_positions=["Developer"],
            preferred_job_locations=["Mumbai"],
            approval_status="approved",
        )
        job = Job(
            company_name="Track Company",
            job_title="Python Developer",
            vacancies=2,
            job_location="Pune",
            job_description="Build services.",
            required_education=["Graduation"],
            eligible_branches=["Computer Science"],
            minimum_cgpa=8.0,
            must_have_skills=["Python"],
            good_to_have_skills=["Docker"],
            employment_type="Full Time",
            experience_required=False,
            application_deadline=datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(days=30),
            status="active",
        )
        db.session.add_all([admin, student_user, other_user, student, other, job])
        db.session.commit()
        self.admin_id = admin.id
        self.student_id = student.id
        self.other_id = other.id
        self.job_id = job.id
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()
        self.environment.stop()

    def login(self, email, password):
        path = "/api/auth/admin/login" if "admin" in email else "/api/auth/login"
        response = self.client.post(path, json={"email": email, "password": password})
        self.assertEqual(response.status_code, 200)
        csrf = self.client.get_cookie("csrf_access_token")
        return {"X-CSRF-TOKEN": csrf.value}

    def submit_application(self):
        headers = self.login("track.student@example.test", "Student Password 2026!")
        response = self.client.post(
            f"/api/student/jobs/{self.job_id}/applications",
            json={
                "candidate_type": "fresher",
                "willing_to_relocate": True,
                "worked_technologies": ["Python"],
            },
            headers=headers,
        )
        self.assertEqual(response.status_code, 201)
        return response.json["data"]["application"]["id"], headers

    def test_admin_status_history_and_student_tracking(self):
        application_id, student_headers = self.submit_application()

        admin_headers = self.login("track.admin@example.test", "Admin Password 2026!")
        applications = self.client.get("/api/admin/applications", headers=admin_headers)
        self.assertEqual(applications.status_code, 200)
        self.assertEqual(len(applications.json["data"]["applications"]), 1)

        filtered = self.client.get(
            "/api/admin/applications?status=Pending&search=Asha",
            headers=admin_headers,
        )
        self.assertEqual(filtered.status_code, 200)
        self.assertEqual(len(filtered.json["data"]["applications"]), 1)

        updated = self.client.put(
            f"/api/admin/applications/{application_id}/status",
            json={"status": "Reviewing", "remarks": "Application is under review."},
            headers=admin_headers,
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json["data"]["application"]["status"], "Reviewing")
        self.assertEqual(len(updated.json["data"]["application"]["status_history"]), 2)

        selected = self.client.put(
            f"/api/admin/applications/{application_id}/status",
            json={"status": "Selected", "remarks": "Congratulations."},
            headers=admin_headers,
        )
        self.assertEqual(selected.status_code, 200)
        self.assertEqual(len(selected.json["data"]["application"]["status_history"]), 3)

        student_headers = self.login("track.student@example.test", "Student Password 2026!")
        tracking = self.client.get(
            f"/api/student/applications/{application_id}/tracking",
            headers=student_headers,
        )
        self.assertEqual(tracking.status_code, 200)
        self.assertEqual(tracking.json["data"]["application"]["status"], "Selected")
        self.assertEqual(tracking.json["data"]["application"]["admin_remarks"], "Congratulations.")

        dashboard = self.client.get("/api/students/me/dashboard", headers=student_headers)
        self.assertEqual(dashboard.status_code, 200)
        counts = dashboard.json["data"]["application_statistics"]
        self.assertEqual(counts["total"], 1)
        self.assertEqual(counts["selected"], 1)
        self.assertEqual(counts["pending"], 0)

    def test_student_cannot_view_or_change_another_application_status(self):
        application_id, _student_headers = self.submit_application()

        other_headers = self.login("other.student@example.test", "Student Password 2026!")
        details = self.client.get(
            f"/api/student/applications/{application_id}/tracking",
            headers=other_headers,
        )
        self.assertEqual(details.status_code, 404)

        forbidden = self.client.put(
            f"/api/admin/applications/{application_id}/status",
            json={"status": "Rejected", "remarks": "No"},
            headers=other_headers,
        )
        self.assertEqual(forbidden.status_code, 403)


if __name__ == "__main__":
    unittest.main()
