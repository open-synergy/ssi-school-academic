# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.osv import expression

from ..tools.display_name import join_name_parts, name_search_on_fields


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
    intracurricular_effective_weeks = fields.Integer(
        string="Intracurricular Effective Weeks",
        default=0,
        help="Number of effective weeks of the grade for intracurricular "
        "hours, when they run fewer weeks than the grade. 0 means the same "
        "as the effective weeks.",
    )
    weekly_minutes_limit = fields.Integer(
        string="Weekly Minutes Limit",
        default=0,
        help="Lowest or highest number of minutes per week of the grade. 0 "
        "means no limit.",
    )
    weekly_minutes_limit_type = fields.Selection(
        string="Weekly Minutes Limit Type",
        selection=[
            ("exact", "Exact"),
            ("max", "Maximum"),
            ("min", "Minimum"),
        ],
        required=True,
        default="min",
        help="How the weekly minutes limit is read.",
    )

    @api.constrains("intracurricular_effective_weeks", "effective_weeks")
    def _check_intracurricular_effective_weeks(self):
        """Check the intracurricular weeks against the effective weeks.

        :raises ValidationError: when the intracurricular effective weeks
            is below 0 or above the effective weeks.
        """
        for record in self:
            weeks = record.intracurricular_effective_weeks
            if weeks < 0 or weeks > record.effective_weeks:
                error_message = (
                    _(
                        """
Document: School Curriculum Standard Effective Week
Context: Save effective weeks of a grade
Database ID: %s
Problem: Intracurricular effective weeks must be between 0 and the effective weeks.
Solution: Enter a value in that range
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("weekly_minutes_limit")
    def _check_weekly_minutes_limit(self):
        """Check that the weekly minutes limit is not negative.

        :raises ValidationError: when the limit is below 0.
        """
        for record in self:
            if record.weekly_minutes_limit < 0:
                error_message = (
                    _(
                        """
Document: School Curriculum Standard Effective Week
Context: Save effective weeks of a grade
Database ID: %s
Problem: Weekly minutes limit cannot be negative.
Solution: Enter a value of 0 or more
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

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

    def name_get(self):
        """Return the display name of each record.

        The name reads ``standard - grade``; an empty part is
        left out. The names are read with ``sudo()`` because the record
        may be shown to a user who cannot read the related records; only
        text leaves this method.

        :return: list of ``(id, name)`` tuples
        :rtype: list
        """
        result = []
        for record in self.sudo():
            name = join_name_parts(
                record.standard_id.name,
                record.grade_id.name,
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
                "standard_id.name",
                "grade_id.name",
            ],
            name,
            args,
            operator,
            limit,
            name_get_uid,
        )
