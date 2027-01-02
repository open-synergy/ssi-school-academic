# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from datetime import date as datetime_date

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

from odoo.addons.ssi_decorator import ssi_decorator


class SchoolCoCurricularAssessment(models.Model):
    """Represents the co-curricular assessment of one homeroom.

    The homeroom teacher fills one assessment per homeroom, report
    type and co-curricular module. It lists the dimensions that are
    graded with a description for each of them, and the predicate of
    every student in every dimension. It is made in draft, confirmed
    and approved, and thereby done. Only an assessment that is done is
    read when the report card is computed. A homeroom has at most one
    assessment that is not cancelled per report type and module. The
    header and the lines can only be changed while the assessment is in
    draft.
    """

    _name = "school_co_curricular_assessment"
    _inherit = [
        "mixin.transaction_cancel",
        "mixin.transaction_done",
        "mixin.transaction_confirm",
    ]
    _description = "School Co-Curricular Assessment"
    _order = "date desc, id desc"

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

    # Fields that can only be written while the assessment is draft.
    _draft_only_fields = [
        "date",
        "homeroom_id",
        "term_type",
        "co_curricular_id",
        "dimension_ids",
        "score_ids",
        "score_table_ids",
        "student_ids",
        "teacher_ids",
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
        help="Date of the assessment. It is also the date the document "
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
        help="Open homeroom that is assessed. The students are the "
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
    term_type = fields.Selection(
        string="Term Type",
        selection=[
            ("mid_term", "Mid-Term"),
            ("final", "Final"),
        ],
        required=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Kind of report card the assessment is read by: Mid-Term "
        "= mid-term report card, Final = end-of-term report card.",
    )
    co_curricular_id = fields.Many2one(
        string="Co-Curricular",
        comodel_name="school_co_curricular",
        required=True,
        ondelete="restrict",
        domain="[('grade_id', '=', grade_id),"
        " ('academic_term_id', '=', academic_term_id),"
        " ('term_type', '=', term_type)]",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Co-curricular module that is assessed. It must be a "
        "module of the grade, the term and the term type.",
    )
    dimension_ids = fields.One2many(
        string="Dimensions",
        comodel_name="school_co_curricular_assessment_dimension",
        inverse_name="assessment_id",
        readonly=True,
        states={"draft": [("readonly", False)]},
        copy=True,
        help="Dimensions that are graded, with the description the "
        "homeroom teacher writes for each of them.",
    )
    score_ids = fields.One2many(
        string="Scores",
        comodel_name="school_co_curricular_assessment_score",
        inverse_name="assessment_id",
        readonly=True,
        states={"draft": [("readonly", False)]},
        copy=True,
        help="Predicate of every student in every dimension.",
    )
    score_table_ids = fields.One2many(
        string="Table Scores",
        comodel_name="school_co_curricular_assessment_score",
        inverse_name="assessment_id",
        readonly=True,
        states={"draft": [("readonly", False)]},
        copy=False,
        help="Same lines as Scores, filled with the predicates of the "
        "predicate table of the co-curricular module.",
    )
    student_ids = fields.One2many(
        string="Students",
        comodel_name="school_co_curricular_assessment_student",
        inverse_name="assessment_id",
        readonly=True,
        states={"draft": [("readonly", False)]},
        copy=False,
        help="One row per student of the homeroom: the activity photos "
        "with a caption each. They are copied to the report card of "
        "the student when the assessment is done.",
    )
    teacher_ids = fields.One2many(
        string="Teachers",
        comodel_name="school_co_curricular_assessment_teacher",
        inverse_name="assessment_id",
        readonly=True,
        states={"draft": [("readonly", False)]},
        copy=True,
        help="Facilitators and project coordinator of the project, with "
        "the teaching hours per week of each of them.",
    )
    photo_slot_count = fields.Integer(
        string="Activity Photo Slots",
        compute="_compute_photo_slot_count",
        store=False,
        compute_sudo=True,
        help="Number of activity photos a student row may hold. It is "
        "the highest slot count of the active report card types of the "
        "term type that apply to the grade of the assessment. 0 means "
        "no photos.",
    )
    predicate_id = fields.Many2one(
        string="Predicate Table",
        comodel_name="school_score_predicate",
        related="co_curricular_id.predicate_id",
        compute_sudo=True,
        readonly=True,
        help="Predicate table of the selected Co-Curricular. Empty means "
        "the four default predicates.",
    )
    generate_lines_ok = fields.Boolean(
        string="Can Generate Lines",
        compute="_compute_policy",
        store=False,
        compute_sudo=True,
        help="Policy that determines whether the Generate Lines button " "is visible.",
    )

    @api.depends("grade_id", "term_type")
    def _compute_photo_slot_count(self):
        """Compute the activity photo slots of the assessment.

        Asks the report card type for the slots of the grade and the
        term type of the assessment, so the limit follows the type
        configuration.
        """
        type_model = self.env["school_report_card_type"]
        for record in self:
            record.photo_slot_count = type_model._get_photo_slot_count(
                record.grade_id, record.term_type
            )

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
        ]
        res += policy_field
        return res

    def write(self, vals):
        """Write the assessment and refuse changes outside draft.

        :param dict vals: values to write.
        :return: True
        :rtype: bool
        :raises ValidationError: when a field that is only editable in
            draft is written on an assessment that is not draft.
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
Document: School Co-Curricular Assessment
Context: Change assessment
Database ID: %s
Problem: The assessment can only be changed in draft state.
Solution: Restart the document before changing it
"""
            )
            % (self.id,)
        )
        raise ValidationError(error_message)

    def action_generate_lines(self):
        """Fill the dimension lines and the score lines.

        Replaces every dimension line with one line per active
        dimension, every score line with one line per open
        enrollment of the homeroom and per dimension, and every
        student row with one row per open enrollment. The button is
        shown according to the ``generate_lines_ok`` policy.

        :return: nothing
        """
        for record in self.sudo():
            record._generate_lines()

    def _generate_lines(self):
        """Replace the dimension lines, the score lines and the rows.

        :raises ValidationError: when the assessment is not draft.
        :return: nothing
        """
        self.ensure_one()
        if self.state != "draft":
            self._raise_not_draft()
        dimensions = self.env["school_co_curricular_dimension"].search([])
        enrollments = self.homeroom_id.enrollment_ids.filtered(
            lambda r: r.state == "open"
        )
        self.dimension_ids.unlink()
        self.score_ids.unlink()
        self.student_ids.unlink()
        self.env["school_co_curricular_assessment_dimension"].create(
            [
                {"assessment_id": self.id, "dimension_id": dimension.id}
                for dimension in dimensions
            ]
        )
        self.env["school_co_curricular_assessment_score"].create(
            [
                {
                    "assessment_id": self.id,
                    "enrollment_id": enrollment.id,
                    "dimension_id": dimension.id,
                }
                for enrollment in enrollments
                for dimension in dimensions
            ]
        )
        self.env["school_co_curricular_assessment_student"].create(
            [
                {"assessment_id": self.id, "enrollment_id": enrollment.id}
                for enrollment in enrollments
            ]
        )

    def _upsert_student_lines(self):
        """Add the student rows of the enrollments that have none.

        A row is added for each open enrollment of the homeroom that
        has no row on the assessment yet. The rows that exist are kept
        as they are, with their photos, so it never removes what the
        person in charge entered.

        :return: nothing
        """
        for record in self:
            enrollments = record.homeroom_id.enrollment_ids.filtered(
                lambda r: r.state == "open"
            )
            existing = record.student_ids.mapped("enrollment_id")
            self.env["school_co_curricular_assessment_student"].create(
                [
                    {"assessment_id": record.id, "enrollment_id": enrollment.id}
                    for enrollment in enrollments - existing
                ]
            )

    @ssi_decorator.post_done_action()
    def _50_add_report_card_co_curricular(self):
        """Add the assessment to the draft report cards of its homeroom.

        Post-done hook: every draft report card of the homeroom whose
        type has the term type of the assessment gets a co-curricular
        line, without computing the scores. Runs on the sudo record of
        ``action_done``, so the search ignores the record rules of the
        approver.

        :return: nothing
        """
        self.ensure_one()
        report_cards = self.env["school_report_card"].search(
            [
                ("state", "=", "draft"),
                ("homeroom_id", "=", self.homeroom_id.id),
                ("type_id.term_type", "=", self.term_type),
            ]
        )
        for report_card in report_cards:
            report_card._add_co_curricular_assessment(self)

    @api.constrains("homeroom_id", "term_type", "co_curricular_id", "state")
    def _check_unique_assessment(self):
        """Check that an assessment is made once per homeroom.

        Cancelled assessments are not counted. The search ignores the
        record rules, so an assessment of another user is counted too.

        :raises ValidationError: when another assessment that is not
            cancelled exists for the same homeroom, term type and
            co-curricular module.
        """
        for record in self.filtered(lambda r: r.state != "cancel"):
            domain = [
                ("id", "!=", record.id),
                ("homeroom_id", "=", record.homeroom_id.id),
                ("term_type", "=", record.term_type),
                ("co_curricular_id", "=", record.co_curricular_id.id),
                ("state", "!=", "cancel"),
            ]
            if self.sudo().search_count(domain):
                error_message = (
                    _(
                        """
Document: School Co-Curricular Assessment
Context: Save assessment
Database ID: %s
Problem: The homeroom already has an assessment for this term type \
and co-curricular.
Solution: Cancel the other assessment or choose another co-curricular
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)
