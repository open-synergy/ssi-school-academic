# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

from odoo.addons.ssi_decorator import ssi_decorator


class SchoolScoreSheet(models.Model):
    # One score sheet per sub subject, for the teacher of that sub
    # subject.
    _name = "school_score_sheet"
    _inherit = ["school_score_sheet"]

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

    @api.onchange("teaching_assignment_line_id")
    def onchange_sub_subject_id(self):
        """Fill the sub subject from the chosen teaching assignment line.

        The line is read as the superuser, because a user may be
        hidden from the lines of other teachers.
        """
        if self.teaching_assignment_line_id:
            line = self.teaching_assignment_line_id.sudo()
            self.sub_subject_id = line.sub_subject_id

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

    # Overrides the parent without super(): the parent raises before the
    # sub subject could be taken into account. Without a sub subject the
    # result is the same as the parent.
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
