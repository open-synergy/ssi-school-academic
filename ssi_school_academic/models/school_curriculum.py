# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

from odoo.addons.ssi_decorator import ssi_decorator


class SchoolCurriculum(models.Model):
    """Represents the curriculum of one school for one academic year.

    A curriculum is a transaction document that lists, per subject and
    per grade, the yearly hours (JP) and the number of classes the
    school runs. The effective weeks of the header turn the yearly
    hours into whole weekly hours, unless a grade has its own effective
    weeks. It is made in draft, confirmed, approved and thereby opened,
    and finished when it is no longer in force. A school has at most
    one curriculum that is not cancelled per academic year, and at most
    one curriculum that is open at the same time. The header and the
    lines can only be changed while the
    curriculum is in draft.
    """

    _name = "school_curriculum"
    _inherit = [
        "mixin.transaction_cancel",
        "mixin.transaction_done",
        "mixin.transaction_open",
        "mixin.transaction_confirm",
    ]
    _description = "School Curriculum"
    _order = "school_id, effective_start desc, id desc"

    # Multiple approval attribute
    _approval_from_state = "draft"
    _approval_to_state = "open"
    _approval_state = "confirm"
    _after_approved_method = "action_open"

    # Attributes related to add element on view automatically
    _automatically_insert_view_element = True
    _automatically_insert_open_button = False
    _automatically_insert_open_policy_fields = False
    _automatically_insert_multiple_approval_page = True

    # Attributes related to add element on form view automatically
    _statusbar_visible_label = "draft,confirm,open,done"
    _policy_field_order = [
        "confirm_ok",
        "approve_ok",
        "reject_ok",
        "restart_approval_ok",
        "done_ok",
        "cancel_ok",
        "restart_ok",
        "manual_number_ok",
    ]
    _header_button_order = [
        "action_confirm",
        "action_approve_approval",
        "action_reject_approval",
        "action_done",
        "%(ssi_transaction_cancel_mixin.base_select_cancel_reason_action)d",
        "action_restart",
    ]

    # Attributes related to add element on search view automatically
    _state_filter_order = [
        "dom_draft",
        "dom_confirm",
        "dom_reject",
        "dom_open",
        "dom_done",
        "dom_cancel",
    ]

    # Sequence attribute
    _create_sequence_state = "open"

    # Fields that can only be written while the curriculum is draft.
    _draft_only_fields = [
        "title",
        "school_id",
        "academic_year_id",
        "grade_id",
        "effective_start",
        "effective_end",
        "effective_weeks",
        "standard_id",
        "line_ids",
        "effective_week_ids",
        "category_rule_ids",
    ]

    # Redeclare the state selection so that the translation entries of
    # the state values belong to this module. The values and labels are
    # identical with the mixins, only the module is recorded.
    state = fields.Selection(
        selection_add=[
            ("draft", "Draft"),
            ("confirm", "Waiting for Approval"),
            ("reject", "Rejected"),
            ("open", "On Progress"),
            ("done", "Done"),
            ("cancel", "Cancelled"),
        ],
        ondelete={
            "confirm": "set default",
            "reject": "set default",
            "open": "set default",
            "done": "set default",
            "cancel": "set default",
        },
    )

    title = fields.Char(
        string="Title",
        required=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Name of the curriculum, for example the curriculum year or "
        "the name of the national curriculum.",
    )
    school_id = fields.Many2one(
        string="School",
        comodel_name="school",
        required=True,
        ondelete="restrict",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="School the curriculum is run in.",
    )
    academic_year_id = fields.Many2one(
        string="Academic Year",
        comodel_name="school_academic_year",
        required=True,
        ondelete="restrict",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Academic year the curriculum is made for. A school can "
        "have only one curriculum that is not cancelled per academic "
        "year and grade.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        ondelete="restrict",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Grade the curriculum is made for. Required while the "
        "curriculum is draft. Its lines and effective weeks are of this "
        "grade.",
    )
    effective_start = fields.Date(
        string="Effective Start",
        required=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="First date the curriculum is in force. It is also the "
        "date the document number is generated from.",
    )
    effective_end = fields.Date(
        string="Effective End",
        required=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Last date the curriculum is in force. It cannot be "
        "earlier than the effective start.",
    )
    effective_weeks = fields.Integer(
        string="Effective Weeks",
        required=True,
        default=36,
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Number of effective weeks in the academic year. The "
        "yearly hours of the lines are divided by it to get the weekly "
        "hours of every grade that is not listed in the effective weeks "
        "per grade. It must be at least 1.",
    )
    effective_week_ids = fields.One2many(
        string="Effective Weeks per Grade",
        comodel_name="school_curriculum_effective_week",
        inverse_name="curriculum_id",
        readonly=True,
        states={"draft": [("readonly", False)]},
        copy=True,
        help="Effective weeks of single grades. A grade listed here "
        "uses its own weeks to compute the weekly hours of its lines.",
    )
    standard_id = fields.Many2one(
        string="Curriculum Standard",
        comodel_name="school_curriculum_standard",
        domain="[('line_ids.grade_id', '=', grade_id)]",
        ondelete="restrict",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Optional curriculum standard the yearly hours of the "
        "lines are compared with. The status of every line and grade "
        "always follows the current content of the standard.",
    )
    line_ids = fields.One2many(
        string="Lines",
        comodel_name="school_curriculum_line",
        inverse_name="curriculum_id",
        readonly=True,
        states={"draft": [("readonly", False)]},
        copy=True,
        help="Yearly hours and number of classes per subject and grade.",
    )
    grade_summary_ids = fields.One2many(
        string="Grade Summary",
        comodel_name="school_curriculum_grade_summary",
        inverse_name="curriculum_id",
        readonly=True,
        help="Total yearly hours per grade compared with the " "curriculum standard.",
    )
    category_rule_ids = fields.One2many(
        string="Category Rules",
        comodel_name="school_curriculum_category_rule",
        inverse_name="curriculum_id",
        readonly=True,
        states={"draft": [("readonly", False)]},
        copy=True,
        help="How students take the subjects of a category in the grade.",
    )
    grade_category_summary_ids = fields.One2many(
        string="Category Summary",
        comodel_name="school_curriculum_grade_category_summary",
        inverse_name="curriculum_id",
        readonly=True,
        help="Yearly hours per grade and category compared with the "
        "curriculum standard.",
    )
    fill_from_standard_ok = fields.Boolean(
        string="Can Fill From Standard",
        compute="_compute_policy",
        store=False,
        compute_sudo=True,
        help="Policy that determines whether the Fill from Standard "
        "button is visible.",
    )

    def _get_effective_weeks(self, grade, kind="total"):
        """Get the effective weeks that apply to a grade.

        :param grade: the grade of the line.
        :param str kind: ``total`` or ``intracurricular``; the latter
            returns the intracurricular weeks of the grade when they are
            above 0.
        :return: the weeks listed for the grade, or the effective weeks
            of the curriculum when the grade is not listed. It is 0 when
            there is no curriculum, for example on a line that is not yet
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

    @api.onchange("grade_id", "standard_id")
    def onchange_effective_weeks(self):
        """Take the effective weeks of the grade from the standard."""
        if self.standard_id:
            self.effective_weeks = self.standard_id._get_effective_weeks(self.grade_id)

    @ssi_decorator.insert_on_form_view()
    def _insert_form_element(self, view_arch):
        if self._automatically_insert_view_element:
            view_arch = self._reconfigure_statusbar_visible(view_arch)
        return view_arch

    @api.model
    def _get_policy_field(self):
        res = super(SchoolCurriculum, self)._get_policy_field()
        policy_field = [
            "confirm_ok",
            "approve_ok",
            "reject_ok",
            "restart_approval_ok",
            "open_ok",
            "done_ok",
            "cancel_ok",
            "restart_ok",
            "manual_number_ok",
            "fill_from_standard_ok",
        ]
        res += policy_field
        return res

    def action_fill_from_standard(self):
        """Add the lines of the standard that the curriculum lacks.

        Adds one line per subject and grade of the curriculum standard
        that is not yet listed. Lines already listed are not touched.
        The button is shown according to the ``fill_from_standard_ok``
        policy.

        :return: nothing
        """
        for record in self.sudo():
            record._fill_from_standard()

    def _fill_from_standard(self):
        """Create the lines of the standard that are not yet listed.

        Only the standard lines and effective weeks of the grade of the
        curriculum are used. Also adds the effective weeks of the grades
        that the standard lists and the curriculum does not. Rows already
        listed and the effective weeks of the curriculum header are not
        touched. The category rules of the standard replace the rules
        that were copied from a standard before; rules the school added
        are kept. Does nothing when the curriculum has no standard.

        :raises ValidationError: when the curriculum is not draft.
        :return: nothing
        """
        self.ensure_one()
        if self.state != "draft":
            self._raise_not_draft()
        if not self.standard_id:
            return
        listed = {(line.subject_id.id, line.grade_id.id) for line in self.line_ids}
        vals_list = []
        for standard_line in self._filter_by_grade(self.standard_id.line_ids):
            key = (standard_line.subject_id.id, standard_line.grade_id.id)
            if key in listed:
                continue
            listed.add(key)
            vals_list.append(self._prepare_line_from_standard(standard_line))
        listed_grades = self.effective_week_ids.mapped("grade_id")
        week_vals_list = []
        for week in self._filter_by_grade(self.standard_id.effective_week_ids):
            if week.grade_id in listed_grades:
                continue
            listed_grades |= week.grade_id
            week_vals_list.append(
                {
                    "curriculum_id": self.id,
                    "grade_id": week.grade_id.id,
                    "effective_weeks": week.effective_weeks,
                    "intracurricular_effective_weeks": (
                        week.intracurricular_effective_weeks
                    ),
                }
            )
        if week_vals_list:
            self.env["school_curriculum_effective_week"].create(week_vals_list)
        if vals_list:
            self.env["school_curriculum_line"].create(vals_list)
        self._fill_category_rules_from_standard()

    def _filter_by_grade(self, records):
        """Keep the records of the grade of the curriculum.

        :param records: records that have a ``grade_id``.
        :return: the records of the grade, or all of them when the
            curriculum has no grade.
        :rtype: recordset
        """
        self.ensure_one()
        if not self.grade_id:
            return records
        return records.filtered(lambda r: r.grade_id == self.grade_id)

    def _fill_category_rules_from_standard(self):
        """Replace the standard category rules of the curriculum.

        A rule of the standard updates the rule copied before for the
        same grade and category; a rule the school added for that grade
        and category is kept instead. Rules copied from a standard that
        the standard no longer has are deleted.

        :return: nothing
        """
        self.ensure_one()
        standard_rules = self._filter_by_grade(self.standard_id.category_rule_ids)
        existing = {
            (rule.grade_id.id, rule.category_id.id): rule
            for rule in self.category_rule_ids
        }
        obsolete = self.category_rule_ids.filtered("standard_rule_id")
        vals_list = []
        for standard_rule in standard_rules:
            key = (standard_rule.grade_id.id, standard_rule.category_id.id)
            rule = existing.get(key)
            vals = self._prepare_rule_from_standard(standard_rule)
            if not rule:
                vals_list.append(vals)
            elif rule.standard_rule_id:
                rule.write(vals)
                obsolete -= rule
        obsolete.unlink()
        if vals_list:
            self.env["school_curriculum_category_rule"].create(vals_list)

    def _prepare_rule_from_standard(self, standard_rule):
        """Build the values of a curriculum rule from a standard rule.

        :param standard_rule: the rule of the curriculum standard.
        :return: values for ``school_curriculum_category_rule``.
        :rtype: dict
        """
        self.ensure_one()
        names = [
            "rule_type",
            "selection_basis",
            "min_offered",
            "min_select",
            "max_select",
            "intracurricular_yearly_hours_min",
            "intracurricular_yearly_hours_max",
            "co_curricular_yearly_hours_min",
            "co_curricular_yearly_hours_max",
            "counts_in_total",
            "group_capacity",
        ]
        vals = {name: standard_rule[name] for name in names}
        vals.update(
            {
                "curriculum_id": self.id,
                "standard_rule_id": standard_rule.id,
                "grade_id": standard_rule.grade_id.id,
                "category_id": standard_rule.category_id.id,
                "change_until_grade_id": standard_rule.change_until_grade_id.id,
            }
        )
        return vals

    def _prepare_line_from_standard(self, standard_line):
        """Build the values of a curriculum line from a standard line.

        :param standard_line: the line of the curriculum standard.
        :return: values for ``school_curriculum_line``.
        :rtype: dict
        """
        self.ensure_one()
        return {
            "curriculum_id": self.id,
            "subject_id": standard_line.subject_id.id,
            "grade_id": standard_line.grade_id.id,
            "category_id": standard_line.category_id.id,
            "intracurricular_yearly_hours": (
                standard_line.intracurricular_yearly_hours
            ),
            "co_curricular_yearly_hours": standard_line.co_curricular_yearly_hours,
            "block_weekly_hours": standard_line.block_weekly_hours,
            "min_weeks": standard_line.min_weeks,
            "minutes_per_hour": standard_line.grade_id.minutes_per_hour or 0,
            "total_class": 1,
        }

    @ssi_decorator.pre_confirm_check()
    def _10_check_sub_subject_hours(self):
        """Check the sub subjects of every line before Confirm.

        :raises UserError: when the weekly hours of the sub subjects of
            a line differ from the weekly hours of the line, or the line
            cannot have sub subjects.
        """
        self.ensure_one()
        for line in self.line_ids.filtered("sub_subject_ids"):
            problem = line._get_sub_subject_policy_problem()
            total = sum(line.sub_subject_ids.mapped("weekly_hours"))
            if not problem and total != line.weekly_hours:
                problem = _(
                    "The weekly hours of the sub subjects are %s while the line "
                    "has %s."
                ) % (total, line.weekly_hours)
            if problem:
                error_message = (
                    _(
                        """
