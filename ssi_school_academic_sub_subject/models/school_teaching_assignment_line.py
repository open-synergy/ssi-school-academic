# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolTeachingAssignmentLine(models.Model):
    # Adds the sub subject a teacher teaches to the assignment line.
    _name = "school_teaching_assignment_line"
    _inherit = ["school_teaching_assignment_line"]

    sub_subject_id = fields.Many2one(
        string="Sub Subject",
        comodel_name="school_sub_subject",
        ondelete="restrict",
        help="Part of the subject the teacher teaches. Leave empty when "
        "the teacher teaches the whole subject.",
    )

    @api.onchange("subject_id")
    def onchange_sub_subject_id(self):
        """Clear the sub subject of another subject."""
        if self.sub_subject_id.subject_id != self.subject_id:
            self.sub_subject_id = False

    @api.constrains("sub_subject_id", "subject_id")
    def _check_sub_subject(self):
        """Check that the sub subject belongs to the subject.

        :raises ValidationError: when the subjects differ.
        """
        for record in self.filtered("sub_subject_id"):
            if record.sub_subject_id.subject_id != record.subject_id:
                record._raise_line_error(
                    _("The sub subject does not belong to the subject."),
                    _("Choose a sub subject of the subject"),
                )

    # Overrides the parent without super(): the parent raises before the
    # sub subject could be taken into account. Without a sub subject the
    # result is the same as the parent.
    @api.constrains(
        "teacher_id",
        "homeroom_id",
        "study_group_id",
        "subject_id",
        "sub_subject_id",
        "ended",
    )
    def _check_unique_teacher_subject(self):
        """Check that a teacher teaches a sub subject of a homeroom once.

        Lines of a terminated assignment and ended lines are ignored,
        on both sides of the comparison. A line without a sub subject
        stands for the whole subject.

        :raises ValidationError: when the same teacher has another line
            for the same homeroom, subject and sub subject.
        """
        for record in self:
            if record.ended or record.assignment_id.state == "terminate":
                continue
            domain = [
                ("id", "!=", record.id),
                ("teacher_id", "=", record.teacher_id.id),
                ("homeroom_id", "=", record.homeroom_id.id),
                ("study_group_id", "=", record.study_group_id.id),
                ("subject_id", "=", record.subject_id.id),
                ("sub_subject_id", "=", record.sub_subject_id.id),
                ("assignment_id.state", "!=", "terminate"),
                ("ended", "=", False),
            ]
            if self.sudo().search_count(domain):
                record._raise_line_error(
                    _("This teacher already teaches this subject in this homeroom."),
                    _("Edit the existing line instead of adding a new one"),
                )

    # Overrides the parent without super(): the parent raises before the
    # sub subject could be taken into account. Without a sub subject the
    # result is the same as the parent.
    @api.constrains(
        "role",
        "homeroom_id",
        "study_group_id",
        "subject_id",
        "sub_subject_id",
        "academic_term_id",
        "ended",
    )
    def _check_unique_main_teacher(self):
        """Check that a sub subject of a homeroom has one main teacher.

        A main line without a sub subject stands for the whole subject,
        so it clashes with every other main line of the homeroom or
        group, subject and term. A main line with a sub subject clashes
        with a main line of the same sub subject or without one. Lines
        of a terminated assignment and ended lines are ignored, on both
        sides of the comparison.

        :raises ValidationError: when another main line clashes.
        """
        for record in self:
            if record.role != "main" or record.ended:
                continue
            if record.assignment_id.state == "terminate":
                continue
            domain = [
                ("id", "!=", record.id),
                ("role", "=", "main"),
                ("homeroom_id", "=", record.homeroom_id.id),
                ("study_group_id", "=", record.study_group_id.id),
                ("subject_id", "=", record.subject_id.id),
                ("academic_term_id", "=", record.academic_term_id.id),
                ("assignment_id.state", "!=", "terminate"),
                ("ended", "=", False),
            ]
            if record.sub_subject_id:
                domain += [
                    "|",
                    ("sub_subject_id", "=", record.sub_subject_id.id),
                    ("sub_subject_id", "=", False),
                ]
            if self.sudo().search_count(domain):
                error_message = (
                    _(
                        """
Context: Save teaching assignment line
Database ID: %s
Problem: This subject of the homeroom already has a main teacher in this term.
Solution: Set the role to assistant, or change the line of the other teacher
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _get_sheet_key_domain(self):
        """Add the sub subject to the key of the score sheets of the line.

        A line without a sub subject only matches sheets without one.

        :return: domain on class group or subject class group and on
            the sub subject
        :rtype: list
        """
        domain = super()._get_sheet_key_domain()
        return domain + [("sub_subject_id", "=", self.sub_subject_id.id)]
