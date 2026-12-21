# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools import float_round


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
    The lines can only be
    changed while the curriculum is in draft.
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
        help="Grade the subject is taught in. It must be one of the "
        "applicable grades of the subject.",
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
    intracurricular_hours_status = fields.Selection(
        string="Intracurricular Status",
        selection=[
            ("equal", "Equal"),
            ("lower", "Lower"),
            ("higher", "Higher"),
            ("not_in_standard", "Not in Standard"),
        ],
        compute="_compute_intracurricular_hours_status",
        compute_sudo=True,
        help="Intracurricular yearly hours of the line compared with "
        "the standard: Equal, Lower or Higher. Not in Standard when "
        "the standard has no line for the subject and grade. Empty "
        "when the curriculum has no standard.",
    )
    co_curricular_hours_status = fields.Selection(
        string="Co-Curricular Status",
        selection=[
            ("equal", "Equal"),
            ("lower", "Lower"),
            ("higher", "Higher"),
            ("not_in_standard", "Not in Standard"),
        ],
        compute="_compute_co_curricular_hours_status",
        compute_sudo=True,
        help="Co-curricular yearly hours of the line compared with "
        "the standard: Equal, Lower or Higher. Not in Standard when "
        "the standard has no line for the subject and grade. Empty "
        "when the curriculum has no standard.",
    )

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
    )
    def _compute_intracurricular_weekly_hours(self):
        """Compute the intracurricular weekly hours of the line."""
        for record in self:
            record.intracurricular_weekly_hours = record._yearly_to_weekly(
                record.intracurricular_yearly_hours,
                record.curriculum_id._get_effective_weeks(record.grade_id),
            )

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

    @api.model
    def _compare_hours(self, hours, standard_hours):
        """Compare yearly hours with the hours of the standard.

        :param int hours: yearly hours of the curriculum line.
        :param int standard_hours: yearly hours of the standard.
        :return: ``equal``, ``lower`` or ``higher``.
        :rtype: str
        """
        if hours == standard_hours:
            return "equal"
        if hours < standard_hours:
            return "lower"
        return "higher"

    @api.depends(
        "intracurricular_yearly_hours",
        "curriculum_id.standard_id",
        "standard_line_id.intracurricular_yearly_hours",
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
                    )
                else:
                    result = "not_in_standard"
            record.intracurricular_hours_status = result

    @api.depends(
        "co_curricular_yearly_hours",
        "curriculum_id.standard_id",
        "standard_line_id.co_curricular_yearly_hours",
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
                    )
                else:
                    result = "not_in_standard"
            record.co_curricular_hours_status = result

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
