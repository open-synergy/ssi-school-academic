# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from datetime import date as datetime_date

from odoo import _, api, fields, models
from odoo.exceptions import UserError

from odoo.addons.ssi_decorator import ssi_decorator


class SchoolTeachingAssignmentAmendment(models.Model):
    """Represents an amendment of one open teaching assignment.

    An amendment adds a line, changes the role or weekly hours of a
    line, or ends a line of a teaching assignment that is open, without
    restarting or terminating the assignment, so the score sheets that
    exist keep their scores. The change takes effect only when the
    amendment is approved, and there is no manual Done button because
    ``_after_approved_method = "action_done"`` reaches ``done`` by
    itself. The prerequisites checked before Confirm and again before
    Done live in ``_check_amendment_prerequisites``, and the change
    applied on Done lives in ``_10_apply_amendment``.
    """

    _name = "school_teaching_assignment_amendment"
    _inherit = [
        "mixin.transaction_cancel",
        "mixin.transaction_done",
        "mixin.transaction_confirm",
    ]
    _description = "School Teaching Assignment Amendment"
    _order = "date desc, id desc"

    # Multiple approval attribute
    _approval_from_state = "draft"
    _approval_to_state = "done"
    _approval_state = "confirm"
    _after_approved_method = "action_done"

    # Attributes related to add element on view automatically
    _automatically_insert_view_element = True
    _automatically_insert_done_button = False
    _automatically_insert_done_policy_fields = False

    # Attributes related to add element on form view automatically
    _statusbar_visible_label = "draft,confirm,done"
    _policy_field_order = [
        "confirm_ok",
        "approve_ok",
        "reject_ok",
        "restart_approval_ok",
        "cancel_ok",
        "restart_ok",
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

    # Redeclare the state selection so that the translation entries of
    # the state values belong to this module.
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
        help="Date this amendment document was created.",
    )
    assignment_id = fields.Many2one(
        string="Teaching Assignment",
        comodel_name="school_teaching_assignment",
        required=True,
        ondelete="restrict",
        domain="[('state', '=', 'open')]",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="The teaching assignment that is on progress and whose "
        "lines are amended. One document amends exactly one "
        "teaching assignment.",
    )
    teacher_id = fields.Many2one(
        string="Teacher",
        comodel_name="school_teacher",
        related="assignment_id.teacher_id",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="The teacher of the amended teaching assignment.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        related="assignment_id.academic_term_id",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="The academic term of the amended teaching assignment.",
    )
    note = fields.Text(
        string="Note",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Optional free-form explanation for this amendment.",
    )
    line_ids = fields.One2many(
        string="Lines",
        comodel_name="school_teaching_assignment_amendment_line",
        inverse_name="amendment_id",
        copy=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="The changes this amendment applies on Done.",
    )

    @api.model
    def _get_policy_field(self):
        """Extend the list of policy-controlled boolean fields.

        :return: list of policy field names.
        """
        res = super()._get_policy_field()
        policy_field = [
            "confirm_ok",
            "approve_ok",
            "reject_ok",
            "restart_ok",
            "restart_approval_ok",
            "done_ok",
            "cancel_ok",
            "manual_number_ok",
        ]
        res += policy_field
        return res

    def _raise_prerequisite_error(self, problem, solution):
        """Raise the structured error of a failed prerequisite.

        :param problem: translated sentence saying what is wrong.
        :param solution: translated sentence saying how to fix it.
        :raises UserError: always.
        """
        self.ensure_one()
        error_message = (
            _(
                """
Context: Confirm/Done teaching assignment amendment
Database ID: %s
Problem: %s
Solution: %s
"""
            )
            % (self.id, problem, solution)
        )
        raise UserError(error_message)

    def _check_amendment_prerequisites(self):
        """Enforce every prerequisite an amendment must meet to proceed.

        Shared by the ``pre_confirm_check`` and ``pre_done_check``
        hooks below, because the assignment or a targeted line may
        change between Confirm and Approve. The assignment must be on
        progress, the document must have a line, and every targeted
        line must belong to the assignment and must not be ended.

        :raises UserError: when a prerequisite is not met.
        :return: None
        """
        self.ensure_one()
        if self.assignment_id.state != "open":
            self._raise_prerequisite_error(
                _("Teaching Assignment '%s' is not on progress")
                % (self.assignment_id.display_name,),
                _("Select a teaching assignment that is on progress"),
            )
        if not self.line_ids:
            self._raise_prerequisite_error(
                _("Document has no line"),
                _("Add at least one line before continuing"),
            )
        for line in self.line_ids.filtered(lambda r: r.assignment_line_id):
            target = line.assignment_line_id
            if target.assignment_id != self.assignment_id:
                self._raise_prerequisite_error(
                    _("Line '%s' does not belong to Teaching Assignment '%s'")
                    % (target.display_name, self.assignment_id.display_name),
                    _("Select a line of the same teaching assignment"),
                )
            if target.ended:
                self._raise_prerequisite_error(
                    _("Line '%s' is already ended") % (target.display_name,),
                    _("Select a line that is not ended"),
                )

    @ssi_decorator.pre_confirm_check()
    def _10_check_amendment_prerequisites_on_confirm(self):
        """Run the amendment prerequisites before Confirm.

        :return: None
        """
        self._check_amendment_prerequisites()

    @ssi_decorator.pre_done_check()
    def _10_check_amendment_prerequisites_on_done(self):
        """Run the amendment prerequisites again before Done.

        :return: None
        """
        self._check_amendment_prerequisites()

    @ssi_decorator.post_done_action()
    def _10_apply_amendment(self):
        """Apply the amendment once Done is reached.

        Runs as the superuser with ``bypass_addendum_lock`` in the
        context, the only way through the lock of the lines of an open
        teaching assignment. Lines that end are applied first, then
        the lines that change, and last the lines that add, so a line
        may be added for a homeroom and subject whose old line ends in
        the same document. A constraint error here cancels the whole
        approval, so the assignment stays as it was. Afterwards the
        draft score sheets of the new main lines are made and a
        message that lists the changes is posted on the assignment.

        :return: None
        """
        self.ensure_one()
        context_self = self.sudo().with_context(bypass_addendum_lock=True)
        assignment = context_self.assignment_id
        lines = context_self.line_ids
        for line in lines.filtered(lambda r: r.type == "end"):
            line.assignment_line_id.write({"ended": True})
        for line in lines.filtered(lambda r: r.type == "change"):
            line.assignment_line_id.write(line._prepare_change_values())
        for line in lines.filtered(lambda r: r.type == "add"):
            created = assignment.env["school_teaching_assignment_line"].create(
                line._prepare_added_line_values()
            )
            line.write({"created_line_id": created.id})
        # The score sheet hook of the assignment makes the draft sheets
        # of the main lines that have none, like when it opens.
        # pylint: disable=protected-access
        assignment._20_create_score_sheet()
        assignment.message_post(
            body=context_self._prepare_amendment_notification(),
            message_type="notification",
            subtype_xmlid="mail.mt_note",
        )

    def _prepare_amendment_notification(self):
        """Build the chatter message posted on the assignment on Done.

        Lists, per line, the operation and the line it touched, and
        links back to this amendment document.

        :return: HTML-safe message body.
        """
        self.ensure_one()
        document_url = "/web#model=%s&id=%d&view_type=form" % (
            self._name,
            self.id,
        )
        document_link = '<a href="%s">%s</a>' % (document_url, self.display_name)
        type_labels = dict(self.line_ids._fields["type"].selection)
        lines_html = "".join(
            _("<li>%s: %s</li>")
            % (
                type_labels.get(line.type),
                (line.assignment_line_id or line.created_line_id).display_name,
            )
            for line in self.line_ids
        )
        return _(
            "Teaching assignment amendment %s applied the following:<ul>%s</ul>"
        ) % (
            document_link,
            lines_html,
        )

    @ssi_decorator.insert_on_form_view()
    def _insert_form_element(self, view_arch):
        if self._automatically_insert_view_element:
            view_arch = self._reconfigure_statusbar_visible(view_arch)
        return view_arch
