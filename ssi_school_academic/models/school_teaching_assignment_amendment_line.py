# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolTeachingAssignmentAmendmentLine(models.Model):
    """Represents one change applied by a teaching assignment amendment.

    ``type`` selects the operation:

    * ``add`` -- a new line is created in the assignment, with the
      homeroom, subject, sub subject, role and weekly hours of this
      line.
    * ``change`` -- the role and the weekly hours of
      ``assignment_line_id`` become the role and hours of this line,
      and its sub subject becomes the one of this line when it names
      one.
    * ``end`` -- ``assignment_line_id`` is ended: it stays for the
      record but no longer counts.

    ``_check_type_requirements`` enforces the fields each type needs.
    """

    _name = "school_teaching_assignment_amendment_line"
    _description = "School Teaching Assignment Amendment Line"
    _order = "amendment_id, id"

    amendment_id = fields.Many2one(
        string="Amendment",
        comodel_name="school_teaching_assignment_amendment",
        required=True,
        ondelete="cascade",
        help="The amendment document that owns this line.",
    )
    assignment_id = fields.Many2one(
        string="Teaching Assignment",
        comodel_name="school_teaching_assignment",
        related="amendment_id.assignment_id",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="The teaching assignment of the amendment.",
    )
    type = fields.Selection(
        string="Operation",
        selection=[
            ("add", "Add Line"),
            ("change", "Change Line"),
            ("end", "End Line"),
        ],
        required=True,
        default="add",
        help="Add a line, change the role or weekly hours of a line, "
        "or end a line of the teaching assignment.",
    )
    assignment_line_id = fields.Many2one(
        string="Assignment Line",
        comodel_name="school_teaching_assignment_line",
        ondelete="restrict",
        domain="[('assignment_id', '=', assignment_id), ('ended', '=', False)]",
        help="The line of the teaching assignment that is changed or "
        "ended. It is not used when a line is added.",
    )
    current_role = fields.Selection(
        string="Current Role",
        related="assignment_line_id.role",
        readonly=True,
        help="Role the targeted line has now.",
    )
    current_weekly_hours = fields.Integer(
        string="Current Weekly Hours",
        related="assignment_line_id.weekly_hours",
        readonly=True,
        help="Weekly hours the targeted line has now.",
    )
    study_group_id = fields.Many2one(
        string="Subject Class Group",
        comodel_name="school_study_group",
        ondelete="restrict",
        domain="[('state', '!=', 'cancel')]",
        help="Subject class group of the line that is added, instead of a "
        "Class Group.",
    )
    homeroom_id = fields.Many2one(
        string="Class Group",
        comodel_name="school_homeroom",
        ondelete="restrict",
        domain="[('state', '!=', 'cancel')]",
        help="Homeroom of the line that is added.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        compute="_compute_grade_id",
        compute_sudo=True,
        help="Grade of the selected Homeroom. It decides which "
        "subjects can be chosen.",
    )
    subject_id = fields.Many2one(
        string="Subject",
        comodel_name="school_subject",
        ondelete="restrict",
        domain="[('grade_ids', '=', grade_id)]",
        help="Subject of the line that is added.",
    )
    sub_subject_id = fields.Many2one(
        string="Sub Subject",
        comodel_name="school_sub_subject",
        ondelete="restrict",
        help="Part of the subject of the line that is added, or the new "
        "sub subject of the line that is changed.",
    )
    line_subject_id = fields.Many2one(
        string="Subject of the Line",
        comodel_name="school_subject",
        compute="_compute_line_subject_id",
        compute_sudo=True,
        help="Subject the sub subject must belong to: the subject of an "
        "added line, or the subject of the targeted line.",
    )
    role = fields.Selection(
        string="Role",
        selection=[
            ("main", "Main"),
            ("assistant", "Assistant"),
        ],
        help="Role of the teacher in the line that is added, or the "
        "new role of the line that is changed.",
    )
    weekly_hours = fields.Integer(
        string="Weekly Hours",
        help="Weekly hours of the line that is added, or the new "
        "weekly hours of the line that is changed.",
    )
    created_line_id = fields.Many2one(
        string="Created Line",
        comodel_name="school_teaching_assignment_line",
        readonly=True,
        copy=False,
        ondelete="set null",
        help="The line made in the teaching assignment when the " "amendment is done.",
    )

    @api.depends("homeroom_id.grade_id", "study_group_id.grade_id")
    def _compute_grade_id(self):
        """Take the grade of the homeroom or of the study group."""
        for record in self:
            record.grade_id = (
                record.homeroom_id.grade_id or record.study_group_id.grade_id
            )

    @api.depends("type", "subject_id", "assignment_line_id.subject_id")
    def _compute_line_subject_id(self):
        """Take the subject of the added or targeted line."""
        for record in self:
            if record.type == "add":
                result = record.subject_id
            else:
                result = record.assignment_line_id.subject_id
            record.line_subject_id = result

    @api.onchange("study_group_id")
    def onchange_subject_id(self):
        """Take the subject of the study group."""
        if self.study_group_id:
            self.subject_id = self.study_group_id.subject_id

    @api.onchange("subject_id", "assignment_line_id", "type")
    def onchange_sub_subject_id(self):
        """Clear the sub subject of another subject."""
        if self.sub_subject_id.subject_id != self.line_subject_id:
            self.sub_subject_id = False

    def _prepare_added_line_values(self):
        """Build the values of the line that an ``add`` line creates.

        :return: dict of ``school_teaching_assignment_line`` values
        """
        self.ensure_one()
        return {
            "assignment_id": self.assignment_id.id,
            "homeroom_id": self.homeroom_id.id,
            "study_group_id": self.study_group_id.id,
            "subject_id": self.subject_id.id,
            "sub_subject_id": self.sub_subject_id.id,
            "role": self.role,
            "weekly_hours": self.weekly_hours,
        }

    def _prepare_change_values(self):
        """Build the values a ``change`` line writes on its target.

        The sub subject of the target is kept when the amendment line
        names none.

        :return: dict with the role, weekly hours and sub subject
        """
        self.ensure_one()
        values = {
            "role": self.role,
            "weekly_hours": self.weekly_hours,
        }
        if self.sub_subject_id:
            values["sub_subject_id"] = self.sub_subject_id.id
        return values

    @api.constrains("type", "sub_subject_id", "subject_id", "assignment_line_id")
    def _check_sub_subject(self):
        """Check that the sub subject belongs to the subject of the line.

        :raises ValidationError: when the subjects differ.
        """
        for record in self.filtered(lambda r: r.type != "end" and r.sub_subject_id):
            if record.sub_subject_id.subject_id != record.line_subject_id:
                error_message = (
                    _(
                        """
Context: Save teaching assignment amendment line
Database ID: %s
Problem: The sub subject does not belong to the subject of the line.
Solution: Choose a sub subject of the subject of the line
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains(
        "type",
        "assignment_line_id",
        "homeroom_id",
        "study_group_id",
        "subject_id",
        "role",
        "amendment_id",
    )
    def _check_type_requirements(self):
        """Check the fields each operation needs.

        An ``add`` line needs the homeroom or the study group, the
        subject and the role.
        A ``change`` line needs the targeted line and the new role.
        An ``end`` line needs the targeted line. A line of the
        assignment is targeted at most once per amendment.

        :raises ValidationError: when a field is missing or a target
            is used twice.
        """
        for record in self:
            problem = False
            if record.type == "add":
                target = record.homeroom_id or record.study_group_id
                if not (target and record.subject_id and record.role):
                    problem = _(
                        "Add Line needs the homeroom or subject class group, "
                        "subject and role."
                    )
            elif not record.assignment_line_id:
                problem = _("Change Line and End Line need an assignment line.")
            elif record.type == "change" and not record.role:
                problem = _("Change Line needs the new role.")
            elif (
                self.search_count(
                    [
                        ("id", "!=", record.id),
                        ("amendment_id", "=", record.amendment_id.id),
                        ("assignment_line_id", "=", record.assignment_line_id.id),
                    ]
                )
                > 0
            ):
                problem = _("A line of the assignment is targeted only once.")
            if problem:
                error_message = (
                    _(
                        """
Context: Save teaching assignment amendment line
Database ID: %s
Problem: %s
Solution: Fill in the fields of the operation, and target each line once
"""
                    )
                    % (record.id, problem)
                )
                raise ValidationError(error_message)
