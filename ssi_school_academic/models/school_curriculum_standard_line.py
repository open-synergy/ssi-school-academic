# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.osv import expression

from ..tools.display_name import join_name_parts, name_search_on_fields


class SchoolCurriculumStandardLine(models.Model):
    """Represents one subject of a grade in a curriculum standard.

    A line states the intracurricular and co-curricular yearly hours
    (JP) the standard prescribes for one subject in one grade. The
    weekly hours are computed from the yearly hours and the effective
    weeks of the grade, or of the standard when the grade has none,
    with the same rule as a curriculum line. A subject can only be
    listed for a grade it is applicable to, and only once per grade in
    the same standard.
    """

    _name = "school_curriculum_standard_line"
    _description = "School Curriculum Standard Line"
    _order = "standard_id, grade_id, subject_id, id"

    standard_id = fields.Many2one(
        string="Standard",
        comodel_name="school_curriculum_standard",
        required=True,
        ondelete="cascade",
        help="Curriculum standard this line belongs to.",
    )
    subject_id = fields.Many2one(
        string="Subject",
        comodel_name="school_subject",
        required=True,
        ondelete="restrict",
        help="Subject of the line. It must be applicable to the grade.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        required=True,
        ondelete="restrict",
        help="Grade the subject is prescribed for. It must be one of "
        "the applicable grades of the subject.",
    )
    category_id = fields.Many2one(
        string="Category",
        comodel_name="school_subject_category",
        ondelete="restrict",
        help="Curriculum category of the subject in the standard. It "
        "is copied to the curriculum line when the line is filled "
        "from the standard.",
    )
    intracurricular_yearly_hours = fields.Integer(
        string="Intracurricular Yearly Hours",
        required=True,
        default=0,
        help="Intracurricular hours (JP) per year the standard "
        "prescribes. It cannot be negative.",
    )
    co_curricular_yearly_hours = fields.Integer(
        string="Co-Curricular Yearly Hours",
        required=True,
        default=0,
        help="Co-curricular hours (JP) per year the standard "
        "prescribes. It cannot be negative.",
    )
    hours_limit_type = fields.Selection(
        string="Hours Limit Type",
        selection=[
            ("exact", "Exact"),
            ("max", "Maximum"),
            ("min", "Minimum"),
        ],
        required=True,
        default="exact",
        help="How the yearly hours of this line are read: Exact is the "
        "number itself, Maximum is an upper limit and Minimum is a lower "
        "limit. It applies to the intracurricular and the co-curricular "
        "hours.",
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

    @api.depends(
        "intracurricular_yearly_hours",
        "grade_id",
        "standard_id.effective_weeks",
        "standard_id.effective_week_ids.grade_id",
        "standard_id.effective_week_ids.effective_weeks",
        "standard_id.effective_week_ids.intracurricular_effective_weeks",
        "block_weekly_hours",
    )
    def _compute_intracurricular_weekly_hours(self):
        """Compute the intracurricular weekly hours of the line."""
        converter = self.env["school_curriculum_line"]
        for record in self:
            if record.block_weekly_hours > 0:
                result = record.block_weekly_hours
            else:
                result = converter._yearly_to_weekly(
                    record.intracurricular_yearly_hours,
                    record.standard_id._get_effective_weeks(
                        record.grade_id, kind="intracurricular"
                    ),
                )
            record.intracurricular_weekly_hours = result

    @api.depends(
        "co_curricular_yearly_hours",
        "grade_id",
        "standard_id.effective_weeks",
        "standard_id.effective_week_ids.grade_id",
        "standard_id.effective_week_ids.effective_weeks",
    )
    def _compute_co_curricular_weekly_hours(self):
        """Compute the co-curricular weekly hours of the line."""
        converter = self.env["school_curriculum_line"]
        for record in self:
            record.co_curricular_weekly_hours = converter._yearly_to_weekly(
                record.co_curricular_yearly_hours,
                record.standard_id._get_effective_weeks(record.grade_id),
            )

    @api.depends("intracurricular_yearly_hours", "block_weekly_hours")
    def _compute_execution_weeks(self):
        """Compute how many weeks a block needs for the yearly hours."""
        converter = self.env["school_curriculum_line"]
        for record in self:
            record.execution_weeks = converter._yearly_to_weekly(
                record.intracurricular_yearly_hours, record.block_weekly_hours
            )

    @api.depends("block_weekly_hours", "execution_weeks", "min_weeks")
    def _compute_weeks_status(self):
        """Compare the execution weeks with the minimum weeks."""
        converter = self.env["school_curriculum_line"]
        for record in self:
            record.weeks_status = converter._get_weeks_status(
                record.block_weekly_hours, record.execution_weeks, record.min_weeks
            )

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
Document: School Curriculum Standard Line
Context: Save curriculum standard line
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
Document: School Curriculum Standard Line
Context: Save curriculum standard line
Database ID: %s
Problem: Yearly hours cannot be negative.
Solution: Enter a value of 0 or more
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
Document: School Curriculum Standard Line
Context: Save curriculum standard line
Database ID: %s
Problem: The subject is not applicable to the grade.
Solution: Choose a grade the subject is applicable to
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("standard_id", "grade_id", "category_id", "subject_id")
    def _check_religion_category_rule(self):
        """Check the subjects of a religion rule when lines change.

        :raises ValidationError: see
            ``school_curriculum_standard_category_rule``.
        """
        for record in self:
            record.standard_id.category_rule_ids.filtered(
                lambda r, line=record: r.grade_id == line.grade_id
                and r.category_id == line.category_id
            )._check_religion_basis()

    @api.constrains("standard_id", "subject_id", "grade_id")
    def _check_unique_subject_grade(self):
        """Check that a subject is listed once per grade.

        :raises ValidationError: when another line of the same
            standard has the same subject and grade.
        """
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("standard_id", "=", record.standard_id.id),
                ("subject_id", "=", record.subject_id.id),
                ("grade_id", "=", record.grade_id.id),
            ]
            if self.search_count(domain):
                error_message = (
                    _(
                        """
Document: School Curriculum Standard Line
Context: Save curriculum standard line
Database ID: %s
Problem: The subject is already listed for this grade.
Solution: Remove the duplicate line
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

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