Document: School Curriculum
Context: Confirm curriculum
Database ID: %s
Problem: %s: %s
Solution: Correct the sub subjects of the line
"""
                    )
                    % (self.id, line.subject_id.name, problem)
                )
                raise UserError(error_message)

    def write(self, vals):
        """Write the curriculum and refuse changes outside draft.

        :param dict vals: values to write.
        :return: True
        :rtype: bool
        :raises ValidationError: when a field that is only editable in
            draft is written on a curriculum that is not draft.
        """
        if any(field in vals for field in self._draft_only_fields):
            for record in self.filtered(lambda r: r.state != "draft"):
                record._raise_not_draft()
        return super().write(vals)

    def _raise_not_draft(self):
        """Raise the error of a change outside draft.

        :raises ValidationError: always.
        """
        self.ensure_one()
        error_message = (
            _(
                """
Document: School Curriculum
Context: Change curriculum
Database ID: %s
Problem: The curriculum can only be changed in draft state.
Solution: Restart the document before changing it
"""
            )
            % (self.id,)
        )
        raise ValidationError(error_message)

    @ssi_decorator.pre_restart_check()
    def _10_check_restart_grade(self):
        """Refuse the restart when no grade can be given.

        A restarted curriculum is draft again and a draft one needs a
        grade, which is taken from its lines and effective weeks.

        :raises UserError: when the curriculum has no grade, no line
            and no effective week.
        """
        self.ensure_one()
        if self.grade_id or self.line_ids or self.effective_week_ids:
            return
        error_message = (
            _(
                """
