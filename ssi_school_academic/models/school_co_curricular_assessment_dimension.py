# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolCoCurricularAssessmentDimension(models.Model):
    """Represents one graded dimension of a co-curricular assessment.

    A line holds a dimension and the description the homeroom teacher
    writes for it. The description is the text that completes the
    sentence of the report card, for example the skill the students
    showed in the module. The lines can only be changed while the
    assessment is in draft.
    """

    _name = "school_co_curricular_assessment_dimension"
    _description = "School Co-Curricular Assessment Dimension"
    _order = "assessment_id, sequence, id"

    assessment_id = fields.Many2one(
        string="# Assessment",
        comodel_name="school_co_curricular_assessment",
        required=True,
        ondelete="cascade",
        help="Assessment this line belongs to.",
    )
    dimension_id = fields.Many2one(
        string="Dimension",
        comodel_name="school_co_curricular_dimension",
        required=True,
        ondelete="restrict",
        help="Dimension that is graded.",
    )
    sequence = fields.Integer(
        string="Sequence",
        related="dimension_id.sequence",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Order of the selected Dimension.",
    )
    description = fields.Text(
        string="Description",
        help="What the students did in the dimension. It completes the "
        "sentence written on the report card.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Create lines and refuse them on an assessment not in draft.

        :param list vals_list: values of the lines to create.
        :return: the new lines.
        :rtype: recordset of ``school_co_curricular_assessment_dimension``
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
        if any(field in vals for field in ["assessment_id", "dimension_id"]):
            self._check_draft_assessment()
        if "description" in vals:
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

    @api.constrains("assessment_id", "dimension_id")
    def _check_unique_dimension(self):
        """Check that a dimension is listed once per assessment.

        :raises ValidationError: when another line of the same
            assessment has the same dimension.
        """
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("assessment_id", "=", record.assessment_id.id),
                ("dimension_id", "=", record.dimension_id.id),
            ]
            if self.search_count(domain):
                error_message = (
                    _(
                        """
Document: School Co-Curricular Assessment Dimension
Context: Save assessment dimension
Database ID: %s
Problem: The dimension is already listed in this assessment.
Solution: Remove the duplicate line
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)
