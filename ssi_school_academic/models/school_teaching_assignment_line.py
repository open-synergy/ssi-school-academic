# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.osv import expression

from ..tools.display_name import name_search_on_fields


class SchoolTeachingAssignmentLine(models.Model):
    """Represents one homeroom and subject a teacher teaches.

    A line of a teaching assignment names the homeroom, the subject,
    the role of the teacher (main or assistant) and the weekly hours.
    The score sheets generated from a main line are linked back to it.
    A line may name a sub subject of its subject; without one it stands
    for the whole subject. Only one main teacher may exist for the same
    homeroom, subject, sub subject and academic term, and a teacher may
    teach a sub subject of a homeroom only once.
    """

    _name = "school_teaching_assignment_line"
    _description = "School Teaching Assignment Line"
    _order = "assignment_id, grade_class_id, subject_id, id"

    assignment_id = fields.Many2one(
        string="Teaching Assignment",
        comodel_name="school_teaching_assignment",
        required=True,
        ondelete="cascade",
        help="Teaching assignment this line belongs to.",
    )
    teacher_id = fields.Many2one(
        string="Teacher",
        comodel_name="school_teacher",
        related="assignment_id.teacher_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Teacher of the selected Teaching Assignment.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        related="assignment_id.academic_term_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Academic term of the selected Teaching Assignment.",
    )
    homeroom_id = fields.Many2one(
        string="Class Group",
        comodel_name="school_homeroom",
        ondelete="restrict",
        domain="[('state', '!=', 'cancel')]",
        help="Homeroom the teacher teaches. Only homerooms that are "
        "not cancelled can be chosen; the form narrows them further to "
        "the academic term of the assignment.",
    )
    study_group_id = fields.Many2one(
        string="Subject Class Group",
        comodel_name="school_study_group",
        ondelete="restrict",
        domain="[('state', '!=', 'cancel'), ('academic_term_id', '=', "
        "academic_term_id)]",
        help="Subject class group the teacher teaches. A line has either a "
        "Class Group or a Subject Class Group.",
    )
    grade_class_id = fields.Many2one(
        string="Grade Class",
        comodel_name="school_grade_class",
        related="homeroom_id.grade_class_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Grade class of the selected Homeroom.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        compute="_compute_grade_id",
        store=True,
        compute_sudo=True,
        help="Grade of the selected Homeroom. It decides which "
        "subjects can be chosen.",
    )
    subject_id = fields.Many2one(
        string="Subject",
        comodel_name="school_subject",
        required=True,
        ondelete="restrict",
        domain="[('grade_ids', '=', grade_id)]",
        help="Subject the teacher teaches. Only subjects taught in the "
        "Grade of the Homeroom can be chosen.",
    )
    sub_subject_id = fields.Many2one(
        string="Sub Subject",
        comodel_name="school_sub_subject",
        ondelete="restrict",
        help="Part of the subject the teacher teaches. Leave empty when "
        "the teacher teaches the whole subject.",
    )
    role = fields.Selection(
        string="Role",
        selection=[
            ("main", "Main"),
            ("assistant", "Assistant"),
        ],
        required=True,
        default="main",
        help="Role of the teacher in this subject. The main teacher "
        "gives the scores and owns the score sheet; an assistant "
        "teacher may only read it.",
    )
    weekly_hours = fields.Integer(
        string="Weekly Hours",
        help="Number of lesson hours (JP) the teacher teaches the "
        "subject in this homeroom per week.",
    )
    ended = fields.Boolean(
        string="Ended",
        readonly=True,
        copy=False,
        default=False,
        help="Set when an amendment ends the line. An ended line stays "
        "for the record but no longer counts for the weekly hours, "
        "the uniqueness checks, the score sheet choice and the copy "
        "of the assignment.",
    )
    score_sheet_ids = fields.One2many(
        string="Score Sheets",
        comodel_name="school_score_sheet",
        inverse_name="teaching_assignment_line_id",
        help="Score sheets that were created from this line.",
    )

    @api.depends("homeroom_id.grade_id", "study_group_id.grade_id")
    def _compute_grade_id(self):
        """Take the grade of the homeroom or of the study group."""
        for record in self:
            record.grade_id = (
                record.homeroom_id.grade_id or record.study_group_id.grade_id
            )

    @api.onchange("study_group_id")
    def onchange_subject_id(self):
        """Take the subject of the study group."""
        if self.study_group_id:
            self.subject_id = self.study_group_id.subject_id

    @api.onchange("study_group_id")
    def onchange_homeroom_id(self):
        """Clear the homeroom when a study group is chosen."""
        if self.study_group_id:
            self.homeroom_id = False

    @api.onchange("subject_id")
    def onchange_sub_subject_id(self):
        """Clear the sub subject of another subject."""
        if self.sub_subject_id.subject_id != self.subject_id:
            self.sub_subject_id = False

    @api.onchange("homeroom_id", "subject_id")
    def onchange_partial_group_warning(self):
        """Warn when part of the homeroom is in a study group of the subject.

        :return: a warning dict, or None
        """
        grouped, participants = self._get_homeroom_participants()
        if grouped and len(grouped) < len(participants):
            return {
                "warning": {
                    "title": _("Some students are in a study group"),
                    "message": _(
                        "Part of this homeroom takes the subject in a subject "
                        "class group."
                    ),
                }
            }
        return None

    def _get_homeroom_participants(self):
        """Return who of the homeroom takes the subject, and who is grouped.

        :return: the grouped choices and all choices of the subject of the
            open enrollments of the homeroom
        :rtype: tuple
        """
        self.ensure_one()
        model = self.env["school_enrollment_subject"].sudo()
        if not (self.homeroom_id and self.subject_id):
            return model, model
        choices = model.search(
            [
                ("enrollment_id.homeroom_id", "=", self.homeroom_id.id),
                ("enrollment_id.state", "=", "open"),
                ("subject_id", "=", self.subject_id.id),
                ("excluded", "=", False),
            ]
        )
        grouped = choices.filtered(
            lambda r: r.study_group_id and r.study_group_id.state != "cancel"
        )
        return grouped, choices

    def _get_sheet_key_domain(self):
        """Return the domain of the sheets of the class or group of the line.

        A line without a sub subject only matches sheets without one.

        :return: domain on the class group or subject class group and on
            the sub subject
        :rtype: list
        """
        self.ensure_one()
        if self.study_group_id:
            domain = [("study_group_id", "=", self.study_group_id.id)]
        else:
            domain = [
                ("grade_class_id", "=", self.grade_class_id.id),
                ("study_group_id", "=", False),
            ]
        return domain + [("sub_subject_id", "=", self.sub_subject_id.id)]

    def name_get(self):
        """Return the display name of the lines as the superuser.

        The name joins the teacher, the grade class and the subject.
        It is read as the superuser, so a user who may open a record
        that points at a line never gets an access error for the name,
        even when a record rule hides the line itself.

        :return: list of ``(id, name)`` tuples
        """
        result = []
        for record in self.sudo():
            name = "%s / %s / %s" % (
                record.teacher_id.name or "",
                record.grade_class_id.name or record.study_group_id.name or "",
                record.subject_id.name or "",
            )
            result.append((record.id, name))
        return result

    def _sync_draft_score_sheet(self):
        """Hand the draft score sheet of the main lines to their teacher.

        Only a line whose role is main is handled; an assistant line
        never writes. The draft score sheet that has the same academic
        term, grade class and subject as the line is given the teacher
        of the assignment and is linked to the line. When the teacher
        has a user account, the sheet is also made the responsible of
        that user, so the new teacher can open it through the record
        rule of the internal users. A teacher without a user account
        keeps the previous responsible, because the responsible is
        required and the save of the teaching assignment must not be
        refused. The sheets are found and written as the superuser,
        because a user of the teaching assignment may not write them.
        The employee and the user of the teacher are read as the
        superuser too, because a record rule of the employee, for
        example one per operating unit, may hide the employee of the
        teacher from a user of the teaching assignment.
        A line that is ended never takes a sheet. A sheet that belongs
        to an ended line is taken only by a main line of an assignment
        that is open, and then it may be draft or rejected; before
        that it stays with the previous teacher. A sheet that is
        confirmed or done is never touched.
        """
        sheet_model = self.env["school_score_sheet"].sudo()
        for record in self.filtered(lambda r: r.role == "main" and not r.ended):
            teacher = record.assignment_id.teacher_id
            user = teacher.sudo().employee_id.user_id
            sheets = sheet_model.search(
                [
                    ("state", "in", ["draft", "reject"]),
                    ("academic_term_id", "=", record.academic_term_id.id),
                    ("subject_id", "=", record.subject_id.id),
                ]
                + record._get_sheet_key_domain()
            )
            sheets = sheets.filtered(lambda s, r=record: r._can_take_sheet(s))
            sheets = sheets.filtered(
                lambda s, t=teacher, r=record, u=user: s.teacher_id != t
                or s.teaching_assignment_line_id != r
                or (u and s.user_id != u)
            )
            if sheets:
                vals = {
                    "teacher_id": teacher.id,
                    "teaching_assignment_line_id": record.id,
                }
                if user:
                    vals["user_id"] = user.id
                sheets.write(vals)

    def _can_take_sheet(self, sheet):
        """Tell whether the line may take over a score sheet.

        A draft sheet whose line is not ended is always taken. A
        sheet whose line is ended is taken only when this line belongs
        to an open assignment, and it may then be draft or rejected.
        A rejected sheet whose line is not ended is never taken.

        :param sheet: the ``school_score_sheet`` record, as superuser
        :return: True when the line takes the sheet
        :rtype: bool
        """
        self.ensure_one()
        if sheet.teaching_assignment_line_id.ended:
            return self.assignment_id.state == "open"
        return sheet.state == "draft"

    def _check_assignment_draft(self, assignments):
        """Refuse a change of lines whose assignment is not draft.

        The check is skipped when the context has
        ``bypass_addendum_lock``, which only the amendment of the
        teaching assignment sets after its approval.

        :param assignments: ``school_teaching_assignment`` records the
            lines belong to.
        :raises UserError: when one assignment is not in draft state.
        """
        if self.env.context.get("bypass_addendum_lock"):
            return
        for assignment in assignments.filtered(lambda r: r.state != "draft"):
            error_message = (
                _(
                    """
Document: School Teaching Assignment
Context: Change teaching assignment line
Database ID: %s
Problem: The lines can only be changed while the assignment is in draft state.
Solution: Restart the document before changing the lines
"""
                )
                % (assignment.id,)
            )
            raise UserError(error_message)

    @api.model_create_multi
    def create(self, vals_list):
        """Create the lines and sync the draft score sheet of main lines.

        The sync runs after the constraints, so a line that is refused
        never moves a score sheet. A line is refused when its
        assignment is not in draft state.

        :param list vals_list: values of the lines to create.
        :return: the created lines
        :rtype: recordset
        :raises UserError: when an assignment is not in draft state.
        """
        assignment_ids = [
            vals["assignment_id"] for vals in vals_list if vals.get("assignment_id")
        ]
        self._check_assignment_draft(
            self.env["school_teaching_assignment"].browse(assignment_ids)
        )
        records = super().create(vals_list)
        records._sync_draft_score_sheet()
        return records

    def write(self, vals):
        """Write the lines and sync the draft score sheet on a new main role.

        The sync runs only when the role is written, and only for the
        lines that are main after the write. A line is refused when its
        assignment is not in draft state.

        :param dict vals: values to write.
        :return: True
        :rtype: bool
        :raises UserError: when an assignment is not in draft state.
        """
        self._check_assignment_draft(self.mapped("assignment_id"))
        result = super().write(vals)
        if vals.get("role") == "main":
            self._sync_draft_score_sheet()
        return result

    def _has_active_score_sheet(self):
        """Tell whether a score sheet that is not cancelled uses the line.

        A score sheet uses the line when it has the same academic term,
        grade class and subject, whatever its teacher and whatever the
        role of the line. The sheets are searched as the superuser,
        because a user of the teaching assignment may not read them.

        :return: True when such a score sheet exists
        :rtype: bool
        """
        self.ensure_one()
        domain = [
            ("state", "!=", "cancel"),
            ("academic_term_id", "=", self.academic_term_id.id),
            ("subject_id", "=", self.subject_id.id),
        ] + self._get_sheet_key_domain()
        return bool(self.env["school_score_sheet"].sudo().search_count(domain))

    def _check_no_active_score_sheet(self, record_label):
        """Refuse to delete when a score sheet that is not cancelled exists.

        :param str record_label: name of the deleted record, shown in
            the ``Context`` line of the error message. It is not named
            ``context`` so that ``_()`` does not read it as the
            environment context when it looks up the language.
        :raises UserError: when a line has a score sheet that is not
            cancelled for the same term, grade class and subject.
        """
        for record in self:
            if record._has_active_score_sheet():
                error_message = (
                    _(
                        """
Context: Delete %s
Database ID: %s
Problem: A score sheet that is not cancelled exists for this term, class and subject.
Solution: Cancel or delete the score sheet first
"""
                    )
                    % (record_label, record.id)
                )
                raise UserError(error_message)

    def unlink(self):
        """Delete the lines and release the cancelled score sheets.

        A line is refused when a score sheet that is not cancelled
        exists for its academic term, grade class and subject. The
        cancelled score sheets that point at the lines lose that link,
        so the deletion is not blocked by the foreign key.

        :return: True
        :rtype: bool
        :raises UserError: when a line has a score sheet that is not
            cancelled, or its assignment is not in draft state.
        """
        self._check_assignment_draft(self.mapped("assignment_id"))
        self._check_no_active_score_sheet(_("teaching assignment line"))
        sheets = (
            self.env["school_score_sheet"]
            .sudo()
            .search([("teaching_assignment_line_id", "in", self.ids)])
        )
        sheets.write({"teaching_assignment_line_id": False})
        return super().unlink()

    @api.constrains("sub_subject_id", "subject_id")
    def _check_sub_subject(self):
        """Check that the sub subject belongs to the subject.

        :raises ValidationError: when the subjects differ.
        """
        for record in self.filtered("sub_subject_id"):
            if record.sub_subject_id.subject_id != record.subject_id:
                record._raise_line_error(
                    _("The sub subject does not belong to the subject."),
                    _("Choose a sub subject of the subject"),
                )

    @api.constrains("homeroom_id", "study_group_id", "subject_id")
    def _check_class_or_group(self):
        """Check that a line has a homeroom or a study group, not both.

        :raises ValidationError: when both or neither are set, the subject
            differs from the subject of the group, or the whole homeroom
            takes the subject in study groups.
        """
        for record in self:
            if bool(record.homeroom_id) == bool(record.study_group_id):
                record._raise_line_error(
                    _("A line needs a Class Group or a Subject Class Group."),
                    _("Choose exactly one of the two"),
                )
            group = record.study_group_id
            if group and record.subject_id != group.subject_id:
                record._raise_line_error(
                    _("The subject differs from the subject of the group."),
                    _("Use the subject of the group"),
                )
            grouped, participants = record._get_homeroom_participants()
            if participants and grouped == participants:
                record._raise_line_error(
                    _(
                        "Every student of the homeroom takes this subject in a "
                        "subject class group."
                    ),
                    _("Add the line for the group instead"),
                )

    def _raise_line_error(self, problem, solution):
        """Raise the error of an invalid line.

        :param str problem: translated sentence saying what is wrong.
        :param str solution: translated sentence saying how to fix it.
        :raises ValidationError: always.
        """
        self.ensure_one()
        error_message = (
            _(
                """
Context: Save teaching assignment line
Database ID: %s
Problem: %s
Solution: %s
"""
            )
            % (self.id, problem, solution)
        )
        raise ValidationError(error_message)

    @api.constrains(
        "role",
        "homeroom_id",
        "study_group_id",
        "subject_id",
        "sub_subject_id",
        "academic_term_id",
        "ended",
    )
    def _check_unique_main_teacher(self):
        """Check that a sub subject of a homeroom has one main teacher.

        A main line without a sub subject stands for the whole subject,
        so it clashes with every other main line of the homeroom or
        group, subject and term. A main line with a sub subject clashes
        with a main line of the same sub subject or without one. Lines
        of a terminated assignment and ended lines are ignored, on both
        sides of the comparison.

        :raises ValidationError: when another main line clashes.
        """
        for record in self:
            if record.role != "main" or record.ended:
                continue
            if record.assignment_id.state == "terminate":
                continue
            domain = [
                ("id", "!=", record.id),
                ("role", "=", "main"),
                ("homeroom_id", "=", record.homeroom_id.id),
                ("study_group_id", "=", record.study_group_id.id),
                ("subject_id", "=", record.subject_id.id),
                ("academic_term_id", "=", record.academic_term_id.id),
                ("assignment_id.state", "!=", "terminate"),
                ("ended", "=", False),
            ]
            if record.sub_subject_id:
                domain += [
                    "|",
                    ("sub_subject_id", "=", record.sub_subject_id.id),
                    ("sub_subject_id", "=", False),
                ]
            if self.sudo().search_count(domain):
                error_message = (
                    _(
                        """
Context: Save teaching assignment line
Database ID: %s
Problem: This subject of the homeroom already has a main teacher in this term.
Solution: Set the role to assistant, or change the line of the other teacher
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains(
        "teacher_id",
        "homeroom_id",
        "study_group_id",
        "subject_id",
        "sub_subject_id",
        "ended",
    )
    def _check_unique_teacher_subject(self):
        """Check that a teacher teaches a sub subject of a homeroom once.

        Lines of a terminated assignment and ended lines are ignored,
        on both sides of the comparison. A line without a sub subject
        stands for the whole subject.

        :raises ValidationError: when the same teacher has another line
            for the same homeroom, subject and sub subject.
        """
        for record in self:
            if record.ended or record.assignment_id.state == "terminate":
                continue
            domain = [
                ("id", "!=", record.id),
                ("teacher_id", "=", record.teacher_id.id),
                ("homeroom_id", "=", record.homeroom_id.id),
                ("study_group_id", "=", record.study_group_id.id),
                ("subject_id", "=", record.subject_id.id),
                ("sub_subject_id", "=", record.sub_subject_id.id),
                ("assignment_id.state", "!=", "terminate"),
                ("ended", "=", False),
            ]
            if self.sudo().search_count(domain):
                record._raise_line_error(
                    _("This teacher already teaches this subject in this homeroom."),
                    _("Edit the existing line instead of adding a new one"),
                )

    @api.constrains("subject_id", "grade_id")
    def _check_subject_grade(self):
        """Check that the subject is taught in the grade of the homeroom.

        :raises ValidationError: when the grades of the subject do not
            include the grade of the homeroom.
        """
        for record in self.filtered("homeroom_id"):
            if record.grade_id not in record.subject_id.grade_ids:
                error_message = (
                    _(
                        """
Context: Save teaching assignment line
Database ID: %s
Problem: The subject is not taught in the grade of the homeroom.
Solution: Choose a subject that is taught in the grade of the homeroom
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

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
                "teacher_id.name",
                "grade_class_id.name",
                "study_group_id.name",
                "subject_id.name",
            ],
            name,
            args,
            operator,
            limit,
            name_get_uid,
        )
