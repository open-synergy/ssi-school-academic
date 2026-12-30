# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from datetime import date as datetime_date

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.osv import expression

from odoo.addons.ssi_decorator import ssi_decorator


class SchoolScoreSheet(models.Model):
    """Represents the scores a teacher gives for one subject.

    A score sheet is a transaction document for one subject, one grade
    class and one academic term. The teacher generates the lines from
    the open enrollments of the class: one line per enrollment and per
    active score component. The teacher then fills in the scores, and
    the sheet becomes final once it is confirmed and approved. The
    teacher can lock each score column once its scores are final; the
    scores of the locked columns are the source of the final report
    card score, so the report card does not wait for the sheet to be
    done. A sheet can only be confirmed when every column that has
    lines is locked. Scores may only be entered for enrollments that
    are open.
    The scores are entered in a student by component grid, which asks
    this model for its calculated columns and for the minimum score.
    The sheet also has one student row per enrollment, for every
    subject: the activity photos and, for a subject that is entered
    directly, the predicate and the description. The report card copies
    them when its scores are computed.
    A sheet may be for one sub subject of its subject, filled by the
    teacher of that sub subject.
    """

    _name = "school_score_sheet"
    _inherit = [
        "mixin.transaction_cancel",
        "mixin.transaction_done",
        "mixin.transaction_confirm",
    ]
    _description = "School Score Sheet"
    _order = "date desc, id desc"

    # Multiple Approval Attribute
    _approval_from_state = "draft"
    _approval_to_state = "done"
    _approval_state = "confirm"
    _after_approved_method = "action_done"

    # Attributes related to add element on view automatically
    _automatically_insert_view_element = True
    _automatically_insert_done_policy_fields = False
    _automatically_insert_done_button = False

    _statusbar_visible_label = "draft,confirm,done"
    _policy_field_order = [
        "confirm_ok",
        "approve_ok",
        "reject_ok",
        "restart_approval_ok",
        "cancel_ok",
        "restart_ok",
        "done_ok",
        "manual_number_ok",
        "lock_column_ok",
        "unlock_column_ok",
    ]
    _header_button_order = [
        "action_confirm",
        "action_approve_approval",
        "action_reject_approval",
        "%(ssi_transaction_cancel_mixin.base_select_cancel_reason_action)d",
        "action_restart",
    ]

    # Attributes related to add element on search view automatically
    _state_filter_order = [
        "dom_draft",
        "dom_confirm",
        "dom_reject",
        "dom_done",
        "dom_cancel",
    ]

    # Sequence attribute
    _create_sequence_state = "done"

    # Redeclare the state selection so that the translation entries of
    # the state values belong to this module. The values and labels are
    # identical with the mixins, only the module is recorded.
    state = fields.Selection(
        selection_add=[
            ("draft", "Draft"),
            ("confirm", "Waiting for Approval"),
            ("reject", "Rejected"),
            ("done", "Done"),
            ("cancel", "Cancelled"),
        ],
        ondelete={
            "confirm": "set default",
            "reject": "set default",
            "done": "set default",
            "cancel": "set default",
        },
    )

    date = fields.Date(
        string="Date",
        default=lambda r: datetime_date.today(),
        required=True,
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="Date of this score sheet. It is also the date the "
        "document number is generated from.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        required=True,
        ondelete="restrict",
        default=lambda self: self._default_academic_term_id(),
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="Academic term the scores belong to. Only enrollments of "
        "this term are offered when the lines are generated.",
    )
    academic_year_id = fields.Many2one(
        string="Academic Year",
        comodel_name="school_academic_year",
        related="academic_term_id.year_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Academic year of the selected Academic Term.",
    )
    grade_class_id = fields.Many2one(
        string="Grade Class",
        comodel_name="school_grade_class",
        ondelete="restrict",
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="Grade class the scores are given to. Only enrollments of "
        "this class are offered when the lines are generated.",
    )
    study_group_id = fields.Many2one(
        string="Subject Class Group",
        comodel_name="school_study_group",
        ondelete="restrict",
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        domain="[('state', '!=', 'cancel'), ('academic_term_id', '=', "
        "academic_term_id)]",
        help="Subject class group the scores are given to. A sheet has "
        "either a Grade Class or a Subject Class Group.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        compute="_compute_grade_id",
        store=True,
        compute_sudo=True,
        help="Grade of the selected Grade Class. It decides which "
        "subjects can be chosen.",
    )
    subject_id = fields.Many2one(
        string="Subject",
        comodel_name="school_subject",
        required=True,
        ondelete="restrict",
        readonly=True,
        domain="[('grade_ids', '=', grade_id)]",
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="Subject the scores are given for. Only subjects taught "
        "in the Grade of the Grade Class can be chosen.",
    )
    sub_subject_id = fields.Many2one(
        string="Sub Subject",
        comodel_name="school_sub_subject",
        ondelete="restrict",
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        domain="[('subject_id', '=', subject_id)]",
        help="Part of the subject the scores are given for. Leave empty "
        "when the sheet covers the whole subject.",
    )
    teacher_id = fields.Many2one(
        string="Teacher",
        comodel_name="school_teacher",
        required=True,
        ondelete="restrict",
        default=lambda self: self._default_teacher_id(),
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="Teacher who gives the scores of this sheet.",
    )
    teaching_assignment_line_id = fields.Many2one(
        string="Teaching Assignment Line",
        comodel_name="school_teaching_assignment_line",
        ondelete="restrict",
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="Main line of the teaching assignment this score sheet "
        "was made for. It is optional: a score sheet without it works "
        "as before. Choosing it fills the term, class, subject and "
        "teacher.",
    )
    allowed_teaching_assignment_line_ids = fields.Many2many(
        string="Allowed Teaching Assignment Lines",
        comodel_name="school_teaching_assignment_line",
        compute="_compute_allowed_teaching_assignment",
        store=False,
        compute_sudo=True,
        help="Main lines of the teaching assignment of the logged in "
        "teacher in the academic term of the sheet. It is empty for a "
        "user who is not a teacher or has no line in the term.",
    )
    allowed_enrollment_ids = fields.Many2many(
        string="Allowed Enrollments",
        comodel_name="school_enrollment",
        compute="_compute_allowed_enrollment_ids",
        compute_sudo=True,
        help="Enrollments that can get a line on the sheet.",
    )
    allowed_grade_class_ids = fields.Many2many(
        string="Allowed Grade Classes",
        comodel_name="school_grade_class",
        compute="_compute_allowed_teaching_assignment",
        store=False,
        compute_sudo=True,
        help="Grade classes that can be chosen. They are the classes "
        "of the allowed lines, or every grade class when there is no "
        "allowed line.",
    )
    allowed_subject_ids = fields.Many2many(
        string="Allowed Subjects",
        comodel_name="school_subject",
        compute="_compute_allowed_teaching_assignment",
        store=False,
        compute_sudo=True,
        help="Subjects that can be chosen. They are the subjects of "
        "the allowed lines of the chosen class, or every subject when "
        "there is no allowed line.",
    )
    assistant_user_ids = fields.Many2many(
        string="Assistant Users",
        comodel_name="res.users",
        compute="_compute_assistant_user_ids",
        search="_search_assistant_user_ids",
        store=False,
        compute_sudo=True,
        help="Users of the assistant teachers of the term, class and "
        "subject of the sheet. They may read the sheet, nothing else.",
    )
    line_ids = fields.One2many(
        string="Lines",
        comodel_name="school_score_sheet_line",
        inverse_name="sheet_id",
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="Score lines, one per enrollment and per score component.",
    )
    is_direct_input = fields.Boolean(
        string="Direct Input",
        related="subject_id.direct_input",
        readonly=True,
        help="Ticked when the subject is entered directly: the sheet "
        "has no score lines, and the teacher chooses the predicate and "
        "writes the description of each student instead.",
    )
    student_line_ids = fields.One2many(
        string="Students",
        comodel_name="school_score_sheet_student",
        inverse_name="sheet_id",
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="One row per student of the class, for every subject: the "
        "activity photos with a caption each and, for a subject that is "
        "entered directly, the predicate and the description.",
    )
    photo_slot_count = fields.Integer(
        string="Activity Photo Slots",
        compute="_compute_photo_slot_count",
        store=False,
        compute_sudo=True,
        help="Number of activity photos a student row may hold. It is "
        "the highest slot count of the active report card types that "
        "apply to the grade of the sheet. 0 means no photos.",
    )
    component_ids = fields.One2many(
        string="Components",
        comodel_name="school_score_sheet_component",
        inverse_name="sheet_id",
        domain=[("component_id.category", "in", ["daily_test", "assignment"])],
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="Daily tests and assignments of this sheet, each with the "
        "learning objectives (TP) it measures.",
    )
    column_ids = fields.One2many(
        string="Columns",
        comodel_name="school_score_sheet_component",
        inverse_name="sheet_id",
        readonly=True,
        help="Score columns of this sheet, one per score component "
        "that has lines, of any category. A column is locked and "
        "unlocked here.",
    )
    generate_lines_ok = fields.Boolean(
        string="Can Generate Lines",
        compute="_compute_policy",
        store=False,
        compute_sudo=True,
        help="Policy that determines whether the Generate Lines " "button is visible.",
    )
    lock_column_ok = fields.Boolean(
        string="Can Lock Column",
        compute="_compute_policy",
        store=False,
        compute_sudo=True,
        help="Policy that determines whether the Lock Column button " "is visible.",
    )
    unlock_column_ok = fields.Boolean(
        string="Can Unlock Column",
        compute="_compute_policy",
        store=False,
        compute_sudo=True,
        help="Policy that determines whether the Unlock Column button " "is visible.",
    )
    minimum_score = fields.Float(
        string="Minimum Score",
        compute="_compute_minimum_score",
        store=False,
        compute_sudo=True,
        help="Minimum score (KKM) of the subject on the grade of the "
        "class. It is 0 when the subject has no minimum score for that "
        "grade. The score grid shows a score below it in red.",
    )

    @api.model
    def _default_academic_term_id(self):
        """Return the first academic term that is on progress.

        :return: a ``school_academic_term`` record, empty when no term
            is on progress
        """
        return self.env["school_teaching_assignment"]._default_academic_term_id()

    @api.model
    def _default_teacher_id(self):
        """Return the teacher of the logged in user.

        The employee of the user is read as the superuser, because a
        teacher may not read the employee records.

        :return: a ``school_teacher`` record, empty when the user is
            not a teacher
        """
        return self._get_current_teacher()

    @api.model
    def _get_current_teacher(self):
        """Return the teacher record of the logged in user.

        Extension point.

        :return: a ``school_teacher`` record, empty when the user has
            no employee, or the employee is not a teacher
        """
        return self.env.user.sudo().employee_id.teacher_id

    def _get_teaching_assignment_line_criteria(self, teacher):
        """Return the domain of the lines a teacher may make sheets for.

        Extension point: the main lines of the teacher in the academic
        term of the sheet, without the lines that are ended.

        :param teacher: the ``school_teacher`` record
        :return: domain for ``school_teaching_assignment_line``
        """
        self.ensure_one()
        return [
            ("role", "=", "main"),
            ("teacher_id", "=", teacher.id),
            ("academic_term_id", "=", self.academic_term_id.id),
            ("ended", "=", False),
        ]

    def _get_allowed_teaching_assignment_lines(self):
        """Return the main lines of the logged in teacher in the term.

        :return: a ``school_teaching_assignment_line`` recordset, empty
            when the user is not a teacher or has no line in the term
        """
        self.ensure_one()
        lines = self.env["school_teaching_assignment_line"]
        teacher = self._get_current_teacher()
        if teacher and self.academic_term_id:
            lines = lines.sudo().search(
                self._get_teaching_assignment_line_criteria(teacher)
            )
        return lines

    @api.depends("grade_class_id.grade_id", "study_group_id.grade_id")
    def _compute_grade_id(self):
        """Take the grade of the grade class or of the study group."""
        for record in self:
            record.grade_id = (
                record.grade_class_id.grade_id or record.study_group_id.grade_id
            )

    def _line_matches_sheet(self, line):
        """Tell whether a teaching line is of the class or group of the sheet.

        :param line: a ``school_teaching_assignment_line``
        :return: True when the line fits
        :rtype: bool
        """
        self.ensure_one()
        if self.study_group_id:
            return line.study_group_id == self.study_group_id
        return not line.study_group_id and line.grade_class_id == self.grade_class_id

    @api.depends(
        "academic_term_id",
        "grade_class_id",
        "study_group_id",
    )
    def _compute_allowed_teaching_assignment(self):
        """Compute the lines, classes and subjects the user may pick.

        The result depends on the logged in user too, which is why the
        fields are not stored. When the user has main lines in the term,
        the classes are the classes of those lines and the subjects are
        the subjects of the lines of the chosen class. When there is no
        such line, every class and every subject stays available, so an
        administrator or a teacher without a line is not restricted.
        """
        for record in self:
            lines = record._get_allowed_teaching_assignment_lines()
            classes = lines.mapped("grade_class_id")
            subject_lines = lines
            if record.grade_class_id or record.study_group_id:
                subject_lines = lines.filtered(record._line_matches_sheet)
            subjects = subject_lines.mapped("subject_id")
            if not lines:
                classes = self.env["school_grade_class"].sudo().search([])
                subjects = self.env["school_subject"].sudo().search([])
            record.allowed_teaching_assignment_line_ids = lines
            record.allowed_grade_class_ids = classes
            record.allowed_subject_ids = subjects

    @api.depends(
        "academic_term_id",
        "grade_class_id",
        "study_group_id",
        "subject_id",
        "sub_subject_id",
    )
    def _compute_assistant_user_ids(self):
        """Compute the users of the assistant teachers of the sheet.

        Only the assistant lines of the sub subject of the sheet count.
        A sheet without a sub subject takes the lines without one. The
        lines that are ended are skipped.
        """
        for record in self:
            result = self.env["res.users"]
            lines = (
                self.env["school_teaching_assignment_line"]
                .sudo()
                .search(
                    [
                        ("role", "=", "assistant"),
                        ("academic_term_id", "=", record.academic_term_id.id),
                        ("subject_id", "=", record.subject_id.id),
                        ("sub_subject_id", "=", record.sub_subject_id.id),
                        ("ended", "=", False),
                    ]
                )
                .filtered(record._line_matches_sheet)
            )
            if lines:
                result = lines.mapped("teacher_id.employee_id.user_id")
            record.assistant_user_ids = result

    @api.model
    def _search_assistant_user_ids(self, operator, value):
        """Search the sheets an assistant teacher may read.

        Used by the record rule of the assistant teachers. The sheets
        are found from the assistant lines of the given users, matched
        on academic term, grade class and subject, and the lines that
        are ended are skipped. Only the operators
        ``in``, ``=``, ``not in`` and ``!=`` are supported.

        :param operator: search operator on ``assistant_user_ids``
        :param value: a user id, or a list of user ids
        :return: domain on ``id`` of ``school_score_sheet``
        :raises UserError: when the operator is not supported.
        """
        if operator not in ("in", "=", "not in", "!="):
            error_message = (
                _(
                    """
Context: Search score sheet by assistant user
Database ID: -
Problem: The operator %s is not supported on assistant users.
Solution: Search with the operator in, =, not in or !=
"""
                )
                % (operator,)
            )
            raise UserError(error_message)
        user_ids = value if isinstance(value, (list, tuple)) else [value]
        lines = (
            self.env["school_teaching_assignment_line"]
            .sudo()
            .search(
                [
                    ("role", "=", "assistant"),
                    ("teacher_id.employee_id.user_id", "in", user_ids),
                    ("ended", "=", False),
                ]
            )
        )
        domains = [
            [
                ("academic_term_id", "=", line.academic_term_id.id),
                ("subject_id", "=", line.subject_id.id),
            ]
            + line._get_sheet_key_domain()
            for line in lines
        ]
        sheet_ids = []
        if domains:
            sheet_ids = self.sudo().search(expression.OR(domains)).ids
        result_operator = "in" if operator in ("in", "=") else "not in"
        return [("id", result_operator, sheet_ids)]

    @api.onchange("teaching_assignment_line_id")
    def onchange_academic_term_id(self):
        """Fill the academic term from the chosen teaching assignment line.

        The line is read as the superuser, because a user may be
        hidden from the lines of other teachers.
        """
        if self.teaching_assignment_line_id:
            self.academic_term_id = (
                self.teaching_assignment_line_id.sudo().academic_term_id
            )

    @api.onchange("teaching_assignment_line_id")
    def onchange_grade_class_id(self):
        """Fill the grade class from the chosen teaching assignment line.

        The line is read as the superuser, because a user may be
        hidden from the lines of other teachers.
        """
        if self.teaching_assignment_line_id:
            self.grade_class_id = self.teaching_assignment_line_id.sudo().grade_class_id

    @api.onchange("teaching_assignment_line_id")
    def onchange_study_group_id(self):
        """Fill the study group from the chosen teaching assignment line.

        The line is read as the superuser, because a user may be
        hidden from the lines of other teachers.
        """
        if self.teaching_assignment_line_id:
            self.study_group_id = self.teaching_assignment_line_id.sudo().study_group_id

    @api.onchange("teaching_assignment_line_id")
    def onchange_teacher_id(self):
        """Fill the teacher from the chosen teaching assignment line.

        The line is read as the superuser, because a user may be
        hidden from the lines of other teachers.
        """
        if self.teaching_assignment_line_id:
            self.teacher_id = self.teaching_assignment_line_id.sudo().teacher_id

    @api.onchange(
        "teaching_assignment_line_id",
        "academic_term_id",
        "grade_class_id",
        "study_group_id",
    )
    def onchange_subject_id(self):
        """Fill the subject from the line, or from the only allowed one.

        The subject of the chosen line is taken. Without a line, the
        subject is taken when the logged in teacher has exactly one main
        line in the chosen class, and it is cleared when the current
        subject is not among the allowed ones.
        """
        line = self.teaching_assignment_line_id.sudo()
        if line:
            self.subject_id = line.subject_id
            return
        if self.study_group_id:
            self.subject_id = self.study_group_id.subject_id
            return
        lines = self._get_allowed_teaching_assignment_lines().filtered(
            self._line_matches_sheet
        )
        if len(lines) == 1:
            self.subject_id = lines.subject_id
        elif lines and self.subject_id not in lines.mapped("subject_id"):
            self.subject_id = False

    @api.onchange("teaching_assignment_line_id")
    def onchange_sub_subject_id(self):
        """Fill the sub subject from the chosen teaching assignment line.

        The line is read as the superuser, because a user may be
        hidden from the lines of other teachers.
        """
        if self.teaching_assignment_line_id:
            line = self.teaching_assignment_line_id.sudo()
            self.sub_subject_id = line.sub_subject_id

    @api.onchange("grade_class_id", "study_group_id")
    def onchange_teaching_assignment_line_id(self):
        """Fill the line from the only allowed one of the chosen class.

        The current line is kept when it still fits the chosen class.
        Otherwise the line is the only main line of the logged in
        teacher in the chosen class, or empty when there are several or
        none.
        """
        line = self.teaching_assignment_line_id.sudo()
        if line and self._line_matches_sheet(line):
            return
        result = False
        lines = self._get_allowed_teaching_assignment_lines().filtered(
            self._line_matches_sheet
        )
        if len(lines) == 1:
            result = lines
        self.teaching_assignment_line_id = result

    @api.depends("grade_id")
    def _compute_photo_slot_count(self):
        """Compute the activity photo slots of the sheet.

        Asks the report card type for the slots of the grade of the
        sheet, so the limit follows the type configuration.
        """
        type_model = self.env["school_report_card_type"]
        for record in self:
            record.photo_slot_count = type_model._get_photo_slot_count(record.grade_id)

    @api.depends(
        "subject_id",
        "grade_id",
        "subject_id.minimum_score_ids.grade_id",
        "subject_id.minimum_score_ids.minimum_score",
    )
    def _compute_minimum_score(self):
        """Compute the minimum score of the subject on the grade.

        Looks for the minimum score line of the subject that belongs to
        the grade of the sheet; 0 when there is none.
        """
        for record in self:
            result = 0.0
            for line in record.subject_id.minimum_score_ids:
                if line.grade_id == record.grade_id:
                    result = line.minimum_score
            record.minimum_score = result

    @api.constrains("grade_class_id", "study_group_id", "subject_id")
    def _check_class_or_group(self):
        """Check that a sheet has a grade class or a study group, not both.

        :raises ValidationError: when both or neither are set, or the
            subject differs from the subject of the group.
        """
        for record in self:
            group = record.study_group_id
            if bool(record.grade_class_id) == bool(group) or (
                group and group.subject_id != record.subject_id
            ):
                error_message = (
                    _(
                        """
Context: Save score sheet
Database ID: %s
Problem: A sheet needs a Grade Class or a Subject Class Group with its subject.
Solution: Choose exactly one of the two
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("sub_subject_id", "subject_id", "teaching_assignment_line_id")
    def _check_sub_subject(self):
        """Check the sub subject against the subject and the line.

        :raises ValidationError: when the sub subject belongs to another
            subject, or differs from the sub subject of the teaching
            assignment line of the sheet.
        """
        for record in self:
            sub_subject = record.sub_subject_id
            line = record.teaching_assignment_line_id.sudo()
            wrong_subject = sub_subject and sub_subject.subject_id != record.subject_id
            wrong_line = line and line.sub_subject_id != sub_subject
            if wrong_subject or wrong_line:
                error_message = (
                    _(
                        """
Context: Save score sheet
Database ID: %s
Problem: The sub subject does not match the subject or the teaching assignment line.
Solution: Choose the sub subject of the line, or one of the subject of the sheet
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("sub_subject_id")
    def _check_component_sub_subject(self):
        """Check the column objectives again after a sub subject change.

        :raises ValidationError: when an objective of a column is outside
            the scope of the sheet.
        """
        for record in self:
            record.component_ids._check_objective_scope()

    @api.constrains(
        "academic_term_id",
        "grade_class_id",
        "study_group_id",
        "subject_id",
        "sub_subject_id",
        "state",
    )
    def _check_unique_sheet(self):
        """Check that only one live sheet exists per sub subject.

        A sheet without a sub subject stands for the whole subject, so
        it clashes with every sheet that is not cancelled for the same
        term, class or group and subject. A sheet with a sub subject
        clashes with a sheet of the same sub subject or without one.

        :raises ValidationError: when another sheet clashes.
        """
        for record in self:
            if record.state == "cancel":
                continue
            domain = [
                ("id", "!=", record.id),
                ("state", "!=", "cancel"),
                ("academic_term_id", "=", record.academic_term_id.id),
                ("grade_class_id", "=", record.grade_class_id.id),
                ("study_group_id", "=", record.study_group_id.id),
                ("subject_id", "=", record.subject_id.id),
            ]
            if record.sub_subject_id:
                domain += [
                    "|",
                    ("sub_subject_id", "=", record.sub_subject_id.id),
                    ("sub_subject_id", "=", False),
                ]
            if self.search_count(domain):
                error_message = (
                    _(
                        """
Context: Save score sheet
Database ID: %s
Problem: A score sheet already exists for this subject, class, and term.
Solution: Open the existing score sheet, or cancel it before creating a new one
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains(
        "subject_id",
        "grade_class_id",
        "academic_term_id",
    )
    def _check_component_objectives(self):
        """Check the objectives of the components after a scope change.

        The learning objectives chosen on the components must belong to
        the subject, grade and academic term of the sheet, so they are
        checked again when one of those changes.

        :raises ValidationError: when an objective of a component is
            outside the new scope of the sheet.
        """
        for record in self:
            record.component_ids._check_objective_scope()

    @api.model_create_multi
    def create(self, vals_list):
        """Create sheets and add the column record of each component.

        The lines and the components written with the new sheet are
        created first, without the column records the lines would add
        one by one, so a component given in the same values is not
        created twice. The missing column records are added at the end.

        :param list vals_list: values of the sheets to create.
        :return: the new sheets.
        :rtype: recordset of ``school_score_sheet``
        """
        skipping = self.with_context(skip_column_upsert=True)
        records = super(SchoolScoreSheet, skipping).create(vals_list)
        records = records.with_context(skip_column_upsert=False)
        records._upsert_component_records()
        return records

    def action_generate_lines(self):
        """Fill the lines from the open enrollments of the class.

        Replaces every line of the sheet with one line per open
        enrollment and per active score component, and adds a column
        record for each score component that has none yet. A subject
        that is entered directly gets no score line. Every open
        enrollment also gets a student row when it has none. It is
        refused while a column is locked. The button is shown
        according to the ``generate_lines_ok`` policy.

        :return: nothing
        """
        for record in self.sudo():
            record._generate_lines()

    def _generate_lines(self):
        """Replace the lines with enrollment by component lines.

        :raises UserError: when the sheet is not in draft state, or a
            column is locked.
        :return: nothing
        """
        self.ensure_one()
        if self.state != "draft":
            error_message = (
                _(
                    """
Document Type: %s
Context: Generate lines
Database ID: %s
Problem: Lines can only be generated in draft state
Solution: Restart the document before generating the lines
"""
                )
                % (self._description, self.id)
            )
            raise UserError(error_message)
        if self.column_ids.filtered("is_locked"):
            error_message = (
                _(
                    """
Document Type: %s
Context: Generate lines
Database ID: %s
Problem: Lines cannot be generated while a column is locked
Solution: Unlock every column before generating the lines
"""
                )
                % (self._description, self.id)
            )
            raise UserError(error_message)
        self.line_ids.unlink()
        enrollments = self.env["school_enrollment"].search(
            self._get_enrollment_domain()
        )
        components = self.env["school_score_component"].search(
            self._get_component_domain(), order="sequence, id"
        )
        if self.is_direct_input:
            components = components.browse()
        values = []
        for enrollment in enrollments:
            for component in components:
                values.append(self._prepare_line_values(enrollment, component))
        self.env["school_score_sheet_line"].create(values)
        self._upsert_component_records()
        self._upsert_student_lines()

    def action_fill_from_assessment_journal(self):
        """Fill the description of every student row from the journal.

        Runs the compose action of each student row of the sheet. The
        description of a row that has journal lines is replaced; the
        rows without journal lines are kept. The button is shown while
        the sheet is draft and its subject is entered directly.

        :return: nothing
        """
        for record in self.sudo():
            record._fill_from_assessment_journal()

    def _fill_from_assessment_journal(self):
        """Compose the narrative of each student row of the sheet.

        :raises UserError: when a row cannot be composed, see
            ``school_score_sheet_student._compose_journal_narrative``.
        :return: nothing
        """
        self.ensure_one()
        for student_line in self.student_line_ids:
            student_line._compose_journal_narrative()

    def _upsert_student_lines(self):
        """Add the student rows of the enrollments that have none.

        A row is added for each enrollment taken by
        ``_get_enrollment_domain`` that has no row on the sheet yet.
        The rows that exist are kept as they are, with their photos,
        predicate and description, so generating the lines again never
        removes what the teacher entered.

        :return: nothing
        """
        for record in self:
            enrollments = self.env["school_enrollment"].search(
                record._get_enrollment_domain()
            )
            existing = record.student_line_ids.mapped("enrollment_id")
            self.env["school_score_sheet_student"].create(
                [
                    {"sheet_id": record.id, "enrollment_id": enrollment.id}
                    for enrollment in enrollments - existing
                ]
            )

    def _upsert_component_records(self):
        """Add a column record for each component that has lines.

        Every score component that has a line on the sheet gets one
        record, of any category, so a column can always be locked.
        Components that already have a record keep it, with the lock and
        the learning objectives chosen on it, so generating the lines
        again never removes a choice.

        :return: nothing
        """
        for record in self:
            lines = self.env["school_score_sheet_line"].search(
                [("sheet_id", "=", record.id)]
            )
            existing = self.env["school_score_sheet_component"].search(
                [("sheet_id", "=", record.id)]
            )
            missing = lines.mapped("component_id") - existing.mapped("component_id")
            self.env["school_score_sheet_component"].create(
                [
                    {"sheet_id": record.id, "component_id": component.id}
                    for component in missing.sorted(lambda c: (c.sequence, c.id))
                ]
            )
            record.invalidate_cache(["column_ids", "component_ids"])

    def _get_objective_component_domain(self):
        """Return the domain of the components that get a TP choice.

        Extension point: the active daily tests and assignments. The
        mid-term and final exams are not linked to learning objectives.

        :return: domain for ``school_score_component``
        """
        self.ensure_one()
        return self._get_component_domain() + [
            ("category", "in", ["daily_test", "assignment"]),
        ]

    @api.depends(
        "grade_class_id",
        "study_group_id",
        "study_group_id.member_ids.excluded",
        "academic_term_id",
        "subject_id",
    )
    def _compute_allowed_enrollment_ids(self):
        """Take the enrollments that can get a score on the sheet."""
        for record in self:
            result = self.env["school_enrollment"]
            if record.academic_term_id:
                result = result.search(record._get_enrollment_domain())
            record.allowed_enrollment_ids = result

    def _get_enrollment_domain(self):
        """Return the domain of the enrollments that get a line.

        Extension point: only open enrollments of the same grade class
        and academic term as the sheet are taken.

        :return: domain for ``school_enrollment``
        """
        self.ensure_one()
        if self.study_group_id:
            members = self.study_group_id.sudo().member_ids.filtered(
                lambda r: not r.excluded
            )
            return [
                ("state", "=", "open"),
                ("id", "in", members.mapped("enrollment_id").ids),
                ("academic_term_id", "=", self.academic_term_id.id),
            ]
        result = [
            ("state", "=", "open"),
            ("grade_class_id", "=", self.grade_class_id.id),
            ("academic_term_id", "=", self.academic_term_id.id),
        ]
        excluded = self._get_excluded_class_enrollments(result)
        if excluded:
            result.append(("id", "not in", excluded.ids))
        return result

    def _get_excluded_class_enrollments(self, domain):
        """Return the enrollments of the class that do not take the subject.

        Those are the ones that are in a study group of the subject, and
        those whose curriculum has the subject in a choice category they
        did not choose it from.

        :param list domain: domain of the enrollments of the class.
        :return: enrollments that get no line
        :rtype: recordset of ``school_enrollment``
        """
        self.ensure_one()
        enrollments = self.env["school_enrollment"].sudo().search(domain)
        return enrollments.filtered(
            lambda r: self.subject_id in r._get_unchosen_subjects()
            or r.subject_choice_ids.filtered(
                lambda c: c.subject_id == self.subject_id
                and c.study_group_id
                and c.study_group_id.state != "cancel"
            )
        )

    def _get_component_domain(self):
        """Return the domain of the score components that get a line.

        Extension point: only active score components are taken.

        :return: domain for ``school_score_component``
        """
        self.ensure_one()
        return [("active", "=", True)]

    def _prepare_line_values(self, enrollment, component):
        """Build the values of one score line.

        Extension point. The score is left out on purpose, so the line
        stays not yet scored.

        :param enrollment: the ``school_enrollment`` of the line
        :param component: the ``school_score_component`` of the line
        :return: dict of ``school_score_sheet_line`` values
        """
        self.ensure_one()
        return {
            "sheet_id": self.id,
            "enrollment_id": enrollment.id,
            "component_id": component.id,
        }

    @api.model
    def _get_score_grid_types(self):
        """Return the active report card types per term type.

        :return: ``{term_type: recordset}`` for ``mid_term`` and
            ``final``; a recordset holds every active type of that term
            type, so it is not exactly one record when the
            configuration is wrong.
        :rtype: dict
        """
        type_model = self.env["school_report_card_type"].sudo()
        result = {}
        for term_type in ("mid_term", "final"):
            result[term_type] = type_model.search([("term_type", "=", term_type)])
        return result

    @api.model
    def _get_score_grid_column_defs(self):
        """Return the definition of the three calculated grid columns.

        Extension point. The Average and the Final Score column use the
        active Final report card type, the Mid Score column the active
        Mid-Term one (the source of the Average is the Final type).

        :return: list of dicts, in the order ``average``, ``mid``,
            ``final``, with the keys ``key``, ``label``, ``types``
            (the active types of the column) and ``with_weights``
            (whether the weighted components are inputs too).
        :rtype: list
        """
        types = self._get_score_grid_types()
        return [
            {
                "key": "average",
                "label": _("Average"),
                "types": types["final"],
                "with_weights": False,
            },
            {
                "key": "mid",
                "label": _("Mid Score"),
                "types": types["mid_term"],
                "with_weights": True,
            },
            {
                "key": "final",
                "label": _("Final Score"),
                "types": types["final"],
                "with_weights": True,
            },
        ]

    @api.model
    def _get_score_grid_input_components(self, report_type, with_weights):
        """Return the components that feed a calculated grid column.

        :param report_type: the one ``school_report_card_type`` of the
            column
        :param bool with_weights: also take the weighted components,
            not only the averaged ones
        :return: the input components
        :rtype: recordset of ``school_score_component``
        """
        components = report_type.average_component_ids
        if with_weights:
            components |= report_type.weight_ids.mapped("component_id")
        return components

    @api.model
    def get_score_grid_layout(self):
        """Describe the calculated columns of the score grid.

        Each column sits right after its input component with the
        highest sequence. When the term type of the column has not
        exactly one active report card type, the column carries a
        warning, has no position (``after_component_id`` False, so the
        grid puts it at the far right) and stays empty.

        :return: list of dicts ``key``, ``label``,
            ``after_component_id`` and ``warning``, in the order
            ``average``, ``mid``, ``final``.
        :rtype: list
        """
        result = []
        for column in self._get_score_grid_column_defs():
            report_types = column["types"]
            warning = False
            after_component_id = False
            if len(report_types) != 1:
                warning = _(
                    "Exactly one active report card type of the term "
                    "type is needed for this column, but %s found."
                ) % (len(report_types),)
            else:
                components = self._get_score_grid_input_components(
                    report_types, column["with_weights"]
                )
                if components:
                    last = max(components, key=lambda c: (c.sequence, c.id))
                    after_component_id = last.id
            result.append(
                {
                    "key": column["key"],
                    "label": column["label"],
                    "after_component_id": after_component_id,
                    "warning": warning,
                }
            )
        return result

    @api.model
    def compute_score_grid(self, scores):
        """Compute the calculated columns of the score grid.

        The rules are the ones of the report card: the average is
        ``compute_average_score`` and the mid and final scores are
        ``compute_final_score`` of the active report card type. A
        column is None when its term type has not exactly one active
        report card type, or when the student has no score of an input
        component of the column; it is never 0 in that case.

        :param dict scores: ``{student_id: {component_id: score}}``
            with only the cells that were scored. Keys may be strings,
            as they come from JSON.
        :return: ``{student_id: {"average", "mid", "final"}}``
        :rtype: dict
        """
        columns = self._get_score_grid_column_defs()
        result = {}
        for student_key, component_scores in (scores or {}).items():
            parsed = {
                int(component_key): float(score)
                for component_key, score in (component_scores or {}).items()
            }
            row = {}
            for column in columns:
                row[column["key"]] = self._compute_score_grid_cell(column, parsed)
            result[int(student_key)] = row
        return result

    @api.model
    def _compute_score_grid_cell(self, column, scores):
        """Compute one calculated cell of the score grid.

        :param dict column: the column definition, see
            ``_get_score_grid_column_defs``
        :param dict scores: ``{component_id: score}`` of one student
        :return: the value, or None when the cell must stay empty.
        :rtype: float or None
        """
        report_types = column["types"]
        if len(report_types) != 1:
            return None
        components = self._get_score_grid_input_components(
            report_types, column["with_weights"]
        )
        entered = {
            component_id: score
            for component_id, score in scores.items()
            if component_id in components.ids
        }
        if not entered:
            return None
        if column["key"] == "average":
            return report_types.compute_average_score(entered)
        return report_types.compute_final_score(entered)

    @ssi_decorator.pre_confirm_check()
    def _01_check_open_enrollment(self):
        """Check that every line belongs to an open enrollment.

        An enrollment may have left the open state after the line was
        added, so the rule of the line is checked again on confirm.

        :raises ValidationError: when a line belongs to an enrollment
            that is not open.
        """
        self.ensure_one()
        self.line_ids._check_enrollment_open()

    @ssi_decorator.pre_confirm_check()
    def _02_check_column_locked(self):
        """Check that every column that has lines is locked.

        A sheet without lines has no column to lock and passes.

        :raises UserError: when a score component that has lines on the
            sheet has no locked column.
        """
        self.ensure_one()
        components = self.line_ids.mapped("component_id")
        locked = self.column_ids.filtered("is_locked").mapped("component_id")
        open_columns = components - locked
        if open_columns:
            error_message = (
                _(
                    """
Document Type: %s
Context: Confirm document
Database ID: %s
Problem: These columns are not locked yet: %s
Solution: Lock every column of the score sheet before confirming it
"""
                )
                % (
                    self._description,
                    self.id,
                    ", ".join(
                        open_columns.sorted(lambda c: (c.sequence, c.id)).mapped("name")
                    ),
                )
            )
            raise UserError(error_message)

    @ssi_decorator.pre_confirm_check()
    def _03_check_sub_subject_objective(self):
        """Check that a sub subject sheet has a learning objective.

        A sheet of a sub subject needs at least one objective of its
        subject, sub subject, grade and academic term. A sheet without a
        sub subject is not checked.

        :raises UserError: when no objective of the sub subject exists.
        """
        self.ensure_one()
        if not self.sub_subject_id:
            return
        domain = [
            ("subject_id", "=", self.subject_id.id),
            ("sub_subject_id", "=", self.sub_subject_id.id),
            ("grade_id", "=", self.grade_id.id),
            ("academic_term_id", "=", self.academic_term_id.id),
        ]
        if not self.env["school_subject_outcome_objective"].sudo().search_count(domain):
            error_message = (
                _(
                    """
Document Type: %s
Context: Confirm document
Database ID: %s
Problem: The sub subject %s has no learning objective for this grade and term.
Solution: Create a learning objective of the sub subject before confirming the sheet
"""
                )
                % (self._description, self.id, self.sub_subject_id.display_name)
            )
            raise UserError(error_message)

    @ssi_decorator.insert_on_form_view()
    def _insert_form_element(self, view_arch):
        if self._automatically_insert_view_element:
            view_arch = self._reconfigure_statusbar_visible(view_arch)
        return view_arch

    @api.model
    def _get_policy_field(self):
        res = super()._get_policy_field()
        policy_field = [
            "confirm_ok",
            "approve_ok",
            "reject_ok",
            "restart_approval_ok",
            "done_ok",
            "cancel_ok",
            "restart_ok",
            "manual_number_ok",
            "generate_lines_ok",
            "lock_column_ok",
            "unlock_column_ok",
        ]
        res += policy_field
        return res
