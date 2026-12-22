# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolCurriculumCategoryRule(models.Model):
    """Represents the rule of one category and grade in a curriculum.

    A rule says how a student takes the subjects of a category in one
    grade of a curriculum. It is filled from the curriculum standard or
    added by the school itself, and it can only be changed while the
    curriculum is in draft. The number of subjects offered is counted
    from the curriculum lines, and a combined rule compares the hours of
    all its lines with the allocation.
    """

    _name = "school_curriculum_category_rule"
    _description = "School Curriculum Category Rule"
    _order = "curriculum_id, grade_id, category_id, id"
    _rec_name = "category_id"

    curriculum_id = fields.Many2one(
        string="Curriculum",
        comodel_name="school_curriculum",
        required=True,
        ondelete="cascade",
        help="Curriculum the rule belongs to.",
    )
    standard_rule_id = fields.Many2one(
        string="Standard Rule",
        comodel_name="school_curriculum_standard_category_rule",
        ondelete="set null",
        help="Rule of the curriculum standard the rule is copied from. "
        "Empty for a rule added by the school.",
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
    offered_count = fields.Integer(
        string="Offered",
        compute="_compute_offered_count",
        compute_sudo=True,
        store=True,
        help="Number of curriculum lines of the category in the grade.",
    )
    offered_status = fields.Selection(
        string="Offered Status",
        selection=[
            ("ok", "OK"),
            ("below_min_offered", "Below Minimum Offered"),
        ],
        compute="_compute_offered_status",
        compute_sudo=True,
        store=True,
        help="Below Minimum Offered when fewer subjects are offered than "
        "the minimum.",
    )
    combined_intracurricular_yearly_hours = fields.Integer(
        string="Combined Intracurricular Hours",
        compute="_compute_combined_intracurricular_yearly_hours",
        compute_sudo=True,
        store=True,
        help="Total intracurricular yearly hours of the lines of the "
        "category in the grade.",
    )
    combined_co_curricular_yearly_hours = fields.Integer(
        string="Combined Co-Curricular Hours",
        compute="_compute_combined_co_curricular_yearly_hours",
        compute_sudo=True,
        store=True,
        help="Total co-curricular yearly hours of the lines of the "
        "category in the grade.",
    )
    combined_status = fields.Selection(
        string="Combined Status",
        selection=[
            ("equal", "Equal"),
            ("within", "Within Limit"),
            ("lower", "Lower"),
            ("higher", "Higher"),
        ],
        compute="_compute_combined_status",
        compute_sudo=True,
        store=True,
        help="Total hours of a combined rule compared with its ranges. "
        "Empty for other rule types.",
    )

    @api.onchange("category_id")
    def onchange_rule_type(self):
        """Take the rule type of the category."""
        self.rule_type = self.category_id.default_rule_type or "none"

    @api.onchange("category_id")
    def onchange_selection_basis(self):
        """Take the selection basis of the category."""
        self.selection_basis = self.category_id.default_selection_basis

    def _get_lines(self):
        """Return the curriculum lines of the grade and category.

        :return: lines of the curriculum
        :rtype: recordset of ``school_curriculum_line``
        """
        self.ensure_one()
        return self.curriculum_id.line_ids.filtered(
            lambda r: r.grade_id == self.grade_id and r.category_id == self.category_id
        )

    @api.depends(
        "grade_id",
        "category_id",
        "curriculum_id.line_ids.grade_id",
        "curriculum_id.line_ids.category_id",
    )
    def _compute_offered_count(self):
        """Count the lines of the category that the curriculum offers."""
        for record in self:
            record.offered_count = len(record._get_lines())

    @api.depends("offered_count", "min_offered")
    def _compute_offered_status(self):
        """Compare the offered subjects with the minimum."""
        for record in self:
            result = "ok"
            if record.offered_count < record.min_offered:
                result = "below_min_offered"
            record.offered_status = result

    @api.depends(
        "grade_id",
        "category_id",
        "curriculum_id.line_ids.grade_id",
        "curriculum_id.line_ids.category_id",
        "curriculum_id.line_ids.intracurricular_yearly_hours",
    )
    def _compute_combined_intracurricular_yearly_hours(self):
        """Add up the intracurricular hours of the lines."""
        for record in self:
            record.combined_intracurricular_yearly_hours = sum(
                record._get_lines().mapped("intracurricular_yearly_hours")
            )

    @api.depends(
        "grade_id",
        "category_id",
        "curriculum_id.line_ids.grade_id",
        "curriculum_id.line_ids.category_id",
        "curriculum_id.line_ids.co_curricular_yearly_hours",
    )
    def _compute_combined_co_curricular_yearly_hours(self):
        """Add up the co-curricular hours of the lines."""
        for record in self:
            record.combined_co_curricular_yearly_hours = sum(
                record._get_lines().mapped("co_curricular_yearly_hours")
            )

    @api.model
    def _get_range_status(self, hours, hours_min, hours_max):
        """Compare hours with a range.

        :param int hours: total hours.
        :param int hours_min: lower bound of the range.
        :param int hours_max: upper bound of the range.
        :return: ``lower``, ``higher``, ``equal`` or ``within``.
        :rtype: str
        """
        if hours < hours_min:
            return "lower"
        if hours > hours_max:
            return "higher"
        if hours_min == hours_max:
            return "equal"
        return "within"

    @api.depends(
        "rule_type",
        "combined_intracurricular_yearly_hours",
        "combined_co_curricular_yearly_hours",
        "intracurricular_yearly_hours_min",
        "intracurricular_yearly_hours_max",
        "co_curricular_yearly_hours_min",
        "co_curricular_yearly_hours_max",
    )
    def _compute_combined_status(self):
        """Take the worst status of the two kinds of hours.

        ``lower`` or ``higher`` beats ``within``, which beats ``equal``.
        """
        for record in self:
            result = False
            if record.rule_type == "combined":
                statuses = [
                    record._get_range_status(
                        record.combined_intracurricular_yearly_hours,
                        record.intracurricular_yearly_hours_min,
                        record.intracurricular_yearly_hours_max,
                    ),
                    record._get_range_status(
                        record.combined_co_curricular_yearly_hours,
                        record.co_curricular_yearly_hours_min,
                        record.co_curricular_yearly_hours_max,
                    ),
                ]
                for status in ("lower", "higher", "within", "equal"):
                    if status in statuses:
                        result = status
                        break
            record.combined_status = result

    @api.model_create_multi
    def create(self, vals_list):
        """Create rules and refuse them on a curriculum not in draft.

        :param list vals_list: values of the rules to create.
        :return: the new rules.
        :rtype: recordset of ``school_curriculum_category_rule``
        :raises ValidationError: when the curriculum is not draft.
        """
        curriculum_ids = [
            vals["curriculum_id"] for vals in vals_list if vals.get("curriculum_id")
        ]
        curriculums = self.env["school_curriculum"].browse(curriculum_ids)
        for curriculum in curriculums.filtered(lambda r: r.state != "draft"):
            curriculum._raise_not_draft()
        return super().create(vals_list)

    def write(self, vals):
        """Write rules and refuse changes on a curriculum not in draft.

        :param dict vals: values to write.
        :return: True
        :rtype: bool
        :raises ValidationError: when the curriculum is not draft.
        """
        for record in self.filtered(lambda r: r.curriculum_id.state != "draft"):
            record.curriculum_id._raise_not_draft()
        return super().write(vals)

    def unlink(self):
        """Delete rules and refuse it on a curriculum not in draft.

        :return: True
        :rtype: bool
        :raises ValidationError: when the curriculum is not draft.
        """
        for record in self.filtered(lambda r: r.curriculum_id.state != "draft"):
            record.curriculum_id._raise_not_draft()
        return super().unlink()

    @api.constrains("curriculum_id", "grade_id", "category_id")
    def _check_unique_rule(self):
        """Check that a category has one rule per grade.

        :raises ValidationError: when the same curriculum already has a
            rule for the grade and category.
        """
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("curriculum_id", "=", record.curriculum_id.id),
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
        """Check the subjects of the curriculum lines of a religion rule.

        :raises ValidationError: see ``_check_religion_subjects``.
        """
        for record in self.filtered(
            lambda r: r.rule_type == "choice" and r.selection_basis == "religion"
        ):
            record._check_religion_subjects(record._get_lines().mapped("subject_id"))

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
                "Save curriculum category rule",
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
