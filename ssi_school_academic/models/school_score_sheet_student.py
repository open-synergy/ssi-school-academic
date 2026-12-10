# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolScoreSheetStudent(models.Model):
    """Represents the row of one student on a score sheet.

    A score sheet has one student row per enrollment of the class, for
    every subject. The row holds what is not a numeric score: the
    activity photos with a caption each, and, for a subject that is
    entered directly, the predicate and the description of the student.
    The photos are attachments bound to the row, so the teacher who owns
    the sheet can add them without reading other attachments. The
    Compute Scores action of the report card copies the row to the
    report card line of the student.
    """

    _name = "school_score_sheet_student"
    _description = "School Score Sheet Student"
    _order = "student_id, id"

    sheet_id = fields.Many2one(
        string="Score Sheet",
        comodel_name="school_score_sheet",
        required=True,
        ondelete="cascade",
        help="Score sheet this row belongs to.",
    )
    enrollment_id = fields.Many2one(
        string="Enrollment",
        comodel_name="school_enrollment",
        required=True,
        ondelete="restrict",
        help="Enrollment of the student of this row. A sheet has one "
        "row per enrollment.",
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
    is_direct_input = fields.Boolean(
        string="Direct Input",
        related="sheet_id.is_direct_input",
        readonly=True,
        help="Ticked when the subject of the sheet is entered directly: "
        "the predicate and the description are chosen here instead of "
        "computed from scores.",
    )
    allowed_predicate_line_ids = fields.Many2many(
        string="Allowed Predicates",
        comodel_name="school_score_predicate_line",
        compute="_compute_allowed_predicate_line_ids",
        compute_sudo=True,
        help="Predicates the teacher can choose: the predicates a "
        "description template of the subject can use.",
    )
    predicate_line_id = fields.Many2one(
        string="Predicate",
        comodel_name="school_score_predicate_line",
        domain="[('id', 'in', allowed_predicate_line_ids)]",
        ondelete="restrict",
        help="Predicate of the student, chosen by the teacher. It is "
        "only used by a subject that is entered directly, and it is "
        "copied to the report card when the scores are computed.",
    )
    description = fields.Text(
        string="Description",
        help="Description of the student. Choosing a predicate proposes "
        "the text of the description template of the subject; the text "
        "can still be edited by hand. It is only used by a subject "
        "that is entered directly.",
    )
    photo_attachment_ids = fields.One2many(
        string="Activity Photos",
        comodel_name="ir.attachment",
        inverse_name="res_id",
        domain=[("res_model", "=", "school_score_sheet_student")],
        context={"default_res_model": "school_score_sheet_student"},
        help="Activity photos of the student. The caption of a photo "
        "is the description of its attachment. The number of photos "
        "is limited by the activity photo slots of the sheet.",
    )
    photo_count = fields.Integer(
        string="Photos",
        compute="_compute_photo_count",
        help="Number of activity photos of the row.",
    )

    @api.depends("sheet_id.subject_id.allowed_description_predicate_line_ids")
    def _compute_allowed_predicate_line_ids(self):
        """Compute the predicates the teacher can choose from.

        Takes the predicates of the subject of the sheet, which are the
        lines of its predicate table, or of the active tables of its
        grades when it has none.
        """
        for record in self:
            subject = record.sheet_id.subject_id
            record.allowed_predicate_line_ids = (
                subject.allowed_description_predicate_line_ids
            )

    @api.depends("photo_attachment_ids")
    def _compute_photo_count(self):
        """Compute the number of activity photos of the row."""
        for record in self:
            record.photo_count = len(record.photo_attachment_ids)

    @api.constrains("sheet_id", "enrollment_id")
    def _check_unique_enrollment(self):
        """Check that an enrollment has one row per sheet.

        :raises ValidationError: when another row of the same sheet has
            the same enrollment.
        """
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("sheet_id", "=", record.sheet_id.id),
                ("enrollment_id", "=", record.enrollment_id.id),
            ]
            if self.search_count(domain):
                error_message = (
                    _(
                        """
Context: Save score sheet student
Database ID: %s
Problem: An enrollment may only appear once per score sheet.
Solution: Remove the duplicate student row
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("photo_attachment_ids")
    def _check_photo_slot_count(self):
        """Reject more photos than the activity photo slots of the sheet.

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
        """Tell whether the photos fit in the slots of the sheet.

        Extension point: override to change the limit without touching
        the error message.

        :return: True when the number of photos is not above the
            activity photo slots of the sheet; never raises.
        :rtype: bool
        """
        self.ensure_one()
        return len(self.photo_attachment_ids) <= self.sheet_id.photo_slot_count

    def _get_template_description(self):
        """Return the description template text of the chosen predicate.

        The literal ``{nickname}`` is replaced by the nickname of the
        student, or by the name of the student when there is no
        nickname.

        :return: the description, or an empty string when the subject
            has no template for the predicate.
        :rtype: str
        """
        self.ensure_one()
        scoped = self.sudo()
        template = scoped.sheet_id.subject_id.description_template_ids.filtered(
            lambda t: t.predicate_line_id == scoped.predicate_line_id
        )[:1]
        if not template:
            return ""
        student = scoped.student_id
        nickname = student.contact_id.nickname or student.name or ""
        return (template.description or "").replace("{nickname}", nickname)

    @api.onchange("predicate_line_id")
    def onchange_description(self):
        """Fill the description from the template of the predicate.

        Only a subject that has a template for the chosen predicate is
        filled; the text can still be edited by hand.
        """
        for record in self:
            text = record._get_template_description()
            if text:
                record.description = text
