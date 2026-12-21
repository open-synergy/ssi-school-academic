# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolCurriculumEffectiveWeek(models.Model):
    """Represents the effective weeks of one grade in a curriculum.

    A row states how many effective weeks one grade has in the academic
    year of a school curriculum. The weekly hours of the curriculum
    lines of that grade are computed with it instead of the effective
    weeks of the curriculum header. A grade can be listed only once per
    curriculum, and the weeks must be at least 1. The rows can only be
    changed while the curriculum is in draft.
    """

    _name = "school_curriculum_effective_week"
    _description = "School Curriculum Effective Week"
    _order = "curriculum_id, grade_id, id"

    curriculum_id = fields.Many2one(
        string="Curriculum",
        comodel_name="school_curriculum",
        required=True,
        ondelete="cascade",
        help="Curriculum this row belongs to.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        required=True,
        ondelete="restrict",
        help="Grade the effective weeks apply to.",
    )
    effective_weeks = fields.Integer(
        string="Effective Weeks",
        required=True,
        default=36,
        help="Number of effective weeks of the grade in the academic "
        "year. It must be at least 1.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Create rows and refuse them on a curriculum not in draft.

        :param list vals_list: values of the rows to create.
        :return: the new rows.
        :rtype: recordset of ``school_curriculum_effective_week``
        :raises ValidationError: when a row is added to a curriculum
            that is not draft.
        """
        curriculum_ids = [
            vals["curriculum_id"] for vals in vals_list if vals.get("curriculum_id")
        ]
        curriculums = self.env["school_curriculum"].browse(curriculum_ids)
        for curriculum in curriculums.filtered(lambda r: r.state != "draft"):
            curriculum._raise_not_draft()
        return super().create(vals_list)

    def write(self, vals):
        """Write rows and refuse changes on a curriculum not in draft.

        :param dict vals: values to write.
        :return: True
        :rtype: bool
        :raises ValidationError: when an editable field is written on
            a row of a curriculum that is not draft.
        """
        editable = ["curriculum_id", "grade_id", "effective_weeks"]
        if any(field in vals for field in editable):
            for record in self.filtered(lambda r: r.curriculum_id.state != "draft"):
                record.curriculum_id._raise_not_draft()
        return super().write(vals)

    def unlink(self):
        """Delete rows and refuse it on a curriculum not in draft.

        :return: True
        :rtype: bool
        :raises ValidationError: when a row of a curriculum that is
            not draft is deleted.
        """
        for record in self.filtered(lambda r: r.curriculum_id.state != "draft"):
            record.curriculum_id._raise_not_draft()
        return super().unlink()

    @api.constrains("effective_weeks")
    def _check_effective_weeks(self):
        """Check that the effective weeks are at least 1.

        :raises ValidationError: when the effective weeks is less
            than 1.
        """
        for record in self:
            if record.effective_weeks < 1:
                error_message = (
                    _(
                        """
Document: School Curriculum Effective Week
Context: Save effective weeks of a grade
Database ID: %s
Problem: Effective weeks must be at least 1.
Solution: Enter a value of 1 or more
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("curriculum_id", "grade_id")
    def _check_unique_grade(self):
        """Check that a grade is listed once per curriculum.

        :raises ValidationError: when another row of the same
            curriculum has the same grade.
        """
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("curriculum_id", "=", record.curriculum_id.id),
                ("grade_id", "=", record.grade_id.id),
            ]
            if self.search_count(domain):
                error_message = (
                    _(
                        """
Document: School Curriculum Effective Week
Context: Save effective weeks of a grade
Database ID: %s
Problem: The grade is already listed in the curriculum.
Solution: Remove the duplicate row
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)
