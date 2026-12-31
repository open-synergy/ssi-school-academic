# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.osv import expression
from odoo.tools import float_round

from ..tools.display_name import join_name_parts, name_search_on_fields


class SchoolCurriculumLine(models.Model):
    """Represents one subject of a grade in a school curriculum.

    A line states how many yearly hours (JP) a subject takes in one
    grade, split into intracurricular and co-curricular hours, and in
    how many classes the school runs it. The weekly hours are computed
    from the yearly hours and the effective weeks of the grade, or of
    the curriculum when the grade has none, and rounded half-up to
    whole hours. The total time is the weekly hours of one class times
    the number of classes. A subject can only be listed for a grade it
    is applicable to, and only once per grade in the same curriculum.
    The weekly hours may be split over sub subjects of the subject. The
    lines can only be changed while the curriculum is in draft.
    """

    _name = "school_curriculum_line"
    _description = "School Curriculum Line"
    _order = "curriculum_id, grade_id, subject_id, id"

    curriculum_id = fields.Many2one(
        string="Curriculum",
        comodel_name="school_curriculum",
        required=True,
        ondelete="cascade",
        help="Curriculum this line belongs to.",
    )
    subject_id = fields.Many2one(
        string="Subject",
        comodel_name="school_subject",
        required=True,
        ondelete="restrict",
        help="Subject taught. It must be applicable to the grade.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        required=True,
        ondelete="restrict",
        default=lambda self: self._default_grade_id(),
        help="Grade the subject is taught in. It must be one of the "
        "applicable grades of the subject, and the grade of the "
        "curriculum when the curriculum has one.",
    )
    category_id = fields.Many2one(
        string="Category",
        comodel_name="school_subject_category",
        ondelete="restrict",
        help="Curriculum category of the subject in this curriculum. "
        "It is independent of the subject group of the subject.",
    )
    intracurricular_yearly_hours = fields.Integer(
        string="Intracurricular Yearly Hours",
        required=True,
        default=0,
        help="Intracurricular hours (JP) of the subject per year for "
        "one class. It cannot be negative.",
    )
    co_curricular_yearly_hours = fields.Integer(
        string="Co-Curricular Yearly Hours",
        required=True,
        default=0,
        help="Co-curricular hours (JP) of the subject per year for one "
        "class. It cannot be negative.",
    )
    block_weekly_hours = fields.Integer(
        string="Block Weekly Hours",
        default=0,
        help="Weekly hours (JP) of a subject run in a block. When it is "
        "above 0 it is the intracurricular weekly hours. 0 means no block.",
    )
    min_weeks = fields.Integer(
        string="Minimum Weeks",
        default=0,
        help="Lowest number of weeks a block has to run. It cannot be " "negative.",
    )
    execution_weeks = fields.Integer(
        string="Execution Weeks",
        compute="_compute_execution_weeks",
        compute_sudo=True,
        store=True,
        help="Intracurricular yearly hours divided by the block weekly "
        "hours. 0 when the line has no block.",
    )
    weeks_status = fields.Selection(
        string="Weeks Status",
        selection=[
            ("ok", "OK"),
            ("below_min", "Below Minimum"),
        ],
        compute="_compute_weeks_status",
        compute_sudo=True,
        store=True,
        help="Below Minimum when the execution weeks are fewer than the "
        "minimum weeks. Empty when the line has no block.",
    )
    intracurricular_weekly_hours = fields.Integer(
        string="Intracurricular Weekly Hours",
        compute="_compute_intracurricular_weekly_hours",
        compute_sudo=True,
        store=True,
        help="Intracurricular yearly hours divided by the effective "
        "weeks of the grade, rounded half-up to a whole number.",
    )
    co_curricular_weekly_hours = fields.Integer(
        string="Co-Curricular Weekly Hours",
        compute="_compute_co_curricular_weekly_hours",
        compute_sudo=True,
        store=True,
        help="Co-curricular yearly hours divided by the effective "
        "weeks of the grade, rounded half-up to a whole number.",
    )
    weekly_hours = fields.Integer(
        string="Weekly Hours",
        compute="_compute_weekly_hours",
        compute_sudo=True,
        store=True,
        help="Weekly hours (JP) of the subject for one class: the sum "
        "of the rounded intracurricular and co-curricular weekly hours.",
    )
    minutes_per_hour = fields.Integer(
        string="Minutes per Hour",
        help="Length in minutes of one lesson hour (JP). It is copied "
        "from the grade when the grade is chosen and is kept on the "
        "line, so a later change of the grade does not touch it.",
    )
    total_class = fields.Integer(
        string="Total Class",
        required=True,
        default=1,
        help="Number of classes of the grade that take the subject. It "
        "must be at least 1.",
    )
    total_time = fields.Integer(
        string="Total Time",
        compute="_compute_total_time",
        compute_sudo=True,
        store=True,
        help="Total weekly hours of all classes: weekly hours times " "total class.",
    )

    # Status of the line against the curriculum standard. These fields
    # are not stored: they always follow the current standard.
    standard_line_id = fields.Many2one(
        string="Standard Line",
        comodel_name="school_curriculum_standard_line",
        compute="_compute_standard_line_id",
        compute_sudo=True,
        help="Line of the curriculum standard with the same subject "
        "and grade. It is empty when the curriculum has no standard "
        "or the standard does not list the subject for the grade.",
    )
    standard_intracurricular_yearly_hours = fields.Integer(
        string="Standard Intracurricular Yearly Hours",
        compute="_compute_standard_intracurricular_yearly_hours",
        compute_sudo=True,
        help="Intracurricular yearly hours the standard prescribes.",
    )
    standard_co_curricular_yearly_hours = fields.Integer(
        string="Standard Co-Curricular Yearly Hours",
        compute="_compute_standard_co_curricular_yearly_hours",
        compute_sudo=True,
        help="Co-curricular yearly hours the standard prescribes.",
    )
    standard_hours_limit_type = fields.Selection(
        string="Standard Limit Type",
        selection=[
            ("exact", "Exact"),
            ("max", "Maximum"),
            ("min", "Minimum"),
        ],
        compute="_compute_standard_hours_limit_type",
        compute_sudo=True,
        help="How the standard reads its yearly hours of this subject.",
    )
    intracurricular_hours_status = fields.Selection(
        string="Intracurricular Status",
        selection=[
            ("equal", "Equal"),
            ("lower", "Lower"),
            ("higher", "Higher"),
            ("within", "Within Limit"),
            ("not_in_standard", "Not in Standard"),
        ],
        compute="_compute_intracurricular_hours_status",
        compute_sudo=True,
        help="Intracurricular yearly hours of the line compared with "
        "the standard: Equal, Lower, Higher or Within Limit. Not in "
        "Standard when the standard has no line for the subject and grade. "
        "Empty when the curriculum has no standard.",
    )
    co_curricular_hours_status = fields.Selection(
        string="Co-Curricular Status",
        selection=[
            ("equal", "Equal"),
            ("lower", "Lower"),
            ("higher", "Higher"),
            ("within", "Within Limit"),
            ("not_in_standard", "Not in Standard"),
        ],
        compute="_compute_co_curricular_hours_status",
        compute_sudo=True,
        help="Co-curricular yearly hours of the line compared with "
        "the standard: Equal, Lower, Higher or Within Limit. Not in "
        "Standard when the standard has no line for the subject and grade. "
        "Empty when the curriculum has no standard.",
    )
    sub_subject_ids = fields.One2many(
        string="Sub Subjects",
        comodel_name="school_curriculum_line_sub_subject",
        inverse_name="line_id",
        copy=True,
        help="Split of the weekly hours over sub subjects. Leave empty "
        "when the subject is not split.",
    )

    @api.model
    def _default_grade_id(self):
        """Return the grade of the curriculum the line is added to.

        :return: id of the grade of the curriculum in the context
            (``default_curriculum_id``), False when there is none.
        :rtype: int
        """
        curriculum_id = self.env.context.get("default_curriculum_id")
        if not curriculum_id:
            return False
        return self.env["school_curriculum"].browse(curriculum_id).grade_id.id

    @api.model
    def _yearly_to_weekly(self, yearly_hours, effective_weeks):
        """Convert yearly hours to whole weekly hours, rounded half-up.

        :param int yearly_hours: hours per year.
        :param int effective_weeks: effective weeks of the curriculum.
        :return: weekly hours, 0 when the effective weeks is below 1.
        :rtype: int
        """
        if effective_weeks < 1:
            return 0
        return int(
            float_round(
                float(yearly_hours) / effective_weeks,
                precision_digits=0,
                rounding_method="HALF-UP",
            )
        )

    @api.depends(
        "intracurricular_yearly_hours",
        "grade_id",
        "curriculum_id.effective_weeks",
        "curriculum_id.effective_week_ids.grade_id",
        "curriculum_id.effective_week_ids.effective_weeks",
        "curriculum_id.effective_week_ids.intracurricular_effective_weeks",
        "block_weekly_hours",
    )
    def _compute_intracurricular_weekly_hours(self):
        """Compute the intracurricular weekly hours of the line."""
        for record in self:
            if record.block_weekly_hours > 0:
                result = record.block_weekly_hours
            else:
                result = record._yearly_to_weekly(
                    record.intracurricular_yearly_hours,
                    record.curriculum_id._get_effective_weeks(
                        record.grade_id, kind="intracurricular"
                    ),
                )
            record.intracurricular_weekly_hours = result

    @api.depends(
        "co_curricular_yearly_hours",
        "grade_id",
        "curriculum_id.effective_weeks",
        "curriculum_id.effective_week_ids.grade_id",
        "curriculum_id.effective_week_ids.effective_weeks",
    )
    def _compute_co_curricular_weekly_hours(self):
        """Compute the co-curricular weekly hours of the line."""
        for record in self:
            record.co_curricular_weekly_hours = record._yearly_to_weekly(
                record.co_curricular_yearly_hours,
                record.curriculum_id._get_effective_weeks(record.grade_id),
            )

    @api.model
    def _get_weeks_status(self, block_weekly_hours, execution_weeks, min_weeks):
        """Return the status of the weeks a block runs.

        :param int block_weekly_hours: weekly hours of the block.
        :param int execution_weeks: weeks the block needs.
        :param int min_weeks: lowest number of weeks allowed.
        :return: ``ok`` or ``below_min``, False without a block.
        :rtype: str
        """
        if block_weekly_hours <= 0:
            return False
        if execution_weeks < min_weeks:
            return "below_min"
        return "ok"

    @api.depends("intracurricular_yearly_hours", "block_weekly_hours")
    def _compute_execution_weeks(self):
        """Compute how many weeks a block needs for the yearly hours."""
        for record in self:
            record.execution_weeks = record._yearly_to_weekly(
                record.intracurricular_yearly_hours, record.block_weekly_hours
            )

    @api.depends("block_weekly_hours", "execution_weeks", "min_weeks")
    def _compute_weeks_status(self):
        """Compare the execution weeks with the minimum weeks."""
        for record in self:
            record.weeks_status = record._get_weeks_status(
                record.block_weekly_hours, record.execution_weeks, record.min_weeks
            )

    @api.depends("intracurricular_weekly_hours", "co_curricular_weekly_hours")
    def _compute_weekly_hours(self):
        """Add the rounded intracurricular and co-curricular hours."""
        for record in self:
            record.weekly_hours = (
                record.intracurricular_weekly_hours + record.co_curricular_weekly_hours
            )

    @api.depends(
        "subject_id",
        "grade_id",
        "curriculum_id.standard_id.line_ids.subject_id",
        "curriculum_id.standard_id.line_ids.grade_id",
    )
    def _compute_standard_line_id(self):
        """Find the standard line of the same subject and grade."""
        for record in self:
            result = self.env["school_curriculum_standard_line"]
            standard = record.curriculum_id.standard_id
            if standard and record.subject_id and record.grade_id:
                result = standard.line_ids.filtered(
                    lambda r: r.subject_id == record.subject_id
                    and r.grade_id == record.grade_id
                )[:1]
            record.standard_line_id = result

    @api.depends("standard_line_id.intracurricular_yearly_hours")
    def _compute_standard_intracurricular_yearly_hours(self):
        """Read the intracurricular yearly hours of the standard."""
        for record in self:
            result = record.standard_line_id.intracurricular_yearly_hours
            record.standard_intracurricular_yearly_hours = result

    @api.depends("standard_line_id.co_curricular_yearly_hours")
    def _compute_standard_co_curricular_yearly_hours(self):
        """Read the co-curricular yearly hours of the standard."""
        for record in self:
            result = record.standard_line_id.co_curricular_yearly_hours
            record.standard_co_curricular_yearly_hours = result

    @api.depends("standard_line_id.hours_limit_type")
    def _compute_standard_hours_limit_type(self):
        """Read the hours limit type of the standard."""
        for record in self:
            result = record.standard_line_id.hours_limit_type
            record.standard_hours_limit_type = result

    @api.model
    def _compare_hours(self, hours, standard_hours, limit_type="exact"):
        """Compare yearly hours with the hours of the standard.

        :param int hours: yearly hours of the curriculum line.
        :param int standard_hours: yearly hours of the standard.
        :param str limit_type: ``exact``, ``max`` or ``min``, how the
            standard hours are read.
        :return: ``equal``, ``lower``, ``higher`` or ``within``.
        :rtype: str
        """
        if limit_type == "min":
            return "within" if hours >= standard_hours else "lower"
        if limit_type == "max" and 0 <= hours < standard_hours:
            return "within"
        if hours == standard_hours:
            return "equal"
        if hours < standard_hours:
            return "lower"
        return "higher"

    @api.depends(
        "intracurricular_yearly_hours",
        "curriculum_id.standard_id",
        "standard_line_id.intracurricular_yearly_hours",
        "standard_line_id.hours_limit_type",
        "curriculum_id.category_rule_ids.rule_type",
        "curriculum_id.category_rule_ids.grade_id",
        "curriculum_id.category_rule_ids.category_id",
        "category_id",
        "grade_id",
    )
    def _compute_intracurricular_hours_status(self):
        """Compare the intracurricular yearly hours with the standard."""
        for record in self:
            result = False
            if record.curriculum_id.standard_id:
                if record.standard_line_id:
                    result = record._compare_hours(
                        record.intracurricular_yearly_hours,
                        record.standard_line_id.intracurricular_yearly_hours,
                        record.standard_line_id.hours_limit_type,
                    )
                elif record._get_category_rule():
                    result = "within"
                else:
                    result = "not_in_standard"
            record.intracurricular_hours_status = result

    @api.depends(
        "co_curricular_yearly_hours",
        "curriculum_id.standard_id",
        "standard_line_id.co_curricular_yearly_hours",
        "standard_line_id.hours_limit_type",
        "curriculum_id.category_rule_ids.rule_type",
        "curriculum_id.category_rule_ids.grade_id",
        "curriculum_id.category_rule_ids.category_id",
        "category_id",
        "grade_id",
    )
    def _compute_co_curricular_hours_status(self):
        """Compare the co-curricular yearly hours with the standard."""
        for record in self:
            result = False
            if record.curriculum_id.standard_id:
                if record.standard_line_id:
                    result = record._compare_hours(
                        record.co_curricular_yearly_hours,
                        record.standard_line_id.co_curricular_yearly_hours,
                        record.standard_line_id.hours_limit_type,
                    )
                elif record._get_category_rule():
                    result = "within"
                else:
                    result = "not_in_standard"
            record.co_curricular_hours_status = result

    def _get_category_rule(self):
        """Return the category rule of the line in its curriculum.

        :return: the ``school_curriculum_category_rule`` of the grade and
            category of the line, empty when there is none.
        :rtype: recordset
        """
        self.ensure_one()
        return self.curriculum_id.category_rule_ids.filtered(
            lambda r: r.grade_id == self.grade_id and r.category_id == self.category_id
        )[:1]

    @api.onchange("grade_id")
    def onchange_minutes_per_hour(self):
        """Copy the minutes per hour of the grade to the line."""
        self.minutes_per_hour = self.grade_id.minutes_per_hour or 0

    @api.depends("weekly_hours", "total_class")
    def _compute_total_time(self):
        """Multiply the weekly hours by the number of classes."""
        for record in self:
            record.total_time = record.weekly_hours * record.total_class

    @api.model_create_multi
    def create(self, vals_list):
        """Create lines and refuse them on a curriculum not in draft.

        :param list vals_list: values of the lines to create.
        :return: the new lines.
        :rtype: recordset of ``school_curriculum_line``
        :raises ValidationError: when a line is added to a curriculum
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
        """Write lines and refuse changes on a curriculum not in draft.

        :param dict vals: values to write.
        :return: True
        :rtype: bool
        :raises ValidationError: when an editable field is written on
            a line of a curriculum that is not draft.
        """
        editable = ["curriculum_id", "subject_id", "grade_id", "category_id"]
        editable += ["intracurricular_yearly_hours", "co_curricular_yearly_hours"]
        editable += ["minutes_per_hour", "total_class"]
        editable += ["block_weekly_hours", "min_weeks"]
        if any(field in vals for field in editable):
            for record in self.filtered(lambda r: r.curriculum_id.state != "draft"):
                record.curriculum_id._raise_not_draft()
        return super().write(vals)

    def unlink(self):
        """Delete lines and refuse it on a curriculum not in draft.

        :return: True
        :rtype: bool
        :raises ValidationError: when a line of a curriculum that is
            not draft is deleted.
        """
        for record in self.filtered(lambda r: r.curriculum_id.state != "draft"):
            record.curriculum_id._raise_not_draft()
        return super().unlink()

    @api.constrains("block_weekly_hours", "min_weeks")
    def _check_block(self):
        """Check that the block values are not negative.

        :raises ValidationError: when the block weekly hours or the
            minimum weeks is less than 0.
        """
        for record in self:
            if record.block_weekly_hours < 0 or record.min_weeks < 0:
                error_message = (
                    _(
                        """
