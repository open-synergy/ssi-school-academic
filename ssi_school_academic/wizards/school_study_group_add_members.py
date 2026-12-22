# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class SchoolStudyGroupAddMembers(models.TransientModel):
    """Adds members to one subject class group.

    Offers the choices of the subject that have no group yet. For an
    individual rule, open enrollments without a choice can be picked,
    and their choice is made with source ``individual``.
    """

    _name = "school_study_group_add_members"
    _description = "Add Members to Subject Class Group"

    study_group_id = fields.Many2one(
        string="Subject Class Group",
        comodel_name="school_study_group",
        required=True,
        ondelete="cascade",
        help="Group that receives the members.",
    )
    selection_basis = fields.Selection(
        string="Selection Basis",
        related="study_group_id.selection_basis",
        help="Who decides the choice of the subject.",
    )
    allowed_choice_ids = fields.Many2many(
        string="Allowed Choices",
        comodel_name="school_enrollment_subject",
        compute="_compute_allowed",
        compute_sudo=True,
        help="Choices of the subject without a group.",
    )
    allowed_enrollment_ids = fields.Many2many(
        string="Allowed Enrollments",
        comodel_name="school_enrollment",
        compute="_compute_allowed",
        compute_sudo=True,
        help="Open enrollments without a choice of the subject.",
    )
    choice_ids = fields.Many2many(
        string="Subject Choices",
        comodel_name="school_enrollment_subject",
        relation="school_study_group_add_members_choice_rel",
        column1="wizard_id",
        column2="choice_id",
        domain="[('id', 'in', allowed_choice_ids)]",
        help="Choices that join the group.",
    )
    enrollment_ids = fields.Many2many(
        string="Enrollments without Choice",
        comodel_name="school_enrollment",
        relation="school_study_group_add_members_enrollment_rel",
        column1="wizard_id",
        column2="enrollment_id",
        domain="[('id', 'in', allowed_enrollment_ids)]",
        help="Only for individual rules: students who get a new choice.",
    )

    @api.depends("study_group_id")
    def _compute_allowed(self):
        """Collect the choices and enrollments that can join."""
        for record in self:
            group = record.study_group_id
            domain = [
                ("enrollment_id.state", "=", "open"),
                ("enrollment_id.school_id", "=", group.school_id.id),
                ("enrollment_id.academic_term_id", "=", group.academic_term_id.id),
                ("enrollment_id.grade_id", "=", group.grade_id.id),
            ]
            choices = self.env["school_enrollment_subject"].search(
                domain + [("subject_id", "=", group.subject_id.id)]
            )
            record.allowed_choice_ids = choices.filtered(
                lambda r: not r.excluded and not r.study_group_id
            )
            enrollments = self.env["school_enrollment"]
            if group.selection_basis == "individual":
                enrollments = enrollments.search(
                    [
                        ("state", "=", "open"),
                        ("school_id", "=", group.school_id.id),
                        ("academic_term_id", "=", group.academic_term_id.id),
                        ("grade_id", "=", group.grade_id.id),
                    ]
                )
                enrollments -= choices.mapped("enrollment_id")
            record.allowed_enrollment_ids = enrollments

    def action_add(self):
        """Put the chosen choices and students into the group.

        :return: an action closing the wizard
        """
        self.env["school_enrollment_subject"].check_access_rights("write")
        for record in self.sudo():
            group = record.study_group_id
            record.choice_ids.write({"study_group_id": group.id})
            self.env["school_enrollment_subject"].sudo().create(
                [
                    {
                        "enrollment_id": enrollment.id,
                        "category_rule_id": group.category_rule_id.id,
                        "subject_id": group.subject_id.id,
                        "source": "individual",
                        "study_group_id": group.id,
                    }
                    for enrollment in record.enrollment_ids
                ]
            )
        return {"type": "ir.actions.act_window_close"}