Context: Restart curriculum
Database ID: %s
Problem: The curriculum has no grade and no lines to take it from
Solution: Create a new curriculum for the grade
"""
            )
            % (self.id,)
        )
        raise UserError(error_message)

    @ssi_decorator.pre_restart_action()
    def _10_give_restart_grade(self):
        """Give a curriculum without grade its grade before restart."""
        self.ensure_one()
        if not self.grade_id:
            self._assign_grade_from_lines()

    def _assign_grade_from_lines(self):
        """Split the curriculum into one document per grade.

        The grades are those of the lines and effective weeks, ordered by
        sequence and id. This curriculum keeps the first one, and a draft
        copy of the header is made for every other grade; the lines and
        weeks of that grade are moved to the copy, so their ids do not
        change. They are written with SQL because ``write`` refuses
        changes on a curriculum that is not draft.
        """
        self.ensure_one()
        lines = self.line_ids
        weeks = self.effective_week_ids
        grades = lines.mapped("grade_id") | weeks.mapped("grade_id")
        grades = grades.sorted(key=lambda g: (g.sequence, g.id))
        if not grades:
            return
        moves = []
        for grade in grades[1:]:
            new_curriculum = self.copy(
                {"grade_id": grade.id, "line_ids": [], "effective_week_ids": []}
            )
            moves.append(
                (
                    new_curriculum.id,
                    lines.filtered(lambda r, g=grade: r.grade_id == g).ids,
                    weeks.filtered(lambda r, g=grade: r.grade_id == g).ids,
                )
            )
        self.flush()
        for curriculum_id, line_ids, week_ids in moves:
            if line_ids:
                self.env.cr.execute(
                    "UPDATE school_curriculum_line SET curriculum_id = %s "
                    "WHERE id IN %s",
                    (curriculum_id, tuple(line_ids)),
                )
            if week_ids:
                self.env.cr.execute(
                    "UPDATE school_curriculum_effective_week "
                    "SET curriculum_id = %s WHERE id IN %s",
                    (curriculum_id, tuple(week_ids)),
                )
        self.env.cr.execute(
            "UPDATE school_curriculum SET grade_id = %s WHERE id = %s",
            (grades[0].id, self.id),
        )
        self.invalidate_cache()

    @api.constrains("effective_start", "effective_end")
    def _check_effective_dates(self):
        """Check that the effective period is not reversed.

        :raises ValidationError: when the effective start is later
            than the effective end.
        """
        for record in self:
            if record.effective_start > record.effective_end:
                error_message = (
                    _(
                        """
