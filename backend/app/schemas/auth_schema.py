from datetime import date

from marshmallow import RAISE, Schema, ValidationError, fields, pre_load, validates_schema
from marshmallow.validate import Length, OneOf, Range


EDUCATION_CATEGORIES = ("10th", "12th", "Graduation", "Post Graduation", "Other")
LIST_FIELDS = (
    "technical_skills",
    "soft_skills",
    "hobbies",
    "interests",
    "preferred_job_positions",
    "preferred_job_locations",
)


class EducationInputSchema(Schema):
    class Meta:
        unknown = RAISE

    category = fields.String(required=True, validate=OneOf(EDUCATION_CATEGORIES))
    institution = fields.String(required=True, validate=Length(min=1, max=200))
    board_university = fields.String(required=True, validate=Length(min=1, max=200))
    passing_year = fields.Integer(
        required=True,
        validate=Range(min=1900, max=date.today().year + 10),
    )
    percentage = fields.Float(load_default=None, allow_none=True, validate=Range(min=0, max=100))
    cgpa = fields.Float(load_default=None, allow_none=True, validate=Range(min=0, max=10))
    qualification_details = fields.String(
        load_default=None,
        allow_none=True,
        validate=Length(max=2000),
    )

    @validates_schema
    def require_score(self, data, **kwargs):
        if data.get("percentage") is None and data.get("cgpa") is None:
            raise ValidationError("Provide either percentage or CGPA.", field_name="percentage")

    @pre_load
    def strip_strings(self, data, **kwargs):
        if isinstance(data, dict):
            return {
                key: value.strip() if isinstance(value, str) else value
                for key, value in data.items()
            }
        return data


class StudentRegistrationSchema(Schema):
    class Meta:
        unknown = RAISE

    registration_number = fields.String(required=True, validate=Length(min=1, max=64))
    first_name = fields.String(required=True, validate=Length(min=1, max=100))
    last_name = fields.String(required=True, validate=Length(min=1, max=100))
    date_of_birth = fields.Date(required=True)
    location = fields.String(required=True, validate=Length(min=1, max=160))
    email = fields.Email(required=True, validate=Length(max=254))
    contact_number = fields.String(required=True, validate=Length(min=7, max=32))
    password = fields.String(required=True, validate=Length(min=12, max=72))
    education = fields.List(
        fields.Nested(EducationInputSchema),
        required=True,
        validate=Length(min=1, max=10),
    )
    experience_type = fields.String(required=True, validate=Length(min=1, max=80))
    technical_skills = fields.List(fields.String(validate=Length(min=1, max=100)), load_default=list)
    soft_skills = fields.List(fields.String(validate=Length(min=1, max=100)), load_default=list)
    hobbies = fields.List(fields.String(validate=Length(min=1, max=100)), load_default=list)
    interests = fields.List(fields.String(validate=Length(min=1, max=100)), load_default=list)
    preferred_job_positions = fields.List(fields.String(validate=Length(min=1, max=100)), load_default=list)
    preferred_job_locations = fields.List(fields.String(validate=Length(min=1, max=160)), load_default=list)

    @pre_load
    def normalize_strings(self, data, **kwargs):
        if not isinstance(data, dict):
            return data
        normalized = dict(data)
        for key, value in normalized.items():
            if isinstance(value, str):
                normalized[key] = value.strip()
            elif isinstance(value, list) and key in LIST_FIELDS:
                normalized[key] = [item.strip() if isinstance(item, str) else item for item in value]
        if isinstance(normalized.get("email"), str):
            normalized["email"] = normalized["email"].lower()
        if isinstance(normalized.get("registration_number"), str):
            normalized["registration_number"] = normalized["registration_number"].upper()
        return normalized

    @validates_schema
    def validate_registration(self, data, **kwargs):
        if data.get("date_of_birth") and data["date_of_birth"] >= date.today():
            raise ValidationError("Date of birth must be in the past.", field_name="date_of_birth")
        if len(data.get("password", "").encode("utf-8")) > 72:
            raise ValidationError(
                "Password must not exceed 72 UTF-8 bytes for bcrypt.",
                field_name="password",
            )


class LoginSchema(Schema):
    class Meta:
        unknown = RAISE

    email = fields.Email(required=True, validate=Length(max=254))
    password = fields.String(required=True, validate=Length(min=1, max=72))

    @pre_load
    def normalize_email(self, data, **kwargs):
        if isinstance(data, dict) and isinstance(data.get("email"), str):
            data = dict(data)
            data["email"] = data["email"].strip().lower()
        return data
