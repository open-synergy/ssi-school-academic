# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

from odoo.addons.ssi_decorator import ssi_decorator


class SchoolTeachingAssignment(models.Model):
    """Represents what one teacher teaches in one academic term.

    A teaching assignment is a transaction document of one teacher and
    one academic term. It is made in draft, confirmed, approved and
    thereby opened, and then finished or terminated. Its lines list the
    homerooms the teacher teaches, the subject of each homeroom, the
    role of the teacher (main or assistant) and the weekly hours, and
    they can only be changed while the assignment is in draft, or
    later through an approved amendment. When the
    assignment opens, a draft score sheet is made for every main line
    of a teacher who has a user; when it is terminated, the draft score
    sheets of its lines are cancelled. Only one assignment may exist
    for the same teacher and academic term.
    """

    _name = "school_teaching_assignment"
    _inherit = [
        "mixin.transaction_terminate",
        "mixin.transaction_cancel",
        "mixin.transaction_done",
        "mixin.transaction_open",
        "mixin.transaction_confirm",
    ]
    _description = "School Teaching Assignment"
    _order = "academic_term_id, teacher_id, id"

    # Multiple approval attribute
    _approval_from_state = "draft"
    _approval_to_state = "open"
    _approval_state = "confirm"
    _after_approved_method = "action_open"

    # Attributes related to add element on view automatically
    _automatically_insert_view_element = True
    _automatically_insert_open_button = False
    _automatically_insert_open_policy_fields = False
    _automatically_insert_multiple_approval_page = True

    # Attributes related to add element on form view automatically
    _statusbar_visible_label = "draft,confirm,open,done"
    _policy_field_order = [
        "confirm_ok",
        "approve_ok",
        "reject_ok",
        "restart_approval_ok",
        "done_ok",
        "terminate_ok",
        "cancel_ok",
        "restart_ok",
        "manual_number_ok",
    ]
    _header_button_order = [
        "action_confirm",
        "action_approve_approval",
        "action_reject_approval",
        "action_done",
        "%(ssi_transaction_terminate_mixin.base_select_terminate_reason_action)d",
        "%(ssi_transaction_cancel_mixin.base_select_cancel_reason_action)d",
        "action_restart",
    ]

    # Attributes related to add element on search view automatically
    _state_filter_order = [
        "dom_draft",
        "dom_confirm",
        "dom_reject",
        "dom_open",
        "dom_done",
        "dom_terminate",
        "dom_cancel",
    ]

    # Sequence attribute
    _create_sequence_state = "open"

    # Redeclare the state selection so that the translation entries of
    # the state values belong to this module. The values and labels are
    # identical with the mixins, only the module is recorded.
    state = fields.Selection(
        selection_add=[
            ("draft", "Draft"),
            ("confirm", "Waiting for Approval"),
            ("reject", "Rejected"),
            ("open", "On Progress"),
            ("done", "Done"),
            ("terminate", "Terminated"),
            ("cancel", "Cancelled"),
        ],
        ondelete={
            "confirm": "set default",
            "reject": "set default",
            "open": "set default",
            "done": "set default",
            "terminate": "set default",
            "cancel": "set default",
        },
    )

    company_id = fields.Many2one(
        string="Company",
        comodel_name="res.company",
        required=True,
        default=lambda self: self.env.company,
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Company the teaching assignment belongs to.",
    )
    teacher_id = fields.Many2one(
        string="Teacher",
        comodel_name="school_teacher",
        required=True,
        ondelete="restrict",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Teacher whose teaching assignment is recorded.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        required=True,
        ondelete="restrict",
        default=lambda self: self._default_academic_term_id(),
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Academic term the teaching assignment is valid for. One "
        "academic term is one semester.",
    )
    line_ids = fields.One2many(
        string="Lines",
        comodel_name="school_teaching_assignment_line",
        inverse_name="assignment_id",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Homerooms and subjects the teacher teaches in the term, "
        "each with the role of the teacher and the weekly hours. They "
        "can only be changed while the assignment is in draft.",
    )
    amendment_ids = fields.One2many(
        string="Amendments",
        comodel_name="school_teaching_assignment_amendment",
        inverse_name="assignment_id",
        readonly=True,
        copy=False,
        help="Amendments that add, change or end the lines of this "
        "teaching assignment while it is open.",
    )
    amendment_count = fields.Integer(
        string="Amendment Count",
        compute="_compute_amendment_count",
        help="Number of amendments of this teaching assignment.",
    )
    main_weekly_hours = fields.Integer(
        string="Main Weekly Hours",
        compute="_compute_weekly_hours",
        store=True,
        compute_sudo=True,
        help="Total weekly hours of the lines where the teacher is the "
        "main teacher.",
    )
    assistant_weekly_hours = fields.Integer(
        string="Assistant Weekly Hours",
        compute="_compute_weekly_hours",
        store=True,
        compute_sudo=True,
        help="Total weekly hours of the lines where the teacher is an "
        "assistant teacher.",
    )
    total_weekly_hours = fields.Integer(
        string="Total Weekly Hours",
        compute="_compute_weekly_hours",
        store=True,
        compute_sudo=True,
        help="Total weekly hours of all the lines, whatever the role "
        "of the teacher.",
    )

    @ssi_decorator.insert_on_form_view()
    def _insert_form_element(self, view_arch):
        if self._automatically_insert_view_element:
            view_arch = self._reconfigure_statusbar_visible(view_arch)
        return view_arch

    @api.model
    def _get_policy_field(self):
        res = super(SchoolTeachingAssignment, self)._get_policy_field()
        policy_field = [
            "confirm_ok",
            "approve_ok",
            "reject_ok",
            "restart_approval_ok",
            "open_ok",
            "done_ok",
            "terminate_ok",
            "cancel_ok",
            "restart_ok",
            "manual_number_ok",
        ]
        res += policy_field
        return res

    @ssi_decorator.post_open_action()
    def _10_sync_draft_score_sheet(self):
        """Hand the draft score sheets of the main lines to the teacher.

        Post-open hook: the draft score sheet that already exists for a
        main line gets the teacher of the assignment, so the sheet made
        by hand before the assignment opened is not made again.

        :return: nothing
        """
        self.ensure_one()
        self.line_ids._sync_draft_score_sheet()

    @ssi_decorator.post_open_action()
    def _20_create_score_sheet(self):
        """Create the draft score sheets of the main lines.

        Post-open hook: the shared generator of the score sheet wizard
        makes one draft score sheet per main line that has none, owned
        by the user of the teacher, and fills its lines from the open
        enrollments. When the teacher of a main line has no user, one
        message listing those lines is posted on the assignment.

        :return: nothing
        """
        self.ensure_one()
        wizard = (
            self.env["generate_score_sheet_from_teaching_assignment"]
            .sudo()
            .create({"assignment_ids": [(6, 0, self.ids)]})
        )
        sheets, _notes, no_user_lines = wizard._create_score_sheets()
        for sheet in sheets:
            sheet._generate_lines()
        if no_user_lines:
            labels = ", ".join(no_user_lines.mapped("display_name"))
            self.message_post(
                body=_(
                    "No score sheet was made for these lines, because the "
                    "teacher has no user: %s"
                )
                % (labels,)
            )

    @ssi_decorator.post_terminate_action()
    def _10_cancel_draft_score_sheet(self):
        """Cancel the draft score sheets of the lines.

        Post-terminate hook: score sheets that are confirmed, done or
        already cancelled are left as they are.

        :return: nothing
        """
        self.ensure_one()
        sheets = (
            self.env["school_score_sheet"]
            .sudo()
            .search(
                [
                    ("state", "=", "draft"),
                    ("teaching_assignment_line_id", "in", self.line_ids.ids),
                ]
            )
        )
        sheets.with_context(bypass_policy_check=True).action_cancel()

    def write(self, vals):
        """Write the assignments and sync the draft score sheets.

        When the teacher is written, the draft score sheet of every
        main line of the assignment is handed to the new teacher.

        :param dict vals: values to write.
        :return: True
        :rtype: bool
        """
        result = super().write(vals)
        if "teacher_id" in vals:
            self.mapped("line_ids")._sync_draft_score_sheet()
        return result

    def unlink(self):
        """Delete the assignments, refused when a line is in use.

        An assignment is refused when a line has a score sheet that is
        not cancelled for its term, grade class and subject. The lines
        are deleted first, so the cancelled score sheets lose the link
        to them.

        :return: True
        :rtype: bool
        :raises UserError: when a line has a score sheet that is not
            cancelled.
        """
        self.mapped("line_ids")._check_no_active_score_sheet(_("teaching assignment"))
        self.mapped("line_ids").unlink()
        return super().unlink()

    @api.model
    def _default_academic_term_id(self):
        """Return the first academic term that is on progress.

        Shared with the score sheet, so both documents offer the same
        default term.

        :return: a ``school_academic_term`` record, empty when no term
            is on progress
        """
        return self.env["school_academic_term"].search(
            [("state", "=", "open")], limit=1
        )

    @api.depends("amendment_ids")
    def _compute_amendment_count(self):
        """Count the amendments of the teaching assignment."""
        for record in self:
            record.amendment_count = len(record.amendment_ids)

    @api.depends(
        "line_ids.role",
        "line_ids.weekly_hours",
        "line_ids.ended",
    )
    def _compute_weekly_hours(self):
        """Sum the weekly hours of the lines per role and in total.

        The main and the assistant hours add the lines of that role,
        and the total adds every line. A line that is ended is left out.
        """
        for record in self:
            main_hours = 0
            assistant_hours = 0
            for line in record.line_ids.filtered(lambda r: not r.ended):
                if line.role == "main":
                    main_hours += line.weekly_hours
                else:
                    assistant_hours += line.weekly_hours
            record.main_weekly_hours = main_hours
            record.assistant_weekly_hours = assistant_hours
            record.total_weekly_hours = main_hours + assistant_hours

    @api.constrains("teacher_id", "academic_term_id")
    def _check_unique_teacher_term(self):
        """Check that a teacher has one assignment per academic term.

        Terminated assignments are ignored, on both sides of the
        comparison: a terminated assignment is final, so it does not
        prevent a replacement in the same term.

        :raises ValidationError: when another non-terminated assignment
            exists for the same teacher and academic term.
        """
        for record in self:
            if record.state == "terminate":
                continue
            domain = [
                ("id", "!=", record.id),
                ("teacher_id", "=", record.teacher_id.id),
                ("academic_term_id", "=", record.academic_term_id.id),
                ("state", "!=", "terminate"),
            ]
            if self.search_count(domain):
                error_message = (
                    _(
                        """
Context: Save teaching assignment
Database ID: %s
Problem: This teacher already has a teaching assignment in this term.
Solution: Edit or restart the existing teaching assignment
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)