Document: School Curriculum Line
Context: Save curriculum line
Database ID: %s
Problem: Block weekly hours and minimum weeks cannot be negative.
Solution: Enter a value of 0 or more
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("intracurricular_yearly_hours", "co_curricular_yearly_hours")
    def _check_yearly_hours(self):
        """Check that the yearly hours are not negative.

        :raises ValidationError: when the intracurricular or the
            co-curricular yearly hours is less than 0.
        """
        for record in self:
            if (
                record.intracurricular_yearly_hours < 0
                or record.co_curricular_yearly_hours < 0
            ):
                error_message = (
                    _(
                        """
Document: School Curriculum Line
Context: Save curriculum line
Database ID: %s
Problem: Yearly hours cannot be negative.
Solution: Enter a value of 0 or more
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("total_class")
    def _check_total_class(self):
        """Check that the number of classes is positive.

        :raises ValidationError: when the total class is less than 1.
        """
        for record in self:
            if record.total_class < 1:
                error_message = (
                    _(
                        """
Document: School Curriculum Line
Context: Save curriculum line
Database ID: %s
Problem: Total class must be at least 1.
Solution: Enter a value of 1 or more
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("subject_id", "grade_id")
    def _check_grade_of_subject(self):
        """Check that the subject is applicable to the grade.

        :raises ValidationError: when the grade is not one of the
            applicable grades of the subject.
        """
        for record in self:
            if record.grade_id not in record.subject_id.grade_ids:
                error_message = (
                    _(
                        """
Document: School Curriculum Line
Context: Save curriculum line
Database ID: %s
Problem: The subject is not applicable to the grade.
Solution: Choose a grade the subject is applicable to
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("curriculum_id", "grade_id", "category_id", "subject_id")
    def _check_religion_category_rule(self):
        """Check the subjects of a religion rule when lines change.

        :raises ValidationError: see
            ``school_curriculum_category_rule``.
        """
        for record in self:
            record._get_category_rule()._check_religion_basis()

    @api.constrains("curriculum_id", "grade_id")
    def _check_header_grade(self):
        """Check that the grade is the grade of the curriculum.

        A curriculum without a grade, made before the grade became part
        of the header, keeps lines of several grades.

        :raises ValidationError: when the grade of the line differs from
            the grade of the curriculum.
        """
        for record in self:
            header_grade = record.curriculum_id.grade_id
            if header_grade and record.grade_id != header_grade:
                error_message = (
                    _(
                        """
Document: School Curriculum Line
Context: Save curriculum line
Database ID: %s
Problem: The grade differs from the grade of the curriculum.
Solution: Use the grade of the curriculum
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("curriculum_id", "subject_id", "grade_id")
    def _check_unique_subject_grade(self):
        """Check that a subject is listed once per grade.

        :raises ValidationError: when another line of the same
            curriculum has the same subject and grade.
        """
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("curriculum_id", "=", record.curriculum_id.id),
                ("subject_id", "=", record.subject_id.id),
                ("grade_id", "=", record.grade_id.id),
            ]
            if self.search_count(domain):
                error_message = (
                    _(
                        """
Document: School Curriculum Line
Context: Save curriculum line
Database ID: %s
Problem: The subject is already listed for this grade.
Solution: Remove the duplicate line
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def action_open_sub_subject(self):
        """Open the sub subjects of the line in a dialog.

        :return: ``ir.actions.act_window`` dictionary with the dialog of
            the line
        :rtype: dict
        """
        self.ensure_one()
        view = self.env.ref(
            "ssi_school_academic.school_curriculum_line_view_sub_subject_form"
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("Sub Subjects"),
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "view_id": view.id,
            "views": [(view.id, "form")],
            "target": "new",
        }

    def _get_sub_subject_policy_problem(self):
        """Return why the line may not have sub subjects.

        A line with sub subjects has no co-curricular hours. Block hours
        and a category chosen per group are allowed.

        :return: translated sentence saying what is wrong, False when
            the line may have sub subjects
        :rtype: str
        """
        self.ensure_one()
        if self.co_curricular_yearly_hours:
            return _("A line with sub subjects cannot have co-curricular hours.")
        return False

    def _raise_sub_subject_line_error(self, problem):
        """Raise the error of a line that cannot have sub subjects.

        :param str problem: translated sentence saying what is wrong.
        :raises ValidationError: always.
        """
        self.ensure_one()
        error_message = (
            _(
                """
Document: School Curriculum Line
Context: Save curriculum line
Database ID: %s
Problem: %s
Solution: Remove the sub subjects of the line or change the line
"""
            )
            % (self.id, problem)
        )
        raise ValidationError(error_message)

    def _check_sub_subject_policy(self):
        """Check the lines that have sub subjects against the policy.

        :raises ValidationError: see
            ``_get_sub_subject_policy_problem``.
        """
        for record in self.filtered("sub_subject_ids"):
            problem = record._get_sub_subject_policy_problem()
            if problem:
                record._raise_sub_subject_line_error(problem)

    @api.constrains(
        "sub_subject_ids",
        "co_curricular_yearly_hours",
        "block_weekly_hours",
        "category_id",
        "grade_id",
        "subject_id",
        "curriculum_id",
    )
    def _check_sub_subject_rows(self):
        """Check the line again when its values or rows change.

        :raises ValidationError: when the line cannot have sub subjects
            or a row belongs to another subject.
        """
        self.mapped("sub_subject_ids")._check_subject()
        self._check_sub_subject_policy()

    def name_get(self):
        """Return the display name of each record.

        The name reads ``subject - grade``; an empty part is
        left out. The names are read with ``sudo()`` because the record
        may be shown to a user who cannot read the related records; only
        text leaves this method.

        :return: list of ``(id, name)`` tuples
        :rtype: list
        """
        result = []
        for record in self.sudo():
            name = join_name_parts(
                record.subject_id.name,
                record.grade_id.name,
            )
            result.append((record.id, name))
        return result

    @api.depends("subject_id.name", "grade_id.name")
    def _compute_display_name(self):
        """Recompute the display name when the subject or grade changes.

        Core only depends on ``_rec_name``, which this model has not, so
        the cached name would otherwise stay stale.
        """
        return super()._compute_display_name()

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
                "subject_id.name",
                "grade_id.name",
            ],
            name,
            args,
            operator,
            limit,
            name_get_uid,
        )
