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


class ProfileUpdateSchema(Schema):
    class Meta:
        unknown = RAISE

    first_name = fields.String(required=True, validate=Length(min=1, max=100))
    last_name = fields.String(required=True, validate=Length(min=1, max=100))
    date_of_birth = fields.Date(required=True)
    location = fields.String(required=True, validate=Length(min=1, max=160))
    contact_number = fields.String(required=True, validate=Length(min=7, max=32))
    experience_type = fields.String(required=True, validate=Length(min=1, max=80))
    technical_skills = fields.List(fields.String(validate=Length(min=1, max=100)), required=True)
    soft_skills = fields.List(fields.String(validate=Length(min=1, max=100)), required=True)
    hobbies = fields.List(fields.String(validate=Length(min=1, max=100)), required=True)
    interests = fields.List(fields.String(validate=Length(min=1, max=100)), required=True)
    preferred_job_positions = fields.List(fields.String(validate=Length(min=1, max=100)), required=True)
    preferred_job_locations = fields.List(fields.String(validate=Length(min=1, max=160)), required=True)

    @pre_load
    def normalize(self, data, **kwargs):
        if not isinstance(data, dict):
            return data
        normalized = dict(data)
        for key, value in normalized.items():
            if isinstance(value, str):
                normalized[key] = value.strip()
            elif isinstance(value, list) and key in LIST_FIELDS:
                normalized[key] = [
                    item.strip() for item in value if isinstance(item, str) and item.strip()
                ]
        return normalized

    @validates_schema
    def validate_date(self, data, **kwargs):
        if data["date_of_birth"] >= date.today():
            raise ValidationError("Date of birth must be in the past.", field_name="date_of_birth")


class SkillAndPreferenceSchema(Schema):
    class Meta:
        unknown = RAISE

    technical_skills = fields.List(fields.String(validate=Length(min=1, max=100)), load_default=list)
    soft_skills = fields.List(fields.String(validate=Length(min=1, max=100)), load_default=list)
    hobbies = fields.List(fields.String(validate=Length(min=1, max=100)), load_default=list)
    interests = fields.List(fields.String(validate=Length(min=1, max=100)), load_default=list)
    preferred_job_positions = fields.List(fields.String(validate=Length(min=1, max=100)), load_default=list)
    preferred_job_locations = fields.List(fields.String(validate=Length(min=1, max=160)), load_default=list)

    @pre_load
    def normalize(self, data, **kwargs):
        if not isinstance(data, dict):
            return data
        normalized = dict(data)
        for key, value in normalized.items():
            if isinstance(value, list):
                normalized[key] = [
                    item.strip() for item in value if isinstance(item, str) and item.strip()
                ]
        return normalized


class EducationSchema(Schema):
    class Meta:
        unknown = RAISE

    category = fields.String(required=True, validate=OneOf(EDUCATION_CATEGORIES))
    institution = fields.String(required=True, validate=Length(min=1, max=200))
    board_university = fields.String(required=True, validate=Length(min=1, max=200))
    passing_year = fields.Integer(required=True, validate=Range(min=1900, max=date.today().year + 10))
    percentage = fields.Float(load_default=None, allow_none=True, validate=Range(min=0, max=100))
    cgpa = fields.Float(load_default=None, allow_none=True, validate=Range(min=0, max=10))
    qualification_details = fields.String(load_default=None, allow_none=True, validate=Length(max=2000))

    @pre_load
    def normalize(self, data, **kwargs):
        if not isinstance(data, dict):
            return data
        return {
            key: value.strip() if isinstance(value, str) else value
            for key, value in data.items()
        }

    @validates_schema
    def require_score(self, data, **kwargs):
        if data.get("percentage") is None and data.get("cgpa") is None:
            raise ValidationError("Provide either percentage or CGPA.", field_name="percentage")
