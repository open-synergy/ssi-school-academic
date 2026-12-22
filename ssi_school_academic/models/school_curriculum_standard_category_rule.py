# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolCurriculumStandardCategoryRule(models.Model):
    """Represents the rule of one category and grade in a standard.

    A rule says how a student takes the subjects of a category in one
    grade: all of them, some of them or all of them as one combined
    allocation, with the hour ranges the standard allows. A category has
    at most one rule per grade in a standard. A religion based rule
    needs every subject of the category to carry its own religion.
    """

    _name = "school_curriculum_standard_category_rule"
    _description = "School Curriculum Standard Category Rule"
    _order = "standard_id, grade_id, category_id, id"
    _rec_name = "category_id"

    standard_id = fields.Many2one(
        string="Standard",
        comodel_name="school_curriculum_standard",
        required=True,
        ondelete="cascade",
        help="Curriculum standard the rule belongs to.",
    )

    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        required=True,
        ondelete="restrict",
        help="Grade the rule applies to.",
    )
    category_id = fields.Many2one(
        string="Category",
        comodel_name="school_subject_category",
        required=True,
        ondelete="restrict",
        help="Category of the subjects the rule applies to.",
    )
    rule_type = fields.Selection(
        string="Rule Type",
        selection=[
            ("none", "None"),
            ("choice", "Choice"),
            ("combined", "Combined"),
        ],
        required=True,
        default="none",
        help="None: every line is taken. Choice: a student takes some of "
        "the lines. Combined: every line is taken and the hours are one "
        "combined allocation.",
    )
    selection_basis = fields.Selection(
        string="Selection Basis",
        selection=[
            ("religion", "Religion"),
            ("student", "Student"),
            ("school", "School"),
            ("individual", "Individual"),
        ],
        help="Who decides which subject a student takes in a choice rule.",
    )
    min_offered = fields.Integer(
        string="Minimum Offered",
        help="Fewest subjects of the category the school has to offer.",
    )
    min_select = fields.Integer(
        string="Minimum Selected",
        help="Fewest subjects of the category a student takes.",
    )
    max_select = fields.Integer(
        string="Maximum Selected",
        help="Most subjects of the category a student takes.",
    )
    intracurricular_yearly_hours_min = fields.Integer(
        string="Intracurricular Hours Min",
        help="Fewest intracurricular yearly hours of the category.",
    )
    intracurricular_yearly_hours_max = fields.Integer(
        string="Intracurricular Hours Max",
        help="Most intracurricular yearly hours of the category.",
    )
    co_curricular_yearly_hours_min = fields.Integer(
        string="Co-Curricular Hours Min",
        help="Fewest co-curricular yearly hours of the category.",
    )
    co_curricular_yearly_hours_max = fields.Integer(
        string="Co-Curricular Hours Max",
        help="Most co-curricular yearly hours of the category.",
    )
    counts_in_total = fields.Boolean(
        string="Counts in Total",
        default=True,
        help="When unchecked, the hours of the category are left out of "
        "the grade totals of the curriculum and of the standard.",
    )
    change_until_grade_id = fields.Many2one(
        string="Change Allowed Until Grade",
        comodel_name="school_grade",
        ondelete="restrict",
        help="Last grade in which the choice of a student can still be "
        "changed. Empty means no limit.",
    )
    group_capacity = fields.Integer(
        string="Group Capacity",
        help="Default number of students of a subject class group. 0 "
        "means no limit.",
    )

    @api.onchange("category_id")
    def onchange_rule_type(self):
        """Take the rule type of the category."""
        self.rule_type = self.category_id.default_rule_type or "none"

    @api.onchange("category_id")
    def onchange_selection_basis(self):
        """Take the selection basis of the category."""
        self.selection_basis = self.category_id.default_selection_basis

    @api.constrains("standard_id", "grade_id", "category_id")
    def _check_unique_rule(self):
        """Check that a category has one rule per grade.

        :raises ValidationError: when the same standard already has a rule
            for the grade and category.
        """
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("standard_id", "=", record.standard_id.id),
                ("grade_id", "=", record.grade_id.id),
                ("category_id", "=", record.category_id.id),
            ]
            if self.search_count(domain):
                record._raise_rule_error(
                    _("The category already has a rule for this grade."),
                    _("Remove the duplicate rule"),
                )

    @api.constrains("selection_basis", "rule_type", "grade_id", "category_id")
    def _check_religion_basis(self):
        """Check the subjects of the standard lines of a religion rule.

        :raises ValidationError: see ``_check_religion_subjects``.
        """
        for record in self.filtered(
            lambda r: r.rule_type == "choice" and r.selection_basis == "religion"
        ):
            lines = record.standard_id.line_ids.filtered(
                lambda line, rule=record: line.grade_id == rule.grade_id
                and line.category_id == rule.category_id
            )
            record._check_religion_subjects(lines.mapped("subject_id"))

    @api.constrains("min_select", "max_select")
    def _check_selection_range(self):
        """Check the number of subjects a student can take.

        :raises ValidationError: when the minimum is below 0 or above the
            maximum.
        """
        for record in self:
            if record.min_select < 0 or record.min_select > record.max_select:
                record._raise_rule_error(
                    _("Minimum selected must be between 0 and maximum selected."),
                    _("Correct the number of subjects"),
                )

    @api.constrains(
        "intracurricular_yearly_hours_min",
        "intracurricular_yearly_hours_max",
        "co_curricular_yearly_hours_min",
        "co_curricular_yearly_hours_max",
    )
    def _check_hours_range(self):
        """Check that the hour ranges are not reversed.

        :raises ValidationError: when a minimum is above its maximum.
        """
        for record in self:
            if (
                record.intracurricular_yearly_hours_min
                > record.intracurricular_yearly_hours_max
                or record.co_curricular_yearly_hours_min
                > record.co_curricular_yearly_hours_max
            ):
                record._raise_rule_error(
                    _("Minimum hours cannot be above maximum hours."),
                    _("Correct the hour ranges"),
                )

    def _raise_rule_error(self, problem, solution):
        """Raise the error of an invalid category rule.

        :param str problem: translated sentence saying what is wrong.
        :param str solution: translated sentence saying how to fix it.
        :raises ValidationError: always.
        """
        self.ensure_one()
        error_message = (
            _(
                """
Document: %s
Context: %s
Database ID: %s
Problem: %s
Solution: %s
"""
            )
            % (
                self._description,
                "Save curriculum standard category rule",
                self.id,
                problem,
                solution,
            )
        )
        raise ValidationError(error_message)

    def _check_religion_subjects(self, subjects):
        """Check the subjects of a religion based rule.

        :param subjects: subjects of the lines of the category and grade.
        :type subjects: recordset of ``school_subject``
        :raises ValidationError: when a subject has no religion or two
            subjects have the same religion.
        """
        self.ensure_one()
        religions = [subject.religion_id.id for subject in subjects]
        if not all(religions) or len(religions) != len(set(religions)):
            self._raise_rule_error(
                _(
                    "Every subject of a religion based category needs a "
                    "religion, and each religion only once."
                ),
                _("Set the religion of the subjects"),
            )
