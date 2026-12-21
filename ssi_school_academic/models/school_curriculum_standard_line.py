# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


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
    )
    def _compute_intracurricular_weekly_hours(self):
        """Compute the intracurricular weekly hours of the line."""
        converter = self.env["school_curriculum_line"]
        for record in self:
            record.intracurricular_weekly_hours = converter._yearly_to_weekly(
                record.intracurricular_yearly_hours,
                record.standard_id._get_effective_weeks(record.grade_id),
            )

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
