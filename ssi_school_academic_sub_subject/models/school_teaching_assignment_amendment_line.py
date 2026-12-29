# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolTeachingAssignmentAmendmentLine(models.Model):
    # Carries the sub subject of an amendment line to the assignment line.
    _name = "school_teaching_assignment_amendment_line"
    _inherit = ["school_teaching_assignment_amendment_line"]

    sub_subject_id = fields.Many2one(
        string="Sub Subject",
        comodel_name="school_sub_subject",
        ondelete="restrict",
        help="Part of the subject of the line that is added, or the new "
        "sub subject of the line that is changed.",
    )
    line_subject_id = fields.Many2one(
        string="Subject of the Line",
        comodel_name="school_subject",
        compute="_compute_line_subject_id",
        compute_sudo=True,
        help="Subject the sub subject must belong to: the subject of an "
        "added line, or the subject of the targeted line.",
    )

    @api.depends("type", "subject_id", "assignment_line_id.subject_id")
    def _compute_line_subject_id(self):
        """Take the subject of the added or targeted line."""
        for record in self:
            if record.type == "add":
                result = record.subject_id
            else:
                result = record.assignment_line_id.subject_id
            record.line_subject_id = result

    @api.onchange("subject_id", "assignment_line_id", "type")
    def onchange_sub_subject_id(self):
        """Clear the sub subject of another subject."""
        if self.sub_subject_id.subject_id != self.line_subject_id:
            self.sub_subject_id = False

    @api.constrains("type", "sub_subject_id", "subject_id", "assignment_line_id")
    def _check_sub_subject(self):
        """Check that the sub subject belongs to the subject of the line.

        :raises ValidationError: when the subjects differ.
        """
        for record in self.filtered(lambda r: r.type != "end" and r.sub_subject_id):
            if record.sub_subject_id.subject_id != record.line_subject_id:
                error_message = (
                    _(
                        """
Context: Save teaching assignment amendment line
Database ID: %s
Problem: The sub subject does not belong to the subject of the line.
Solution: Choose a sub subject of the subject of the line
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _prepare_added_line_values(self):
        """Add the sub subject to the values of an added line.

        :return: dict of ``school_teaching_assignment_line`` values
        """
        values = super()._prepare_added_line_values()
        values["sub_subject_id"] = self.sub_subject_id.id
        return values

    def _prepare_change_values(self):
        """Add the sub subject to the values of a changed line.

        The sub subject of the target is kept when the amendment line
        names none.

        :return: dict with the role, weekly hours and sub subject
        """
        values = super()._prepare_change_values()
        if self.sub_subject_id:
            values["sub_subject_id"] = self.sub_subject_id.id
        return values
