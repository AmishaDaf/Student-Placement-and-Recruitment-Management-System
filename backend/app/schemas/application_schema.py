from marshmallow import RAISE, Schema, fields, pre_load
from marshmallow.validate import Length, OneOf


APPLICATION_STATUSES = ("Pending", "Reviewing", "Selected", "Rejected")


class ApplicationStatusSchema(Schema):
    class Meta:
        unknown = RAISE

    status = fields.String(required=True, validate=OneOf(APPLICATION_STATUSES))
    remarks = fields.String(load_default=None, allow_none=True, validate=Length(max=5000))

    @pre_load
    def normalize(self, data, **kwargs):
        if not isinstance(data, dict):
            return data
        normalized = dict(data)
        if isinstance(normalized.get("remarks"), str):
            normalized["remarks"] = normalized["remarks"].strip() or None
        return normalized
