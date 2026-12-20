from datetime import date, datetime

from marshmallow import RAISE, Schema, ValidationError, fields, pre_load, validates_schema
from marshmallow.validate import Length, OneOf, Range


def _clean_list(value):
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValidationError("Must be a list.")
    return [item.strip() for item in value if isinstance(item, str) and item.strip()]


class JobSchema(Schema):
    class Meta:
        unknown = RAISE

    company_name = fields.String(required=True, validate=Length(min=1, max=200))
    job_title = fields.String(required=True, validate=Length(min=1, max=200))
    vacancies = fields.Integer(required=True, validate=Range(min=1))
    job_location = fields.String(required=True, validate=Length(min=1, max=200))
    salary_package = fields.String(load_default=None, allow_none=True, validate=Length(max=100))
    job_description = fields.String(required=True, validate=Length(min=1, max=10000))
    job_responsibilities = fields.String(load_default=None, allow_none=True, validate=Length(max=10000))
    required_education = fields.List(fields.String(validate=Length(min=1, max=100)), required=True)
    eligible_branches = fields.List(fields.String(validate=Length(min=1, max=100)), load_default=list)
    minimum_cgpa = fields.Float(load_default=None, allow_none=True, validate=Range(min=0, max=10))
    minimum_percentage = fields.Float(load_default=None, allow_none=True, validate=Range(min=0, max=100))
    must_have_skills = fields.List(fields.String(validate=Length(min=1, max=100)), load_default=list)
    good_to_have_skills = fields.List(fields.String(validate=Length(min=1, max=100)), load_default=list)
    industry = fields.String(load_default=None, allow_none=True, validate=Length(max=120))
    department = fields.String(load_default=None, allow_none=True, validate=Length(max=120))
    job_role = fields.String(load_default=None, allow_none=True, validate=Length(max=120))
    employment_type = fields.String(load_default="Full Time", validate=Length(min=1, max=50))
    experience_required = fields.Boolean(load_default=False)
    application_deadline = fields.DateTime(required=True)
    status = fields.String(load_default="active", validate=OneOf(("active", "inactive")))

    @pre_load
    def normalize(self, data, **kwargs):
        if not isinstance(data, dict):
            return data
        normalized = dict(data)
        for key, value in normalized.items():
            if isinstance(value, str):
                normalized[key] = value.strip()
            elif key in {
                "required_education",
                "eligible_branches",
                "must_have_skills",
                "good_to_have_skills",
            }:
                normalized[key] = _clean_list(value)
        return normalized

    @validates_schema
    def validate_scores(self, data, **kwargs):
        if data.get("minimum_cgpa") is None and data.get("minimum_percentage") is None:
            raise ValidationError(
                "Provide minimum CGPA or minimum percentage.",
                field_name="minimum_cgpa",
            )
        deadline = data["application_deadline"]
        if deadline.tzinfo is not None:
            deadline = deadline.astimezone().replace(tzinfo=None)
        if deadline <= datetime.now():
            raise ValidationError(
                "Application deadline must be in the future.",
                field_name="application_deadline",
            )


class JobStatusSchema(Schema):
    status = fields.String(required=True, validate=OneOf(("active", "inactive")))


class ManualEligibilitySchema(Schema):
    manual_status = fields.String(required=True, validate=OneOf(("approved", "rejected")))
    manual_reason = fields.String(required=True, validate=Length(min=1, max=2000))


class JobApplicationSchema(Schema):
    class Meta:
        unknown = RAISE

    candidate_type = fields.String(required=True, validate=OneOf(("fresher", "experienced")))
    willing_to_relocate = fields.Boolean(required=True)
    worked_technologies = fields.List(fields.String(validate=Length(min=1, max=100)), required=True)
    work_experience_details = fields.String(load_default=None, allow_none=True, validate=Length(max=5000))
    additional_information = fields.String(load_default=None, allow_none=True, validate=Length(max=5000))

    @pre_load
    def normalize(self, data, **kwargs):
        if not isinstance(data, dict):
            return data
        normalized = dict(data)
        if isinstance(normalized.get("worked_technologies"), list):
            normalized["worked_technologies"] = _clean_list(normalized["worked_technologies"])
        for key in ("work_experience_details", "additional_information"):
            if isinstance(normalized.get(key), str):
                normalized[key] = normalized[key].strip() or None
        return normalized

    @validates_schema
    def validate_experience(self, data, **kwargs):
        if data["candidate_type"] == "experienced" and not data.get("work_experience_details"):
            raise ValidationError(
                "Work experience details are required for experienced candidates.",
                field_name="work_experience_details",
            )
