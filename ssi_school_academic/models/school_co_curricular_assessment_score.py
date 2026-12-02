# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolCoCurricularAssessmentScore(models.Model):
    """Represents the predicate of one student in one dimension.

    A line holds an enrollment of the homeroom, a dimension and the
    predicate the student gets in it. The predicate can stay empty for
    a student who is not graded in the dimension. The lines can only
    be changed while the assessment is in draft.
    """

    _name = "school_co_curricular_assessment_score"
    _description = "School Co-Curricular Assessment Score"
    _order = "assessment_id, enrollment_id, dimension_id, id"

    assessment_id = fields.Many2one(
        string="# Assessment",
        comodel_name="school_co_curricular_assessment",
        required=True,
        ondelete="cascade",
        help="Assessment this line belongs to.",
    )
    enrollment_id = fields.Many2one(
        string="Enrollment",
        comodel_name="school_enrollment",
        required=True,
        ondelete="restrict",
        help="Enrollment of the student that is graded.",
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
    student_code_name = fields.Char(
        string="Student Code - Name",
        compute="_compute_student_code_name",
        store=False,
        compute_sudo=True,
        help="Code and name of the student, used as the row label of "
        "the scores matrix.",
    )
    dimension_id = fields.Many2one(
        string="Dimension",
        comodel_name="school_co_curricular_dimension",
        required=True,
        ondelete="restrict",
        help="Dimension the student is graded in.",
    )
    predicate = fields.Selection(
        string="Predicate",
        selection=[
            ("very_good", "Very Good"),
            ("good", "Good"),
            ("fair", "Fair"),
            ("poor", "Poor"),
        ],
        help="Grade of the student in the dimension. Empty means the "
        "student is not graded in it.",
    )

    @api.depends("student_id", "student_id.code", "student_id.name")
    def _compute_student_code_name(self):
        """Compute the row label of the scores matrix.

        The label is the student code, an en dash and the student
        name. A line without student has no label.
        """
        for record in self:
            result = False
            if record.student_id:
                result = "%s – %s" % (
                    record.student_id.code,
                    record.student_id.name,
                )
            record.student_code_name = result

    @api.model_create_multi
    def create(self, vals_list):
        """Create lines and refuse them on an assessment not in draft.

        :param list vals_list: values of the lines to create.
        :return: the new lines.
        :rtype: recordset of ``school_co_curricular_assessment_score``
        :raises ValidationError: when a line is added to an assessment
            that is not draft.
        """
        ids = [v["assessment_id"] for v in vals_list if v.get("assessment_id")]
        assessments = self.env["school_co_curricular_assessment"].browse(ids)
        for assessment in assessments.filtered(lambda r: r.state != "draft"):
            assessment._raise_not_draft()
        return super().create(vals_list)

    def write(self, vals):
        """Write lines and refuse changes on an assessment not draft.

        :param dict vals: values to write.
        :return: True
        :rtype: bool
        :raises ValidationError: when a field is written on a line of
            an assessment that is not draft.
        """
        fields_ = ["assessment_id", "enrollment_id", "dimension_id", "predicate"]
        if any(field in vals for field in fields_):
            self._check_draft_assessment()
        return super().write(vals)

    def unlink(self):
        """Delete lines and refuse it on an assessment not in draft.

        :return: True
        :rtype: bool
        :raises ValidationError: when a line of an assessment that is
            not draft is deleted.
        """
        self._check_draft_assessment()
        return super().unlink()

    def _check_draft_assessment(self):
        """Refuse a change on lines of an assessment not in draft.

        :raises ValidationError: when an assessment is not draft.
        """
        for record in self.filtered(lambda r: r.assessment_id.state != "draft"):
            record.assessment_id._raise_not_draft()

    @api.constrains("assessment_id", "enrollment_id", "dimension_id")
    def _check_unique_score(self):
        """Check that a student is graded once per dimension.

        :raises ValidationError: when another line of the same
            assessment has the same enrollment and dimension.
        """
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("assessment_id", "=", record.assessment_id.id),
                ("enrollment_id", "=", record.enrollment_id.id),
                ("dimension_id", "=", record.dimension_id.id),
            ]
            if self.search_count(domain):
                error_message = (
                    _(
                        """
Document: School Co-Curricular Assessment Score
Context: Save assessment score
Database ID: %s
Problem: The student is already graded in this dimension.
Solution: Remove the duplicate line
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)
