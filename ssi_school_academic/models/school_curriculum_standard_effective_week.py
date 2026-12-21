# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolCurriculumStandardEffectiveWeek(models.Model):
    """Represents the effective weeks of one grade in a standard.

    A row states how many effective weeks one grade has in an academic
    year, for a curriculum standard. The weekly hours of the standard
    lines of that grade are computed with it instead of the effective
    weeks of the standard header. A grade can be listed only once per
    standard, and the weeks must be at least 1.
    """

    _name = "school_curriculum_standard_effective_week"
    _description = "School Curriculum Standard Effective Week"
    _order = "standard_id, grade_id, id"

    standard_id = fields.Many2one(
        string="Standard",
        comodel_name="school_curriculum_standard",
        required=True,
        ondelete="cascade",
        help="Curriculum standard this row belongs to.",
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
        help="Number of effective weeks of the grade in one academic "
        "year. It must be at least 1.",
    )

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
Document: School Curriculum Standard Effective Week
Context: Save effective weeks of a grade
Database ID: %s
Problem: Effective weeks must be at least 1.
Solution: Enter a value of 1 or more
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("standard_id", "grade_id")
    def _check_unique_grade(self):
        """Check that a grade is listed once per standard.

        :raises ValidationError: when another row of the same
            standard has the same grade.
        """
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("standard_id", "=", record.standard_id.id),
                ("grade_id", "=", record.grade_id.id),
            ]
            if self.search_count(domain):
                error_message = (
                    _(
                        """
Document: School Curriculum Standard Effective Week
Context: Save effective weeks of a grade
Database ID: %s
Problem: The grade is already listed in the standard.
Solution: Remove the duplicate row
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)
