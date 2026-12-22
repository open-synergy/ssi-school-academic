# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from datetime import date as datetime_date

from odoo import _, api, fields, models
from odoo.exceptions import UserError

from odoo.addons.ssi_decorator import ssi_decorator

DRAFT_ONLY = {"draft": [("readonly", False)]}


class SchoolStudyGroup(models.Model):
    """Represents a subject class group of one school, term and grade.

    A group gathers the students who chose one subject, whatever their
    homeroom. Its members are the subject choices that name it. A
    teaching assignment line or a score sheet can name a group instead
    of a homeroom. A group is draft, then open, then done or cancelled.
    """

    _name = "school_study_group"
    _inherit = [
        "mixin.transaction_cancel",
        "mixin.transaction_done",
        "mixin.transaction_open",
    ]
    _description = "Subject Class Group"

    _automatically_insert_view_element = True
    _statusbar_visible_label = "draft,open,done"
    _policy_field_order = [
        "open_ok",
        "done_ok",
        "cancel_ok",
        "restart_ok",
        "manual_number_ok",
    ]
    _header_button_order = [
        "action_open",
        "action_done",
        "%(ssi_transaction_cancel_mixin.base_select_cancel_reason_action)d",
        "action_restart",
    ]
    _state_filter_order = ["dom_draft", "dom_open", "dom_done", "dom_cancel"]
    _create_sequence_state = "open"

    date = fields.Date(
        string="Date",
        default=lambda r: datetime_date.today(),
        required=True,
        readonly=True,
        states=DRAFT_ONLY,
        help="Date the group was created.",
    )
    school_id = fields.Many2one(
        string="School",
        comodel_name="school",
        required=True,
        ondelete="restrict",
        readonly=True,
        states=DRAFT_ONLY,
        help="School of the group.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        required=True,
        ondelete="restrict",
        readonly=True,
        states=DRAFT_ONLY,
        help="Academic term the group runs in.",
    )
    academic_year_id = fields.Many2one(
        string="Academic Year",
        comodel_name="school_academic_year",
        related="academic_term_id.year_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Academic year of the Academic Term.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        required=True,
        ondelete="restrict",
        readonly=True,
        states=DRAFT_ONLY,
        help="Grade of the students of the group.",
    )
    allowed_subject_ids = fields.Many2many(
        string="Allowed Subjects",
        comodel_name="school_subject",
        compute="_compute_allowed_subject_ids",
        compute_sudo=True,
        help="Subjects of the open curriculum that students choose.",
    )
    subject_id = fields.Many2one(
        string="Subject",
        comodel_name="school_subject",
        required=True,
        ondelete="restrict",
        readonly=True,
        states=DRAFT_ONLY,
        domain="[('id', 'in', allowed_subject_ids)]",
        help="Subject the group is formed for.",
    )
    curriculum_line_id = fields.Many2one(
        string="Curriculum Line",
        comodel_name="school_curriculum_line",
        compute="_compute_curriculum_line_id",
        store=True,
        compute_sudo=True,
        help="Line of the open curriculum of the subject. It does not "
        "change once the group is open.",
    )
    category_rule_id = fields.Many2one(
        string="Category Rule",
        comodel_name="school_curriculum_category_rule",
        compute="_compute_category_rule_id",
        store=True,
        compute_sudo=True,
        help="Category rule of the curriculum line.",
    )
    selection_basis = fields.Selection(
        string="Selection Basis",
        related="category_rule_id.selection_basis",
        compute_sudo=True,
        readonly=True,
        help="Who decides the choice of the subject.",
    )
    weekly_hours = fields.Integer(
        string="Weekly Hours",
        compute="_compute_weekly_hours",
        store=True,
        readonly=False,
        compute_sudo=True,
        help="Lesson hours per week, taken from the curriculum line.",
    )
    capacity = fields.Integer(
        string="Capacity",
        compute="_compute_capacity",
        store=True,
        readonly=False,
        compute_sudo=True,
        help="Maximum number of members. Zero means no limit.",
    )
    member_ids = fields.One2many(
        string="Members",
        comodel_name="school_enrollment_subject",
        inverse_name="study_group_id",
        readonly=True,
        help="Subject choices of the students of the group.",
    )
    member_count = fields.Integer(
        string="Member Count",
        compute="_compute_member_count",
        store=True,
        compute_sudo=True,
        help="Number of members that are not excluded.",
    )
    seat_available = fields.Integer(
        string="Seat Available",
        compute="_compute_member_count",
        store=True,
        compute_sudo=True,
        help="Capacity minus member count. Zero without a limit.",
    )
    homeroom_ids = fields.Many2many(
        string="Homerooms",
        comodel_name="school_homeroom",
        relation="school_study_group_homeroom_rel",
        column1="study_group_id",
        column2="homeroom_id",
        compute="_compute_homeroom_ids",
        store=True,
        compute_sudo=True,
        help="Homerooms the members come from.",
    )
    teaching_assignment_line_ids = fields.One2many(
        string="Teaching Assignment Lines",
        comodel_name="school_teaching_assignment_line",
        inverse_name="study_group_id",
        readonly=True,
        help="Teaching assignment lines of the group.",
    )
    main_teacher_id = fields.Many2one(
        string="Main Teacher",
        comodel_name="school_teacher",
        compute="_compute_main_teacher_id",
        compute_sudo=True,
        help="Teacher of the active main teaching assignment line.",
    )
    score_sheet_ids = fields.One2many(
        string="Score Sheets",
        comodel_name="school_score_sheet",
        inverse_name="study_group_id",
        readonly=True,
        help="Score sheets of the group.",
    )
    previous_group_id = fields.Many2one(
        string="Previous Group",
        comodel_name="school_study_group",
        ondelete="set null",
        readonly=True,
        copy=False,
        help="Group of the previous term this group was copied from.",
    )
    note = fields.Text(string="Note", help="Free note about the group.")

    @api.depends("school_id", "academic_term_id", "grade_id")
    def _compute_allowed_subject_ids(self):
        """Take the subjects of the choice rules of the curriculum."""
        for record in self:
            result = self.env["school_subject"]
            for rule in record._get_curriculum().category_rule_ids.filtered(
                lambda r, record=record: r.rule_type == "choice"
                and r.selection_basis in ("religion", "student", "individual")
                and r.grade_id == record.grade_id
            ):
                result |= rule._get_lines().mapped("subject_id")
            record.allowed_subject_ids = result

    def _get_curriculum(self):
        """Return the open curriculum of the school, year and grade.

        :return: the open curriculum, empty when there is none
        :rtype: recordset of ``school_curriculum``
        """
        self.ensure_one()
        curriculum_model = self.env["school_curriculum"].sudo()
        if not (self.school_id and self.academic_term_id and self.grade_id):
            return curriculum_model
        return curriculum_model.search(
            [
                ("state", "=", "open"),
                ("school_id", "=", self.school_id.id),
                ("academic_year_id", "=", self.academic_term_id.year_id.id),
                ("grade_id", "=", self.grade_id.id),
            ],
            limit=1,
        )

    @api.depends("school_id", "academic_term_id", "grade_id", "subject_id")
    def _compute_curriculum_line_id(self):
        """Find the line of the subject, frozen once the group is open."""
        for record in self:
            result = record.curriculum_line_id
            if record.state == "draft" or not result:
                result = record._get_curriculum().line_ids.filtered(
                    lambda r, record=record: r.subject_id == record.subject_id
                )[:1]
            record.curriculum_line_id = result

    @api.depends("curriculum_line_id")
    def _compute_category_rule_id(self):
        """Take the category rule of the curriculum line."""
        for record in self:
            line = record.curriculum_line_id
            record.category_rule_id = line.curriculum_id.category_rule_ids.filtered(
                lambda r, line=line: r.grade_id == line.grade_id
                and r.category_id == line.category_id
            )[:1]

    @api.depends("curriculum_line_id")
    def _compute_weekly_hours(self):
        """Take the weekly hours of the curriculum line as default."""
        for record in self:
            record.weekly_hours = record.curriculum_line_id.weekly_hours

    @api.depends("category_rule_id")
    def _compute_capacity(self):
        """Take the group capacity of the category rule as default."""
        for record in self:
            record.capacity = record.category_rule_id.group_capacity

    @api.depends("member_ids", "member_ids.excluded", "capacity")
    def _compute_member_count(self):
        """Count the members that are not excluded and the free seats."""
        for record in self:
            count = len(record.member_ids.filtered(lambda r: not r.excluded))
            record.member_count = count
            record.seat_available = record.capacity - count if record.capacity else 0

    @api.depends("member_ids.enrollment_id.homeroom_id")
    def _compute_homeroom_ids(self):
        """Collect the homerooms of the members."""
        for record in self:
            record.homeroom_ids = record.member_ids.mapped("enrollment_id.homeroom_id")

    @api.depends(
        "teaching_assignment_line_ids.role",
        "teaching_assignment_line_ids.ended",
        "teaching_assignment_line_ids.assignment_id.state",
    )
    def _compute_main_teacher_id(self):
        """Take the teacher of the active main line."""
        for record in self:
            lines = record.teaching_assignment_line_ids.filtered(
                lambda r: r.role == "main"
                and not r.ended
                and r.assignment_id.state != "terminate"
            )
            record.main_teacher_id = lines[:1].teacher_id

    @api.onchange("school_id", "academic_term_id", "grade_id")
    def onchange_subject_id(self):
        """Clear the subject when the school, term or grade changes."""
        self.subject_id = False

    @api.onchange("member_ids", "capacity")
    def onchange_capacity_warning(self):
        """Warn when the members do not fit the capacity.

        :return: a warning dict, or None
        """
        if self.capacity and len(self.member_ids) > self.capacity:
            return {
                "warning": {
                    "title": _("Over capacity"),
                    "message": _("The group has more members than its capacity."),
                }
            }
        return None

    @ssi_decorator.pre_open_check()
    def _10_check_capacity(self):
        """Refuse to open a group with more members than its capacity.

        :raises UserError: when the capacity is exceeded.
        """
        self.ensure_one()
        if self.capacity and self.member_count > self.capacity:
            self._raise_group_error(
                _("Open group"),
                _("The group has more members than its capacity."),
                _("Move members to another group or raise the capacity"),
            )

    @ssi_decorator.pre_cancel_check()
    def _10_check_no_score_sheet(self):
        """Refuse to cancel a group with a score sheet that is not draft.

        :raises UserError: when such a score sheet exists.
        """
        self.ensure_one()
        sheets = self.sudo().score_sheet_ids
        if sheets.filtered(lambda r: r.state not in ("draft", "cancel")):
            self._raise_group_error(
                _("Cancel group"),
                _("A score sheet of the group is not draft."),
                _("Cancel the score sheets first"),
            )

    def unlink(self):
        """Delete draft groups only.

        :return: True
        :rtype: bool
        :raises UserError: when a group is not draft.
        """
        for record in self.filtered(lambda r: r.state != "draft"):
            record._raise_group_error(
                _("Delete group"),
                _("Only draft groups can be deleted."),
                _("Cancel and restart the group first"),
            )
        return super().unlink()

    def action_add_members(self):
        """Open the wizard that adds members to the group.

        :return: an ``ir.actions.act_window`` dict
        """
        self.ensure_one()
        action = self.env.ref(
            "ssi_school_academic.school_study_group_add_members_action"
        ).read()[0]
        action["context"] = {"default_study_group_id": self.id}
        return action

    def _raise_group_error(self, context, problem, solution):
        """Raise the error of a refused group operation.

        :param str context: translated name of the operation.
        :param str problem: translated sentence saying what is wrong.
        :param str solution: translated sentence saying how to fix it.
        :raises UserError: always.
        """
        self.ensure_one()
        error_message = (
            _(
                """
Document: Subject Class Group
Context: %s
Database ID: %s
Problem: %s
Solution: %s
"""
            )
            % (context, self.id, problem, solution)
        )
        raise UserError(error_message)

    @api.model
    def _get_policy_field(self):
        res = super()._get_policy_field()
        res += [
            "open_ok",
            "done_ok",
            "cancel_ok",
            "restart_ok",
            "manual_number_ok",
        ]
        return res

    @ssi_decorator.insert_on_form_view()
    def _insert_form_element(self, view_arch):
        if self._automatically_insert_view_element:
            view_arch = self._reconfigure_statusbar_visible(view_arch)
        return view_arch
