# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from datetime import date as datetime_date

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

from odoo.addons.ssi_decorator import ssi_decorator


class SchoolAssessmentJournal(models.Model):
    """Represents the weekly assessment journal of one homeroom.

    The homeroom teacher keeps one journal per week of a homeroom: the
    topic, a free date range and the plan and follow-up of the next
    week, with one line per student. A line has a note type, an
    optional learning objective, indicator and achievement level, an
    anecdotal note and photos with a caption. The journal is made in
    draft, confirmed and approved, and thereby done. It is printed as
    the Weekly Report. The header and the lines can only be changed
    while the journal is in draft. When the school of the homeroom uses
    the KPIL style, the achievement level is hidden and the Weekly Report
    only holds the dated anecdotal notes of each student.
    """

    _name = "school_assessment_journal"
    _inherit = [
        "mixin.transaction_cancel",
        "mixin.transaction_done",
        "mixin.transaction_confirm",
    ]
    _description = "School Assessment Journal"
    _order = "date_start desc, id desc"

    # Multiple approval attribute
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

    # Fields that can only be written while the journal is draft.
    _draft_only_fields = [
        "date",
        "homeroom_id",
        "teacher_id",
        "topic",
        "sub_topic",
        "date_start",
        "date_end",
        "next_week_plan",
        "line_ids",
    ]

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
        states={"draft": [("readonly", False)]},
        help="Date of the journal. It is also the date the document "
        "number is generated from.",
    )
    homeroom_id = fields.Many2one(
        string="Homeroom",
        comodel_name="school_homeroom",
        required=True,
        ondelete="restrict",
        domain="[('state', '=', 'open')]",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Open homeroom the journal is kept for. The lines are the "
        "open enrollments of this homeroom.",
    )
    academic_year_id = fields.Many2one(
        string="Academic Year",
        comodel_name="school_academic_year",
        related="homeroom_id.academic_year_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Academic year of the selected Homeroom.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        related="homeroom_id.academic_term_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Academic term of the selected Homeroom.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        related="homeroom_id.grade_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Grade of the selected Homeroom.",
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
    kpil_assessment_ok = fields.Boolean(
        string="KPIL-Style Assessment",
        related="homeroom_id.school_id.kpil_assessment_ok",
        store=False,
        compute_sudo=True,
        readonly=True,
        help="KPIL-Style Assessment option of the school of the homeroom.",
    )
    teacher_id = fields.Many2one(
        string="Homeroom Teacher",
        comodel_name="school_teacher",
        compute="_compute_teacher_id",
        store=True,
        readonly=False,
        required=True,
        compute_sudo=True,
        ondelete="restrict",
        states={"draft": [("readonly", False)]},
        help="Teacher who keeps the journal. It is the homeroom teacher "
        "of the selected Homeroom and can be changed in draft.",
    )
    topic = fields.Char(
        string="Topic",
        required=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Main topic of the activities of the week.",
    )
    sub_topic = fields.Char(
        string="Sub Topic",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Sub topic of the activities of the week.",
    )
    date_start = fields.Date(
        string="Start Date",
        required=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="First day of the period the journal covers.",
    )
    date_end = fields.Date(
        string="End Date",
        required=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Last day of the period the journal covers. It is not "
        "before the start date.",
    )
    next_week_plan = fields.Text(
        string="Next Week Plan & Follow-up",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Plan and follow-up for the next week, printed on the " "Weekly Report.",
    )
    predicate_id = fields.Many2one(
        string="Predicate Table",
        comodel_name="school_score_predicate",
        compute="_compute_predicate_id",
        store=False,
        compute_sudo=True,
        help="Grade predicate table of the homeroom. It is the fallback "
        "of the achievement level of a line whose subject has no "
        "predicate table; otherwise the table of the subject is used.",
    )
    line_ids = fields.One2many(
        string="Lines",
        comodel_name="school_assessment_journal_line",
        inverse_name="journal_id",
        readonly=True,
        states={"draft": [("readonly", False)]},
        copy=True,
        help="One line per student, with the note type, the anecdotal "
        "note and the photos.",
    )
    load_student_ok = fields.Boolean(
        string="Can Load Homeroom Students",
        compute="_compute_policy",
        store=False,
        compute_sudo=True,
        help="Policy that determines whether the Load Homeroom "
        "Students button is visible.",
    )

    @api.depends("homeroom_id")
    def _compute_teacher_id(self):
        """Compute the teacher of the journal from the homeroom.

        Fills the homeroom teacher of the selected Homeroom; the
        value can be changed in draft.
        """
        for record in self:
            result = False
            if record.homeroom_id:
                result = record.homeroom_id.teacher_id
            record.teacher_id = result

    @api.depends("grade_id")
    def _compute_predicate_id(self):
        """Compute the predicate table of the grade of the journal.

        Asks the predicate table for the active Grade table that
        includes the grade, so the choice follows its configuration.
        """
        predicate_model = self.env["school_score_predicate"]
        for record in self:
            result = False
            if record.grade_id:
                result = predicate_model._get_predicate_for_grade(record.grade_id)
            record.predicate_id = result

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
            "load_student_ok",
        ]
        res += policy_field
        return res

    @api.model_create_multi
    def create(self, vals_list):
        """Create journals and fill the teacher from the homeroom.

        Odoo 14 computes a stored field only after the INSERT, so the
        required ``teacher_id`` is filled here when it is not given.

        :param list vals_list: values of the journals to create.
        :return: the new journals
        :rtype: school_assessment_journal
        """
        homeroom_model = self.env["school_homeroom"]
        for vals in vals_list:
            if not vals.get("teacher_id") and vals.get("homeroom_id"):
                homeroom = homeroom_model.browse(vals["homeroom_id"])
                vals["teacher_id"] = homeroom.teacher_id.id
        return super().create(vals_list)

    def _get_anecdote_blocks(self):
        """Group the anecdotal notes of the journal per student.

        It is used by the KPIL style of the Weekly Report. Each student
        of a line has one block, sorted by student name. A block holds
        the lines of that student that have a note, sorted by date and
        then by id.

        :return: list of tuples of a student and its lines with a note
        :rtype: list
        """
        self.ensure_one()
        students = self.line_ids.mapped("student_id").sorted(
            key=lambda r: (r.name or "", r.id)
        )
        result = []
        for student in students:
            lines = self.line_ids.filtered(
                lambda r: r.student_id == student and r.note
            ).sorted(key=lambda r: (r.date, r.id))
            result.append((student, lines))
        return result

    def write(self, vals):
        """Write the journal and refuse changes outside draft.

        :param dict vals: values to write.
        :return: True
        :rtype: bool
        :raises ValidationError: when a field that is only editable in
            draft is written on a journal that is not draft.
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
Document: School Assessment Journal
Context: Change journal
Database ID: %s
Problem: The journal can only be changed in draft state.
Solution: Restart the document before changing it
"""
            )
            % (self.id,)
        )
        raise ValidationError(error_message)

    def action_load_homeroom_students(self):
        """Add a line for every open student of the homeroom.

        Adds one line per open enrollment of the homeroom that has no
        line on the journal yet. The lines that exist are kept as they
        are, so clicking again never adds or removes a line. The
        button is shown according to the ``load_student_ok`` policy.

        :return: nothing
        """
        for record in self.sudo():
            record._load_homeroom_students()

    def _load_homeroom_students(self):
        """Add the lines of the open enrollments that have none.

        :raises ValidationError: when the journal is not draft.
        :return: nothing
        """
        self.ensure_one()
        if self.state != "draft":
            self._raise_not_draft()
        enrollments = self.homeroom_id.enrollment_ids.filtered(
            lambda r: r.state == "open"
        )
        existing = self.line_ids.mapped("enrollment_id")
        self.env["school_assessment_journal_line"].create(
            [
                {"journal_id": self.id, "enrollment_id": enrollment.id}
                for enrollment in enrollments - existing
            ]
        )

    @ssi_decorator.pre_confirm_check()
    def _01_check_achievement_objective(self):
        """Check that every achievement line has a learning objective.

        The objective is only required for the note type Learning
        Objective Achievement and only on confirm, so a draft can be
        saved with lines that are filled in later.

        :raises ValidationError: when an achievement line has no
            learning objective.
        """
        self.ensure_one()
        lines = self.line_ids.filtered(
            lambda r: r.note_type == "achievement" and not r.objective_id
        )
        if lines:
            error_message = (
                _(
                    """
Document: School Assessment Journal
Context: Confirm journal
Database ID: %s
Problem: Learning objective is required for an achievement note
Solution: Fill the learning objective of the achievement lines or change \
their note type
"""
                )
                % (self.id,)
            )
            raise ValidationError(error_message)

    @api.constrains("date_start", "date_end")
    def _check_date_range(self):
        """Check that the period does not end before it starts.

        :raises ValidationError: when the end date is before the start
            date.
        """
        for record in self:
            if (
                record.date_start
                and record.date_end
                and record.date_start > record.date_end
            ):
                error_message = (
                    _(
                        """
Document: School Assessment Journal
Context: Save journal
Database ID: %s
Problem: The end date is before the start date.
Solution: Change the start date or the end date
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)
