# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolCurriculumStandard(models.Model):
    """Represents a national curriculum standard of yearly hours.

    A standard is master data. It lists, per subject and per grade, the
    intracurricular and co-curricular yearly hours (JP) a regulation
    prescribes. A curriculum can refer to one standard, copy its missing
    lines from it and compare its own yearly hours with it. A standard
    can span several education levels, since the level is read from the
    grade of each line. A new regulation is made as a new standard and
    the old one is archived.
    """

    _name = "school_curriculum_standard"
    _inherit = ["mixin.master_data"]
    _description = "School Curriculum Standard"

    effective_weeks = fields.Integer(
        string="Effective Weeks",
        required=True,
        default=36,
        help="Number of effective weeks the standard assumes in one "
        "academic year. It turns the yearly hours of the lines into "
        "weekly hours for every grade that is not listed in the "
        "effective weeks per grade. It must be at least 1.",
    )
    regulation = fields.Char(
        string="Regulation",
        help="Reference of the regulation the standard is based on.",
    )
    line_ids = fields.One2many(
        string="Lines",
        comodel_name="school_curriculum_standard_line",
        inverse_name="standard_id",
        copy=True,
        help="Yearly hours per subject and grade prescribed by the " "standard.",
    )

    effective_week_ids = fields.One2many(
        string="Effective Weeks per Grade",
        comodel_name="school_curriculum_standard_effective_week",
        inverse_name="standard_id",
        copy=True,
        help="Effective weeks of single grades. A grade listed here "
        "uses its own weeks to compute the weekly hours of its lines.",
    )

    category_rule_ids = fields.One2many(
        string="Category Rules",
        comodel_name="school_curriculum_standard_category_rule",
        inverse_name="standard_id",
        copy=True,
        help="How students take the subjects of a category per grade.",
    )

    def _get_effective_weeks(self, grade, kind="total"):
        """Get the effective weeks that apply to a grade.

        :param grade: the grade of the line.
        :param str kind: ``total`` or ``intracurricular``; the latter
            returns the intracurricular weeks of the grade when they are
            above 0.
        :return: the weeks listed for the grade, or the effective weeks
            of the standard when the grade is not listed. It is 0 when
            there is no standard, for example on a line that is not yet
            linked to one.
        :rtype: int
        """
        if not self:
            return 0
        self.ensure_one()
        for week in self.effective_week_ids:
            if week.grade_id == grade:
                if kind == "intracurricular":
                    return week.intracurricular_effective_weeks or week.effective_weeks
                return week.effective_weeks
        return self.effective_weeks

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
Document: School Curriculum Standard
Context: Save curriculum standard
Database ID: %s
Problem: Effective weeks must be at least 1.
Solution: Enter a value of 1 or more
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)