Document: School Curriculum
Context: Save curriculum
Database ID: %s
Problem: Effective start cannot be later than effective end.
Solution: Correct the effective dates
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
Document: School Curriculum
Context: Save curriculum
Database ID: %s
Problem: Effective weeks must be at least 1.
Solution: Enter a value of 1 or more
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("grade_id", "state")
    def _check_draft_grade(self):
        """Check that a draft curriculum has a grade.

        :raises ValidationError: when a draft curriculum has no grade.
        """
        for record in self.filtered(lambda r: r.state == "draft"):
            if not record.grade_id:
                error_message = (
                    _(
                        """
Document: School Curriculum
Context: Save curriculum
Database ID: %s
Problem: A draft curriculum needs a grade.
Solution: Choose the grade of the curriculum
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("school_id", "academic_year_id", "grade_id", "state")
    def _check_unique_school_year(self):
        """Check one curriculum per school, academic year and grade.

        Cancelled curriculums are not counted. The search ignores the
        record rules, so a curriculum of another user is counted too.

        :raises ValidationError: when another curriculum that is not
            cancelled exists for the same school, academic year and
            grade.
        """
        for record in self.filtered(lambda r: r.state != "cancel"):
            domain = [
                ("id", "!=", record.id),
                ("school_id", "=", record.school_id.id),
                ("academic_year_id", "=", record.academic_year_id.id),
                ("grade_id", "=", record.grade_id.id),
                ("state", "!=", "cancel"),
            ]
            if self.sudo().search_count(domain):
                error_message = (
                    _(
                        """
Document: School Curriculum
Context: Save curriculum
Database ID: %s
Problem: The school already has a curriculum for this academic year and grade.
Solution: Cancel the other curriculum or choose another academic year or grade
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("school_id", "academic_year_id", "grade_id", "state")
    def _check_single_open(self):
        """Check one open curriculum per school, year and grade.

        The search ignores the record rules, so an open curriculum of
        another user is counted too.

        :raises ValidationError: when another curriculum of the same
            school, academic year and grade is already open.
        """
        for record in self.filtered(lambda r: r.state == "open"):
            domain = [
                ("id", "!=", record.id),
                ("school_id", "=", record.school_id.id),
                ("academic_year_id", "=", record.academic_year_id.id),
                ("grade_id", "=", record.grade_id.id),
                ("state", "=", "open"),
            ]
            if self.sudo().search_count(domain):
                error_message = (
                    _(
                        """
Document: School Curriculum
Context: Open curriculum
Database ID: %s
Problem: The school already has an open curriculum for this year and grade.
Solution: Finish or cancel the open curriculum first
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)
