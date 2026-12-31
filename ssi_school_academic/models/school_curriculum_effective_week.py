# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.osv import expression

from ..tools.display_name import join_name_parts, name_search_on_fields


class SchoolCurriculumEffectiveWeek(models.Model):
    """Represents the effective weeks of one grade in a curriculum.

    A row states how many effective weeks one grade has in the academic
    year of a school curriculum. The weekly hours of the curriculum
    lines of that grade are computed with it instead of the effective
    weeks of the curriculum header. A grade can be listed only once per
    curriculum, and the weeks must be at least 1. The rows can only be
    changed while the curriculum is in draft.
    """

    _name = "school_curriculum_effective_week"
    _description = "School Curriculum Effective Week"
    _order = "curriculum_id, grade_id, id"

    curriculum_id = fields.Many2one(
        string="Curriculum",
        comodel_name="school_curriculum",
        required=True,
        ondelete="cascade",
        help="Curriculum this row belongs to.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        required=True,
        ondelete="restrict",
        default=lambda self: self.env["school_curriculum_line"]._default_grade_id(),
        help="Grade the effective weeks apply to. It is the grade of the "
        "curriculum when the curriculum has one.",
    )
    effective_weeks = fields.Integer(
        string="Effective Weeks",
        required=True,
        default=36,
        help="Number of effective weeks of the grade in the academic "
        "year. It must be at least 1.",
    )
    intracurricular_effective_weeks = fields.Integer(
        string="Intracurricular Effective Weeks",
        default=0,
        help="Number of effective weeks of the grade for intracurricular "
        "hours, when they run fewer weeks than the grade. 0 means the same "
        "as the effective weeks.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Create rows and refuse them on a curriculum not in draft.

        :param list vals_list: values of the rows to create.
        :return: the new rows.
        :rtype: recordset of ``school_curriculum_effective_week``
        :raises ValidationError: when a row is added to a curriculum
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
        """Write rows and refuse changes on a curriculum not in draft.

        :param dict vals: values to write.
        :return: True
        :rtype: bool
        :raises ValidationError: when an editable field is written on
            a row of a curriculum that is not draft.
        """
        editable = ["curriculum_id", "grade_id", "effective_weeks"]
        editable += ["intracurricular_effective_weeks"]
        if any(field in vals for field in editable):
            for record in self.filtered(lambda r: r.curriculum_id.state != "draft"):
                record.curriculum_id._raise_not_draft()
        return super().write(vals)

    def unlink(self):
        """Delete rows and refuse it on a curriculum not in draft.

        :return: True
        :rtype: bool
        :raises ValidationError: when a row of a curriculum that is
            not draft is deleted.
        """
        for record in self.filtered(lambda r: r.curriculum_id.state != "draft"):
            record.curriculum_id._raise_not_draft()
        return super().unlink()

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
Document: School Curriculum Effective Week
Context: Save effective weeks of a grade
Database ID: %s
Problem: Intracurricular effective weeks must be between 0 and the effective weeks.
Solution: Enter a value in that range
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
Document: School Curriculum Effective Week
Context: Save effective weeks of a grade
Database ID: %s
Problem: Effective weeks must be at least 1.
Solution: Enter a value of 1 or more
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("curriculum_id", "grade_id")
    def _check_header_grade(self):
        """Check that the grade is the grade of the curriculum.

        :raises ValidationError: when the curriculum has a grade and the
            row is of another grade.
        """
        for record in self:
            header_grade = record.curriculum_id.grade_id
            if header_grade and record.grade_id != header_grade:
                error_message = (
                    _(
                        """
Document: School Curriculum Effective Week
Context: Save effective weeks of a grade
Database ID: %s
Problem: The grade differs from the grade of the curriculum.
Solution: Use the grade of the curriculum
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("curriculum_id", "grade_id")
    def _check_unique_grade(self):
        """Check that a grade is listed once per curriculum.

        :raises ValidationError: when another row of the same
            curriculum has the same grade.
        """
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("curriculum_id", "=", record.curriculum_id.id),
                ("grade_id", "=", record.grade_id.id),
            ]
            if self.search_count(domain):
                error_message = (
                    _(
                        """
Document: School Curriculum Effective Week
Context: Save effective weeks of a grade
Database ID: %s
Problem: The grade is already listed in the curriculum.
Solution: Remove the duplicate row
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def name_get(self):
        """Return the display name of each record.

        The name reads ``curriculum - grade``; an empty part is
        left out. The names are read with ``sudo()`` because the record
        may be shown to a user who cannot read the related records; only
        text leaves this method.

        :return: list of ``(id, name)`` tuples
        :rtype: list
        """
        result = []
        for record in self.sudo():
            name = join_name_parts(
                record.curriculum_id.name or "/",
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
                "curriculum_id.name",
                "grade_id.name",
            ],
            name,
            args,
            operator,
            limit,
            name_get_uid,
        )
