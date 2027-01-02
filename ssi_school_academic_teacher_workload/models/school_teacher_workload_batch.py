# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

from odoo.addons.ssi_decorator import ssi_decorator


class SchoolTeacherWorkloadBatch(models.Model):
    """Represents the teacher workloads of one school and year.

    A batch makes a teacher workload for every active teacher who
    teaches in the school in the academic year, computes their
    realization again and moves them together with its own workflow:
    opening, finishing, cancelling and restarting the batch does the
    same to its documents. Confirming, approving and rejecting are not
    passed on. A school has at most one batch that is not cancelled per
    academic year, and a batch that still holds documents cannot be
    deleted.
    """

    _name = "school_teacher_workload_batch"
    _inherit = [
        "mixin.transaction_cancel",
        "mixin.transaction_done",
        "mixin.transaction_open",
        "mixin.transaction_confirm",
    ]
    _description = "School Teacher Workload Batch"
    _order = "academic_year_id desc, school_id, id"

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
        "cancel_ok",
        "restart_ok",
        "manual_number_ok",
    ]
    _header_button_order = [
        "action_confirm",
        "action_approve_approval",
        "action_reject_approval",
        "action_done",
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
            ("cancel", "Cancelled"),
        ],
        ondelete={
            "confirm": "set default",
            "reject": "set default",
            "open": "set default",
            "done": "set default",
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
        help="Company the batch belongs to.",
    )
    school_id = fields.Many2one(
        string="School",
        comodel_name="school",
        required=True,
        ondelete="restrict",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="School whose teacher workloads the batch manages.",
    )
    academic_year_id = fields.Many2one(
        string="Academic Year",
        comodel_name="school_academic_year",
        required=True,
        ondelete="restrict",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Academic year of the teacher workloads.",
    )
    use_previous_mandatory_hours = fields.Boolean(
        string="Use Previous Mandatory Hours",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Take the mandatory hours of the same teacher in the same "
        "school of the latest earlier academic year, instead of the "
        "school default.",
    )
    workload_ids = fields.One2many(
        string="Teacher Workloads",
        comodel_name="school_teacher_workload",
        inverse_name="batch_id",
        readonly=True,
        copy=False,
        help="Teacher workloads made by this batch.",
    )
    teacher_count = fields.Integer(
        string="Teachers",
        compute="_compute_summary",
        compute_sudo=True,
        help="Number of documents of the batch that are not cancelled.",
    )
    lack_count = fields.Integer(
        string="Teachers with Lack",
        compute="_compute_summary",
        compute_sudo=True,
        help="Documents that lack face to face hours in any term.",
    )
    enough_count = fields.Integer(
        string="Teachers with Enough Hours",
        compute="_compute_summary",
        compute_sudo=True,
        help="Documents that neither lack hours nor pass the maximum.",
    )
    over_limit_count = fields.Integer(
        string="Teachers over Limit",
        compute="_compute_summary",
        compute_sudo=True,
        help="Documents that pass the face to face maximum in any term.",
    )

    @ssi_decorator.insert_on_form_view()
    def _insert_form_element(self, view_arch):
        if self._automatically_insert_view_element:
            view_arch = self._reconfigure_statusbar_visible(view_arch)
        return view_arch

    @api.model
    def _get_policy_field(self):
        res = super(SchoolTeacherWorkloadBatch, self)._get_policy_field()
        res += [
            "confirm_ok",
            "approve_ok",
            "reject_ok",
            "restart_approval_ok",
            "open_ok",
            "done_ok",
            "cancel_ok",
            "restart_ok",
            "manual_number_ok",
        ]
        return res

    @api.depends(
        "workload_ids.state",
        "workload_ids.has_lack",
        "workload_ids.is_over_limit",
    )
    def _compute_summary(self):
        """Count the documents that are not cancelled per result."""
        for record in self:
            workloads = record.workload_ids.filtered(lambda r: r.state != "cancel")
            record.teacher_count = len(workloads)
            record.lack_count = len(workloads.filtered("has_lack"))
            record.over_limit_count = len(workloads.filtered("is_over_limit"))
            record.enough_count = len(
                workloads.filtered(lambda r: not r.has_lack and not r.is_over_limit)
            )

    @api.constrains("school_id", "academic_year_id", "state")
    def _check_unique_school_year(self):
        """Check for another batch of the same school and year.

        Cancelled batches are ignored on both sides.

        :raises ValidationError: when a second batch that is not
            cancelled exists for the school and year.
        """
        for record in self.sudo():
            if record.state == "cancel":
                continue
            domain = [
                ("id", "!=", record.id),
                ("school_id", "=", record.school_id.id),
                ("academic_year_id", "=", record.academic_year_id.id),
                ("state", "!=", "cancel"),
            ]
            if self.sudo().search_count(domain):
                error_message = (
                    _(
                        """
Context: Save teacher workload batch
Database ID: %s
Problem: A batch for this school and academic year already exists.
Solution: Use the existing batch
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def unlink(self):
        """Delete batches that hold no teacher workload.

        :return: True
        :rtype: bool
        :raises UserError: when a batch still holds documents.
        """
        for record in self.sudo():
            if record.workload_ids:
                error_message = (
                    _(
                        """
Context: Delete teacher workload batch
Database ID: %s
Problem: The batch still holds teacher workloads.
Solution: Delete the teacher workloads of the batch first
"""
                    )
                    % (record.id,)
                )
                raise UserError(error_message)
        return super().unlink()

    def action_create_teacher_workloads(self):
        """Create the teacher workloads of the teachers of the school.

        Only a draft batch can do this. Teachers that already have a
        document that is not cancelled for this school and year are
        skipped, so running it again changes nothing.

        :return: nothing
        :raises UserError: when the batch is not draft.
        """
        self.check_access_rights("write")
        self.check_access_rule("write")
        for record in self:
            record._check_draft_for_generation()
        for record in self.sudo():
            record._create_teacher_workloads()

    def _check_draft_for_generation(self):
        """Refuse to make documents on a batch that is not draft.

        :raises UserError: when the batch is not draft.
        """
        self.ensure_one()
        if self.state != "draft":
            error_message = (
                _(
                    """
Context: Create teacher workloads
Database ID: %s
Problem: The batch is not in draft.
Solution: Only create teacher workloads from a draft batch
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)

    def _create_teacher_workloads(self):
        """Create the missing documents of the candidate teachers.

        :return: nothing
        """
        self.ensure_one()
        teachers = self._get_teacher_candidates()
        existing = self.env["school_teacher_workload"].search(
            [
                ("teacher_id", "in", teachers.ids),
                ("school_id", "=", self.school_id.id),
                ("academic_year_id", "=", self.academic_year_id.id),
                ("state", "!=", "cancel"),
            ]
        )
        missing = teachers - existing.mapped("teacher_id")
        self.env["school_teacher_workload"].create(
            [self._prepare_workload_data(teacher) for teacher in missing]
        )

    def _get_teacher_candidates(self):
        """Return the active teachers who teach in the school this year.

        :return: ``school_teacher`` recordset with an active teaching
            assignment line in a homeroom or study group of the school
            in a term of the academic year.
        """
        self.ensure_one()
        lines = self.env["school_teaching_assignment_line"].search(
            [
                ("academic_term_id.year_id", "=", self.academic_year_id.id),
                ("ended", "=", False),
                ("assignment_id.state", "not in", ["terminate", "cancel"]),
                "|",
                ("homeroom_id.school_id", "=", self.school_id.id),
                ("study_group_id.school_id", "=", self.school_id.id),
            ]
        )
        return lines.mapped("teacher_id").filtered("active")

    def _prepare_workload_data(self, teacher):
        """Build the values of the document of one teacher.

        :param teacher: ``school_teacher`` record
        :return: value dict of ``school_teacher_workload``
        :rtype: dict
        """
        self.ensure_one()
        return {
            "teacher_id": teacher.id,
            "school_id": self.school_id.id,
            "academic_year_id": self.academic_year_id.id,
            "company_id": self.company_id.id,
            "batch_id": self.id,
            "mandatory_weekly_hours": self._get_mandatory_weekly_hours(teacher),
        }

    def _get_mandatory_weekly_hours(self, teacher):
        """Return the mandatory hours of a new document.

        :param teacher: ``school_teacher`` record
        :return: hours of the latest earlier year when asked for and
            found, else the school default
        :rtype: int
        """
        self.ensure_one()
        default = self.school_id.teacher_mandatory_weekly_hours
        if not self.use_previous_mandatory_hours:
            return default
        previous = self.env["school_teacher_workload"].search(
            [
                ("teacher_id", "=", teacher.id),
                ("school_id", "=", self.school_id.id),
                ("state", "!=", "cancel"),
                ("academic_year_id.date_end", "<", self.academic_year_id.date_start),
            ]
        )
        if not previous:
            return default
        latest = max(previous, key=lambda r: r.academic_year_id.date_end)
        return latest.mandatory_weekly_hours

    def action_recompute_realization(self):
        """Compute the realization of the unfinished documents again.

        Done, cancelled and rejected documents are left as they are.

        :return: nothing
        :raises UserError: when the batch is not draft, waiting for
            approval or on progress.
        """
        self.check_access_rights("write")
        self.check_access_rule("write")
        for record in self:
            if record.state not in ("draft", "confirm", "open"):
                error_message = (
                    _(
                        """
Context: Recompute teacher workload batch
Database ID: %s
Problem: The batch does not allow a recompute in this state.
Solution: Only recompute a draft, waiting or on progress batch
"""
                    )
                    % (record.id,)
                )
                raise UserError(error_message)
        for record in self.sudo():
            record.workload_ids.filtered(
                lambda r: r.state not in ("done", "cancel", "reject")
            ).action_recompute_realization()

    @api.model
    def _cron_recompute_realization(self):
        """Recompute the realization of every batch on progress.

        :return: nothing
        """
        self.search([("state", "=", "open")]).action_recompute_realization()

    def _check_workloads_reached(self, workloads, state):
        """Refuse a transition when a document did not follow it.

        :param workloads: documents that were moved
        :param str state: state they should have reached
        :raises UserError: when a document is in another state.
        """
        self.ensure_one()
        stuck = workloads.filtered(lambda r: r.state != state)
        if stuck:
            error_message = (
                _(
                    """
Context: Process teacher workload batch
Database ID: %s
Problem: These teacher workloads did not follow the batch: %s
Solution: Process them on their own, then try again
"""
                )
                % (self.id, ", ".join(stuck.mapped("display_name")))
            )
            raise UserError(error_message)

    @ssi_decorator.post_open_action()
    def _10_open_workloads(self):
        """Open the draft and waiting documents of the batch.

        :return: nothing
        """
        self.ensure_one()
        workloads = self.workload_ids.filtered(
            lambda r: r.state in ("draft", "confirm")
        )
        workloads.with_context(bypass_policy_check=True).action_open()
        self._check_workloads_reached(workloads, "open")

    @ssi_decorator.post_done_action()
    def _10_done_workloads(self):
        """Finish the documents of the batch that are on progress.

        :return: nothing
        """
        self.ensure_one()
        workloads = self.workload_ids.filtered(lambda r: r.state == "open")
        workloads.with_context(bypass_policy_check=True).action_done()
        self._check_workloads_reached(workloads, "done")

    @ssi_decorator.pre_cancel_check()
    def _10_check_no_done_workload(self):
        """Refuse to cancel a batch that has a finished document.

        :raises UserError: when a document of the batch is done.
        """
        self.ensure_one()
        done = self.workload_ids.filtered(lambda r: r.state == "done")
        if done:
            error_message = (
                _(
                    """
Context: Cancel teacher workload batch
Database ID: %s
Problem: These teacher workloads are already done: %s
Solution: A batch with finished documents cannot be cancelled
"""
                )
                % (self.id, ", ".join(done.mapped("display_name")))
            )
            raise UserError(error_message)

    @ssi_decorator.post_cancel_action()
    def _10_cancel_workloads(self):
        """Cancel the documents of the batch, with the same reason.

        :return: nothing
        """
        self.ensure_one()
        workloads = self.workload_ids.filtered(lambda r: r.state != "cancel")
        workloads.with_context(bypass_policy_check=True).action_cancel(
            cancel_reason=self.cancel_reason_id
        )
        self._check_workloads_reached(workloads, "cancel")

    @ssi_decorator.post_restart_action()
    def _10_restart_workloads(self):
        """Restart the cancelled documents of the batch.

        :return: nothing
        """
        self.ensure_one()
        workloads = self.workload_ids.filtered(lambda r: r.state == "cancel")
        workloads.with_context(bypass_policy_check=True).action_restart()
        self._check_workloads_reached(workloads, "draft")
