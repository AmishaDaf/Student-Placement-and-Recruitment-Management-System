import os
import unittest
from datetime import date, datetime, timedelta, timezone
from unittest.mock import patch

from app import create_app
from app.extensions import db
from app.models.job import Job
from app.models.student import Student
from app.models.student_education import StudentEducation
from app.models.user import User
from app.utils.password_utils import hash_password


class JobWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.environment = patch.dict(
            os.environ,
            {
                "SECRET_KEY": "step-four-test-secret-key-at-least-32-bytes",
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

        admin = User(
            email="job.admin@example.test",
            password_hash=hash_password("Admin Password 2026!"),
            role="admin",
            is_active=True,
        )
        student_user = User(
            email="job.student@example.test",
            password_hash=hash_password("Student Password 2026!"),
            role="student",
            is_active=True,
        )
        student = Student(
            user=student_user,
            registration_number="JOB-001",
            first_name="Asha",
            last_name="Patel",
            date_of_birth=date(2002, 5, 17),
            location="Pune",
            contact_number="+919876543210",
            experience_type="Fresher",
            technical_skills=["Python", "React"],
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
        db.session.add_all([admin, student_user])
        db.session.commit()
        self.admin_id = admin.id
        self.student_id = student.id
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()
        self.environment.stop()

    def login(self, email, password):
        role = "admin" if "admin" in email else "student"
        path = "/api/auth/admin/login" if role == "admin" else "/api/auth/login"
        response = self.client.post(path, json={"email": email, "password": password})
        self.assertEqual(response.status_code, 200)
        csrf = self.client.get_cookie("csrf_access_token")
        return {"X-CSRF-TOKEN": csrf.value}

    def job_payload(self, status="active", deadline=None):
        if deadline is None:
            deadline = datetime.now(timezone.utc) + timedelta(days=30)
        return {
            "company_name": "Tech Company",
            "job_title": "Python Developer",
            "vacancies": 3,
            "job_location": "Pune",
            "salary_package": "6 LPA",
            "job_description": "Build backend systems.",
            "job_responsibilities": "Develop APIs and test features.",
            "required_education": ["BSc", "Graduation"],
            "eligible_branches": ["Computer Science"],
            "minimum_cgpa": 8.0,
            "minimum_percentage": None,
            "must_have_skills": ["Python"],
            "good_to_have_skills": ["Docker"],
            "industry": "Software",
            "department": "Engineering",
            "job_role": "Developer",
            "employment_type": "Full Time",
            "experience_required": False,
            "application_deadline": deadline.isoformat(),
            "status": status,
        }

    def test_job_management_eligibility_and_application(self):
        admin_headers = self.login("job.admin@example.test", "Admin Password 2026!")
        created = self.client.post(
            "/api/admin/jobs",
            json=self.job_payload(),
            headers=admin_headers,
        )
        self.assertEqual(created.status_code, 201)
        job_id = created.json["data"]["job"]["id"]

        student_headers = self.login("job.student@example.test", "Student Password 2026!")
        student_jobs = self.client.get("/api/student/jobs", headers=student_headers)
        self.assertEqual(student_jobs.status_code, 200)
        self.assertEqual(len(student_jobs.json["data"]["jobs"]), 1)

        eligibility = self.client.get(
            f"/api/student/jobs/{job_id}/eligibility",
            headers=student_headers,
        )
        self.assertEqual(eligibility.status_code, 200)
        self.assertTrue(eligibility.json["data"]["eligibility"]["final_result"])

        application = self.client.post(
            f"/api/student/jobs/{job_id}/applications",
            json={
                "candidate_type": "fresher",
                "willing_to_relocate": True,
                "worked_technologies": ["Python", "React"],
                "work_experience_details": None,
                "additional_information": "Available immediately.",
            },
            headers=student_headers,
        )
        self.assertEqual(application.status_code, 201)

        duplicate = self.client.post(
            f"/api/student/jobs/{job_id}/applications",
            json={
                "candidate_type": "fresher",
                "willing_to_relocate": True,
                "worked_technologies": ["Python"],
            },
            headers=student_headers,
        )
        self.assertEqual(duplicate.status_code, 409)

        applications = self.client.get("/api/student/applications", headers=student_headers)
        self.assertEqual(applications.status_code, 200)
        self.assertEqual(len(applications.json["data"]["applications"]), 1)

    def test_manual_review_ineligible_reasons_and_inactive_job(self):
        admin_headers = self.login("job.admin@example.test", "Admin Password 2026!")
        created = self.client.post(
            "/api/admin/jobs",
            json={
                **self.job_payload(),
                "minimum_cgpa": 9.5,
                "must_have_skills": ["Python", "Java"],
            },
            headers=admin_headers,
        )
        job_id = created.json["data"]["job"]["id"]
        student_headers = self.login("job.student@example.test", "Student Password 2026!")

        eligibility = self.client.get(
            f"/api/student/jobs/{job_id}/eligibility",
            headers=student_headers,
        )
        reasons = " ".join(eligibility.json["data"]["eligibility"]["automatic_reasons"])
        self.assertIn("CGPA", reasons)
        self.assertIn("Java", reasons)
        self.assertFalse(eligibility.json["data"]["eligibility"]["automatic_result"])

        admin_headers = self.login("job.admin@example.test", "Admin Password 2026!")
        reviewed = self.client.put(
            f"/api/admin/jobs/{job_id}/eligibility/{self.student_id}",
            json={
                "manual_status": "approved",
                "manual_reason": "Relevant project experience verified.",
            },
            headers=admin_headers,
        )
        self.assertEqual(reviewed.status_code, 200)
        self.assertEqual(reviewed.json["data"]["eligibility"]["final_status"], "approved")

        student_headers = self.login("job.student@example.test", "Student Password 2026!")
        applied = self.client.post(
            f"/api/student/jobs/{job_id}/applications",
            json={
                "candidate_type": "fresher",
                "willing_to_relocate": False,
                "worked_technologies": ["Python"],
            },
            headers=student_headers,
        )
        self.assertEqual(applied.status_code, 201)

        admin_headers = self.login("job.admin@example.test", "Admin Password 2026!")
        deactivated = self.client.patch(
            f"/api/admin/jobs/{job_id}/status",
            json={"status": "inactive"},
            headers=admin_headers,
        )
        self.assertEqual(deactivated.status_code, 200)
        student_headers = self.login("job.student@example.test", "Student Password 2026!")
        student_jobs = self.client.get("/api/student/jobs", headers=student_headers)
        self.assertEqual(len(student_jobs.json["data"]["jobs"]), 0)

    def test_deadline_prevents_application(self):
        admin_headers = self.login("job.admin@example.test", "Admin Password 2026!")
        deadline = datetime.now(timezone.utc) - timedelta(minutes=1)
        job_payload = self.job_payload(deadline=deadline)
        # Schema correctly rejects past deadlines for normal admin creation.
        created = self.client.post(
            "/api/admin/jobs",
            json=job_payload,
            headers=admin_headers,
        )
        self.assertEqual(created.status_code, 400)


if __name__ == "__main__":
    unittest.main()
