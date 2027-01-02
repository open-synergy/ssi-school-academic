# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

from odoo.addons.ssi_decorator import ssi_decorator

# States in which the realization may be computed again.
RECOMPUTE_STATES = ("draft", "confirm", "open")


class SchoolTeacherWorkload(models.Model):
    """Represents the teaching hour workload of one teacher.

    One document holds the mandatory weekly teaching hours (JP) of a
    teacher in a school for an academic year, and the realization of
    each academic term taken from the documents of the assigned duties:
    teaching assignments, co-curricular assessments, homerooms and
    additional duty assignments. It is made in draft, confirmed,
    approved and thereby opened, and then finished. The realization is
    only computed on request or by a scheduled job, and it is frozen
    once the document is done. A teacher has at most one document that
    is not cancelled per school and academic year.
    """

    _name = "school_teacher_workload"
    _inherit = [
        "mixin.transaction_cancel",
        "mixin.transaction_done",
        "mixin.transaction_open",
        "mixin.transaction_confirm",
    ]
    _description = "School Teacher Workload"
    _order = "academic_year_id desc, teacher_id, id"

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
        help="Company the teacher workload belongs to.",
    )
    teacher_id = fields.Many2one(
        string="Teacher",
        comodel_name="school_teacher",
        required=True,
        ondelete="restrict",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Teacher whose workload is recorded.",
    )
    employee_id = fields.Many2one(
        string="Employee",
        comodel_name="hr.employee",
        related="teacher_id.employee_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Employee record of the teacher.",
    )
    school_id = fields.Many2one(
        string="School",
        comodel_name="school",
        required=True,
        ondelete="restrict",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="School the workload is counted for.",
    )
    academic_year_id = fields.Many2one(
        string="Academic Year",
        comodel_name="school_academic_year",
        required=True,
        ondelete="restrict",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Academic year the workload is counted for. One term line "
        "is made for each of its academic terms.",
    )
    mandatory_weekly_hours = fields.Integer(
        string="Mandatory Weekly Hours",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Teaching hours (JP) per week the teacher must carry. It is "
        "filled from the School and may be changed while draft.",
    )
    batch_id = fields.Many2one(
        string="Workload Batch",
        comodel_name="school_teacher_workload_batch",
        ondelete="restrict",
        readonly=True,
        copy=False,
        help="Batch that made this document. Empty when it was made by " "hand.",
    )
    term_ids = fields.One2many(
        string="Terms",
        comodel_name="school_teacher_workload_term",
        inverse_name="workload_id",
        readonly=True,
        copy=False,
        help="Realization of the workload per academic term.",
    )
    has_lack = fields.Boolean(
        string="Has Lack",
        compute="_compute_has_lack",
        store=True,
        compute_sudo=True,
        help="At least one term carries fewer face to face hours than " "required.",
    )
    has_excess = fields.Boolean(
        string="Has Excess",
        compute="_compute_has_excess",
        store=True,
        compute_sudo=True,
        help="At least one term carries more face to face hours than " "required.",
    )
    is_over_limit = fields.Boolean(
        string="Over Limit",
        compute="_compute_is_over_limit",
        store=True,
        compute_sudo=True,
        help="At least one term has more face to face hours than the "
        "maximum allowed per week.",
    )

    @ssi_decorator.insert_on_form_view()
    def _insert_form_element(self, view_arch):
        if self._automatically_insert_view_element:
            view_arch = self._reconfigure_statusbar_visible(view_arch)
        return view_arch

    @api.model
    def _get_policy_field(self):
        res = super(SchoolTeacherWorkload, self)._get_policy_field()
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

    @api.model_create_multi
    def create(self, vals_list):
        """Create the documents with one term line per academic term.

        :param list vals_list: values of the documents to create.
        :return: the new documents.
        :rtype: recordset of ``school_teacher_workload``
        """
        records = super().create(vals_list)
        records._sync_terms()
        return records

    def write(self, vals):
        """Write the documents and follow a change of academic year.

        :param dict vals: values to write.
        :return: True
        :rtype: bool
        """
        result = super().write(vals)
        if "academic_year_id" in vals:
            self._sync_terms()
        return result

    @api.depends("term_ids.lack_hours")
    def _compute_has_lack(self):
        """Tell whether any term lacks face to face hours."""
        for record in self:
            result = any(term.lack_hours > 0 for term in record.term_ids)
            record.has_lack = result

    @api.depends("term_ids.excess_hours")
    def _compute_has_excess(self):
        """Tell whether any term exceeds the required hours."""
        for record in self:
            result = any(term.excess_hours > 0 for term in record.term_ids)
            record.has_excess = result

    @api.depends("term_ids.is_over_limit")
    def _compute_is_over_limit(self):
        """Tell whether any term is over the face to face maximum."""
        for record in self:
            result = any(record.term_ids.mapped("is_over_limit"))
            record.is_over_limit = result

    @api.onchange("school_id")
    def onchange_mandatory_weekly_hours(self):
        """Take the mandatory hours of the chosen school."""
        self.mandatory_weekly_hours = self.school_id.teacher_mandatory_weekly_hours

    @api.constrains("teacher_id", "school_id", "academic_year_id", "state")
    def _check_unique_teacher_school_year(self):
        """Check for another document of the same teacher and year.

        Cancelled documents are ignored on both sides.

        :raises ValidationError: when a second document that is not
            cancelled exists for the teacher, school and year.
        """
        for record in self.sudo():
            if record.state == "cancel":
                continue
            domain = [
                ("id", "!=", record.id),
                ("teacher_id", "=", record.teacher_id.id),
                ("school_id", "=", record.school_id.id),
                ("academic_year_id", "=", record.academic_year_id.id),
                ("state", "!=", "cancel"),
            ]
            if self.sudo().search_count(domain):
                error_message = (
                    _(
                        """
Context: Save teacher workload
Database ID: %s
Problem: This teacher already has a workload in this school and academic year.
Solution: Use the existing teacher workload
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _sync_terms(self):
        """Make the term lines match the academic year.

        A term line is made for every academic term of the academic
        year that has none, and term lines of another year are deleted.

        :return: nothing
        """
        term_model = self.env["school_teacher_workload_term"].sudo()
        for record in self.sudo():
            terms = self.env["school_academic_term"].search(
                [("year_id", "=", record.academic_year_id.id)]
            )
            record.term_ids.filtered(lambda r: r.academic_term_id not in terms).unlink()
            missing = terms - record.term_ids.mapped("academic_term_id")
            term_model.create(
                [
                    {"workload_id": record.id, "academic_term_id": term.id}
                    for term in missing
                ]
            )

    def action_recompute_realization(self):
        """Compute the realization of the documents again.

        The lines of every term are deleted and built again from the
        source documents. The user must be in a state where the numbers
        are not yet frozen.

        :return: nothing
        :raises UserError: when a document is not draft, waiting for
            approval or on progress.
        """
        self.check_access_rights("write")
        self.check_access_rule("write")
        for record in self:
            record._check_recompute_state()
        for record in self.sudo():
            record._recompute_realization()

    def _check_recompute_state(self):
        """Refuse a recompute in a state where the numbers are frozen.

        :raises UserError: when the state does not allow a recompute.
        """
        self.ensure_one()
        if self.state not in RECOMPUTE_STATES:
            error_message = (
                _(
                    """
Context: Recompute teacher workload realization
Database ID: %s
Problem: The realization is frozen in this state.
Solution: Only recompute a draft, waiting or on progress document
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)

    def _recompute_realization(self):
        """Delete and build again the realization lines of the document.

        :return: nothing
        """
        self.ensure_one()
        self._sync_terms()
        self.term_ids.mapped("line_ids").unlink()
        line_model = self.env["school_teacher_workload_line"].sudo()
        for term in self.term_ids:
            values = self._get_realization_line_values(term)
            line_model.create(values)

    def _get_realization_categories(self):
        """Return the categories that provide realization lines.

        Extension point: a glue module appends its category and adds a
        ``_prepare_<category>_line_values`` method.

        :return: list of category keys
        :rtype: list
        """
        return [
            "intracurricular",
            "co_curricular",
            "co_curricular_coordinator",
            "homeroom",
            "additional_duty",
        ]

    def _get_realization_line_values(self, term):
        """Gather the line values of all categories for one term.

        :param term: ``school_teacher_workload_term`` record
        :return: list of value dicts of realization lines
        :rtype: list
        """
        self.ensure_one()
        result = []
        for category in self._get_realization_categories():
            method = getattr(self, "_prepare_%s_line_values" % category)
            result += method(term)
        return result

    def _get_line_count_type(self, category, job=False):
        """Return how the hours of a line count toward the obligation.

        Extension point: a glue module overrides it for its own
        categories.

        :param str category: category key of the line
        :param job: ``hr.job`` record of an additional duty, or False
        :return: ``face_to_face``, ``other_duty`` or ``structural``
        :rtype: str
        """
        self.ensure_one()
        if category in ("intracurricular", "co_curricular"):
            return "face_to_face"
        if job and job.teaching_hour_limit_group == "structural":
            return "structural"
        return "other_duty"

    def _prepare_line_values(
        self, term, category, hours, source, description, job=False
    ):
        """Build the values of one realization line.

        :param term: ``school_teacher_workload_term`` record
        :param str category: category key of the line
        :param float hours: teaching hours per week
        :param source: record the hours come from
        :param str description: text describing the source
        :param job: ``hr.job`` record of an additional duty, or False
        :return: value dict of ``school_teacher_workload_line``
        :rtype: dict
        """
        self.ensure_one()
        return {
            "term_id": term.id,
            "category": category,
            "count_type": self._get_line_count_type(category, job),
            "hours": hours,
            "description": description,
            "source_model": source._name,
            "source_id": source.id,
        }

    def _get_intracurricular_criteria(self, term):
        """Return the domain of teaching assignment lines of a term.

        :param term: ``school_teacher_workload_term`` record
        :return: search domain of ``school_teaching_assignment_line``
        :rtype: list
        """
        self.ensure_one()
        return [
            ("teacher_id", "=", self.teacher_id.id),
            ("academic_term_id", "=", term.academic_term_id.id),
            ("ended", "=", False),
            ("assignment_id.state", "not in", ["terminate", "cancel"]),
            "|",
            ("homeroom_id.school_id", "=", self.school_id.id),
            ("study_group_id.school_id", "=", self.school_id.id),
        ]

    def _prepare_intracurricular_line_values(self, term):
        """Build the lines of the subjects the teacher teaches.

        The hours of an assistant are multiplied by the co-teaching
        hour factor of the school.

        :param term: ``school_teacher_workload_term`` record
        :return: list of value dicts
        :rtype: list
        """
        self.ensure_one()
        lines = self.env["school_teaching_assignment_line"].search(
            self._get_intracurricular_criteria(term)
        )
        result = []
        for line in lines:
            hours = float(line.weekly_hours)
            if line.role == "assistant":
                hours = hours * self.school_id.co_teaching_hour_factor
            result.append(
                self._prepare_line_values(
                    term,
                    "intracurricular",
                    hours,
                    line,
                    line.subject_id.name,
                )
            )
        return result

    def _get_co_curricular_criteria(self, term, role):
        """Return the domain of co-curricular teacher lines of a term.

        :param term: ``school_teacher_workload_term`` record
        :param str role: ``facilitator`` or ``coordinator``
        :return: search domain of the assessment teacher model
        :rtype: list
        """
        self.ensure_one()
        return [
            ("teacher_id", "=", self.teacher_id.id),
            ("role", "=", role),
            ("academic_term_id", "=", term.academic_term_id.id),
            ("assessment_id.state", "!=", "cancel"),
            ("assessment_id.homeroom_id.school_id", "=", self.school_id.id),
        ]

    def _prepare_co_curricular_role_line_values(self, term, role, category):
        """Build the lines of one co-curricular role.

        :param term: ``school_teacher_workload_term`` record
        :param str role: ``facilitator`` or ``coordinator``
        :param str category: category key of the lines
        :return: list of value dicts
        :rtype: list
        """
        self.ensure_one()
        lines = self.env["school_co_curricular_assessment_teacher"].search(
            self._get_co_curricular_criteria(term, role)
        )
        return [
            self._prepare_line_values(
                term,
                category,
                float(line.weekly_hours),
                line,
                line.assessment_id.co_curricular_id.name,
            )
            for line in lines
        ]

    def _prepare_co_curricular_line_values(self, term):
        """Build the lines of the projects the teacher facilitates.

        :param term: ``school_teacher_workload_term`` record
        :return: list of value dicts
        :rtype: list
        """
        return self._prepare_co_curricular_role_line_values(
            term, "facilitator", "co_curricular"
        )

    def _prepare_co_curricular_coordinator_line_values(self, term):
        """Build the lines of the projects the teacher coordinates.

        :param term: ``school_teacher_workload_term`` record
        :return: list of value dicts
        :rtype: list
        """
        return self._prepare_co_curricular_role_line_values(
            term, "coordinator", "co_curricular_coordinator"
        )

    def _get_homeroom_criteria(self, term):
        """Return the domain of the homerooms of the teacher in a term.

        :param term: ``school_teacher_workload_term`` record
        :return: search domain of ``school_homeroom``
        :rtype: list
        """
        self.ensure_one()
        return [
            ("state", "=", "open"),
            ("school_id", "=", self.school_id.id),
            ("academic_term_id", "=", term.academic_term_id.id),
            ("teacher_id", "=", self.teacher_id.id),
            ("homeroom_teacher_weekly_hours", ">", 0),
        ]

    def _prepare_homeroom_line_values(self, term):
        """Build the lines of the homerooms the teacher leads.

        :param term: ``school_teacher_workload_term`` record
        :return: list of value dicts
        :rtype: list
        """
        self.ensure_one()
        homerooms = self.env["school_homeroom"].search(
            self._get_homeroom_criteria(term)
        )
        return [
            self._prepare_line_values(
                term,
                "homeroom",
                float(homeroom.homeroom_teacher_weekly_hours),
                homeroom,
                homeroom.grade_class_id.name,
            )
            for homeroom in homerooms
        ]

    def _get_additional_duty_criteria(self, term):
        """Return the domain of additional duties running in a term.

        :param term: ``school_teacher_workload_term`` record
        :return: search domain of the additional duty assignment
        :rtype: list
        """
        self.ensure_one()
        academic_term = term.academic_term_id
        return [
            ("employee_id", "=", self.employee_id.id),
            ("state", "in", ["open", "done"]),
            ("additional_job_id.teaching_hour_equivalent", ">", 0),
            ("date", "<=", academic_term.date_end),
            "|",
            ("date_end", "=", False),
            ("date_end", ">=", academic_term.date_start),
        ]

    def _prepare_additional_duty_line_values(self, term):
        """Build the lines of the duties without a transaction.

        :param term: ``school_teacher_workload_term`` record
        :return: list of value dicts
        :rtype: list
        """
        self.ensure_one()
        duties = self.env["employee_other_duties_assignment"].search(
            self._get_additional_duty_criteria(term)
        )
        return [
            self._prepare_line_values(
                term,
                "additional_duty",
                float(duty.additional_job_id.teaching_hour_equivalent),
                duty,
                duty.additional_job_id.name,
                job=duty.additional_job_id,
            )
            for duty in duties
        ]
