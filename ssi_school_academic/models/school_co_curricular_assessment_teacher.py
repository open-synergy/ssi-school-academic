# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.osv import expression

from ..tools.display_name import join_name_parts, name_search_on_fields


class SchoolCoCurricularAssessmentTeacher(models.Model):
    """Represents one teacher of a co-curricular assessment.

    A line holds a teacher, the role in the project (facilitator or
    project coordinator) and the teaching hours per week the teacher
    gives to it in the term of the assessment. An assessment has at
    most one project coordinator, and a teacher is listed once per
    role. The lines can only be changed while the assessment is in
    draft.
    """

    _name = "school_co_curricular_assessment_teacher"
    _description = "School Co-Curricular Assessment Teacher"
    _order = "assessment_id, id"

    assessment_id = fields.Many2one(
        string="# Assessment",
        comodel_name="school_co_curricular_assessment",
        required=True,
        ondelete="cascade",
        help="Assessment this line belongs to.",
    )
    teacher_id = fields.Many2one(
        string="Teacher",
        comodel_name="school_teacher",
        required=True,
        ondelete="restrict",
        help="Teacher who works on the project.",
    )
    role = fields.Selection(
        string="Role",
        selection=[
            ("facilitator", "Facilitator"),
            ("coordinator", "Project Coordinator"),
        ],
        required=True,
        default="facilitator",
        help="Role of the teacher in the project.",
    )
    weekly_hours = fields.Integer(
        string="Weekly Hours",
        required=True,
        default=0,
        help="Teaching hours per week the teacher gives to this project, "
        "as facilitator or coordinator, in the term of the assessment.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        related="assessment_id.academic_term_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Academic term of the assessment.",
    )
    state = fields.Selection(
        string="State",
        related="assessment_id.state",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="State of the assessment.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Create lines and refuse them on an assessment not in draft.

        :param list vals_list: values of the lines to create.
        :return: the new lines.
        :rtype: recordset of ``school_co_curricular_assessment_teacher``
        :raises ValidationError: when a line is added to an assessment
            that is not draft.
        """
        ids = [v["assessment_id"] for v in vals_list if v.get("assessment_id")]
        assessments = self.env["school_co_curricular_assessment"].browse(ids)
        for assessment in assessments.filtered(lambda r: r.state != "draft"):
            assessment._raise_not_draft()
        return super().create(vals_list)

    def write(self, vals):
        """Write lines and refuse changes on an assessment not draft.

        :param dict vals: values to write.
        :return: True
        :rtype: bool
        :raises ValidationError: when a field is written on a line of
            an assessment that is not draft.
        """
        editable = ["assessment_id", "teacher_id", "role", "weekly_hours"]
        if any(field in vals for field in editable):
            self._check_draft_assessment()
        return super().write(vals)

    def unlink(self):
        """Delete lines and refuse it on an assessment not in draft.

        :return: True
        :rtype: bool
        :raises ValidationError: when a line of an assessment that is
            not draft is deleted.
        """
        self._check_draft_assessment()
        return super().unlink()

    def _check_draft_assessment(self):
        """Refuse a change on lines of an assessment not in draft.

        :raises ValidationError: when an assessment is not draft.
        """
        for record in self.filtered(lambda r: r.assessment_id.state != "draft"):
            record.assessment_id._raise_not_draft()

    @api.constrains("weekly_hours")
    def _check_weekly_hours(self):
        """Check that the weekly hours are not negative.

        :raises ValidationError: when the weekly hours are below zero.
        """
        for record in self:
            if record.weekly_hours < 0:
                error_message = (
                    _(
                        """
Document: School Co-Curricular Assessment Teacher
Context: Save assessment teacher
Database ID: %s
Problem: Weekly hours must not be negative.
Solution: Enter zero or a positive number of hours
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("assessment_id", "teacher_id", "role")
    def _check_teacher_role(self):
        """Check the teacher and role of the lines of an assessment.

        :raises ValidationError: when the teacher is already listed with
            the same role, or when the assessment would get a second
            project coordinator.
        """
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("assessment_id", "=", record.assessment_id.id),
                ("role", "=", record.role),
            ]
            if record.role == "coordinator" and self.search_count(domain):
                error_message = (
                    _(
                        """
Document: School Co-Curricular Assessment Teacher
Context: Save assessment teacher
Database ID: %s
Problem: An assessment has only one project coordinator.
Solution: Remove the other project coordinator line
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)
            if self.search_count(domain + [("teacher_id", "=", record.teacher_id.id)]):
                error_message = (
                    _(
                        """
Document: School Co-Curricular Assessment Teacher
Context: Save assessment teacher
Database ID: %s
Problem: The teacher is already listed with this role.
Solution: Remove the duplicate line
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def name_get(self):
        """Return the display name of each record.

        The name reads ``assessment - teacher (role)``. The names are
        read with ``sudo()`` because the record may be shown to a user
        who cannot read the related records; only text leaves this
        method.

        :return: list of ``(id, name)`` tuples
        :rtype: list
        """
        labels = dict(self._fields["role"]._description_selection(self.env))
        result = []
        for record in self.sudo():
            name = join_name_parts(
                record.assessment_id.name or "/",
                record.teacher_id.name,
            )
            result.append((record.id, "%s (%s)" % (name, labels[record.role])))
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
                "assessment_id.name",
                "teacher_id.name",
            ],
            name,
            args,
            operator,
            limit,
            name_get_uid,
        )
