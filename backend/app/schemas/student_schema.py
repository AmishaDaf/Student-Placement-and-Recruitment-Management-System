from marshmallow import RAISE, Schema, fields


class EducationOutputSchema(Schema):
    id = fields.Integer()
    category = fields.String()
    institution = fields.String()
    board_university = fields.String()
    passing_year = fields.Integer()
    percentage = fields.Decimal(as_string=True, allow_none=True)
    cgpa = fields.Decimal(as_string=True, allow_none=True)
    qualification_details = fields.String(allow_none=True)


class StudentOutputSchema(Schema):
    class Meta:
        unknown = RAISE

    id = fields.Integer()
    user_id = fields.Integer()
    email = fields.String(attribute="user.email")
    registration_number = fields.String()
    first_name = fields.String()
    last_name = fields.String()
    date_of_birth = fields.Date()
    location = fields.String()
    contact_number = fields.String()
    experience_type = fields.String()
    technical_skills = fields.List(fields.String())
    soft_skills = fields.List(fields.String())
    hobbies = fields.List(fields.String())
    interests = fields.List(fields.String())
    preferred_job_positions = fields.List(fields.String())
    preferred_job_locations = fields.List(fields.String())
    approval_status = fields.String()
    created_at = fields.DateTime()
    updated_at = fields.DateTime()
    education = fields.List(fields.Nested(EducationOutputSchema), attribute="education_records")
    resume_filename = fields.String(allow_none=True)
    resume_mime_type = fields.String(allow_none=True)
    resume_size_bytes = fields.Integer(allow_none=True)
    resume_uploaded_at = fields.DateTime(allow_none=True)
