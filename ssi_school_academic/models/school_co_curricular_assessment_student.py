# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.osv import expression

from ..tools.display_name import join_name_parts, name_search_on_fields


class SchoolCoCurricularAssessmentStudent(models.Model):
    """Represents the row of one student on a co-curricular assessment.

    An assessment has one student row per open enrollment of the
    homeroom. The row holds the activity photos of the student, with a
    caption each. The photos are attachments bound to the row, so the
    person in charge of the assessment can add them without reading
    other attachments. When the report card line of the assessment is
    made, the photos of the row are copied to it. The row can only be
    changed while the assessment is in draft.
    """

    _name = "school_co_curricular_assessment_student"
    _description = "School Co-Curricular Assessment Student"
    _order = "assessment_id, student_id, id"

    assessment_id = fields.Many2one(
        string="# Assessment",
        comodel_name="school_co_curricular_assessment",
        required=True,
        ondelete="cascade",
        help="Assessment this row belongs to.",
    )
    enrollment_id = fields.Many2one(
        string="Enrollment",
        comodel_name="school_enrollment",
        required=True,
        ondelete="restrict",
        help="Enrollment of the student of this row. An assessment has "
        "one row per enrollment.",
    )
    student_id = fields.Many2one(
        string="Student",
        comodel_name="school_student",
        related="enrollment_id.student_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Student of the selected Enrollment.",
    )
    photo_attachment_ids = fields.One2many(
        string="Activity Photos",
        comodel_name="ir.attachment",
        inverse_name="res_id",
        domain=[("res_model", "=", "school_co_curricular_assessment_student")],
        context={"default_res_model": "school_co_curricular_assessment_student"},
        help="Activity photos of the student. The caption of a photo "
        "is the description of its attachment. The number of photos "
        "is limited by the activity photo slots of the assessment.",
    )
    photo_count = fields.Integer(
        string="Photos",
        compute="_compute_photo_count",
        help="Number of activity photos of the row.",
    )

    @api.depends("photo_attachment_ids")
    def _compute_photo_count(self):
        """Compute the number of activity photos of the row."""
        for record in self:
            record.photo_count = len(record.photo_attachment_ids)

    @api.model_create_multi
    def create(self, vals_list):
        """Create rows and refuse them on an assessment not in draft.

        :param list vals_list: values of the rows to create.
        :return: the new rows.
        :rtype: recordset of ``school_co_curricular_assessment_student``
        :raises ValidationError: when a row is added to an assessment
            that is not draft.
        """
        ids = [v["assessment_id"] for v in vals_list if v.get("assessment_id")]
        assessments = self.env["school_co_curricular_assessment"].browse(ids)
        for assessment in assessments.sudo().filtered(lambda r: r.state != "draft"):
            assessment._raise_not_draft()
        return super().create(vals_list)

    def write(self, vals):
        """Write the rows and refuse changes outside draft.

        :param dict vals: values to write.
        :return: True
        :rtype: bool
        :raises ValidationError: when a row of an assessment that is
            not draft is written.
        """
        for assessment in self.mapped("assessment_id").sudo():
            if assessment.state != "draft":
                assessment._raise_not_draft()
        return super().write(vals)

    def unlink(self):
        """Delete the rows and refuse it outside draft.

        :return: True
        :rtype: bool
        :raises ValidationError: when a row of an assessment that is
            not draft is deleted.
        """
        for assessment in self.mapped("assessment_id").sudo():
            if assessment.state != "draft":
                assessment._raise_not_draft()
        return super().unlink()

    @api.constrains("assessment_id", "enrollment_id")
    def _check_unique_enrollment(self):
        """Check that an enrollment has one row per assessment.

        :raises ValidationError: when another row of the same
            assessment has the same enrollment.
        """
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("assessment_id", "=", record.assessment_id.id),
                ("enrollment_id", "=", record.enrollment_id.id),
            ]
            if self.search_count(domain):
                error_message = (
                    _(
                        """
Context: Save co-curricular assessment student
Database ID: %s
Problem: An enrollment may only appear once per assessment.
Solution: Remove the duplicate student row
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("photo_attachment_ids")
    def _check_photo_slot_count(self):
        """Reject more photos than the activity photo slots.

        :raises ValidationError: when
            ``_check_photo_slot_count_condition`` returns False.
        """
        for record in self.sudo():
            if not record._check_photo_slot_count_condition():
                error_message = (
                    _(
                        """
Context: Save activity photos
Database ID: %s
Problem: The photos exceed the activity photo slots of the report card types.
Solution: Remove photos, or raise the activity photo slots of the type
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_photo_slot_count_condition(self):
        """Tell whether the photos fit in the slots of the assessment.

        Extension point: override to change the limit without touching
        the error message.

        :return: True when the number of photos is not above the
            activity photo slots of the assessment; never raises.
        :rtype: bool
        """
        self.ensure_one()
        return len(self.photo_attachment_ids) <= self.assessment_id.photo_slot_count

    def name_get(self):
        """Return the display name of each record.

        The name reads ``assessment - student``; an empty part is
        left out. The names are read with ``sudo()`` because the record
        may be shown to a user who cannot read the related records; only
        text leaves this method.

        :return: list of ``(id, name)`` tuples
        :rtype: list
        """
        result = []
        for record in self.sudo():
            name = join_name_parts(
                record.assessment_id.name or "/",
                record.student_id.name,
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search the records by the text of the fields that name them.

        A negative operator or an empty text falls back to the standard
        search.

        :param str name: text typed by the user
        :param list args: extra domain
        :param str operator: comparison operator
        :param int limit: maximum number of results
        :param int name_get_uid: user used to check the access rights
        :return: ids of the matching records
        """
        if not name or operator in expression.NEGATIVE_TERM_OPERATORS:
            return super()._name_search(
                name,
                args=args,
                operator=operator,
                limit=limit,
                name_get_uid=name_get_uid,
            )
        return name_search_on_fields(
            self,
            [
                "assessment_id.name",
                "student_id.name",
            ],
            name,
            args,
            operator,
            limit,
            name_get_uid,
        )
