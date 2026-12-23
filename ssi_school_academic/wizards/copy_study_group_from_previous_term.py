# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class CopyStudyGroupFromPreviousTerm(models.TransientModel):
    """Copies subject class groups of one term to another term.

    Every chosen group of the source term is made again as a draft group
    of the target term. Members are matched by student to the choices of
    the target term, and students without one are reported.
    """

    _name = "copy_study_group_from_previous_term"
    _description = "Copy Subject Class Group From Previous Term"

    source_term_id = fields.Many2one(
        string="Source Term",
        comodel_name="school_academic_term",
        required=True,
        ondelete="cascade",
        help="Academic term whose groups are copied.",
    )
    target_term_id = fields.Many2one(
        string="Target Term",
        comodel_name="school_academic_term",
        required=True,
        ondelete="cascade",
        help="Academic term the groups are copied to.",
    )
    study_group_ids = fields.Many2many(
        string="Subject Class Groups",
        comodel_name="school_study_group",
        relation="copy_study_group_rel",
        column1="wizard_id",
        column2="study_group_id",
        help="Groups of the source term to copy.",
    )
    result_note = fields.Text(
        string="Result",
        readonly=True,
        help="Groups and members copied and everything that was skipped.",
    )

    @api.constrains("source_term_id", "target_term_id", "study_group_ids")
    def _check_terms(self):
        """Check the terms and the groups chosen.

        :raises ValidationError: when both terms are equal or a group is
            not of the source term.
        """
        for record in self.sudo():
            other = record.study_group_ids.filtered(
                lambda r, record=record: r.academic_term_id != record.source_term_id
            )
            if record.source_term_id == record.target_term_id or other:
                error_message = (
                    _(
                        """
Document: Subject Class Group
Context: Copy groups
Database ID: %s
Problem: The terms must differ and the groups be of the source term.
Solution: Choose groups of the source term and another target term
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.onchange("source_term_id")
    def onchange_study_group_ids(self):
        """Offer the open and done groups of the source term."""
        self.study_group_ids = False
        if self.source_term_id:
            self.study_group_ids = self.env["school_study_group"].search(
                [
                    ("academic_term_id", "=", self.source_term_id.id),
                    ("state", "in", ["open", "done"]),
                ]
            )

    def action_copy(self):
        """Copy the groups and show the result again.

        :return: an ``ir.actions.act_window`` dict reopening the wizard
        """
        self.env["school_study_group"].check_access_rights("create")
        for record in self.sudo():
            record.write({"result_note": "\n".join(record._copy_groups())})
        return {
            "type": "ir.actions.act_window",
            "name": self._description,
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "new",
        }

    def _copy_groups(self):
        """Create the groups of the target term with their members.

        :return: lines of the result note
        :rtype: list
        """
        self.ensure_one()
        group_model = self.env["school_study_group"]
        choice_model = self.env["school_enrollment_subject"]
        notes = []
        count_group = 0
        count_member = 0
        for source in self.study_group_ids:
            target = group_model.create(self._prepare_group_values(source))
            count_group += 1
            students = source.member_ids.filtered(lambda r: not r.excluded).mapped(
                "student_id"
            )
            choices = choice_model.search(
                [
                    ("enrollment_id.academic_term_id", "=", self.target_term_id.id),
                    ("enrollment_id.state", "=", "open"),
                    ("enrollment_id.grade_id", "=", source.grade_id.id),
                    ("enrollment_id.school_id", "=", source.school_id.id),
                    ("subject_id", "=", source.subject_id.id),
                    ("excluded", "=", False),
                    ("study_group_id", "=", False),
                ]
            )
            members = choices.filtered(
                lambda r, students=students: r.student_id in students
            )
            members.write({"study_group_id": target.id})
            count_member += len(members)
            for student in students - members.mapped("student_id"):
                notes.append(_("Gone: %s of %s") % (student.name, source.display_name))
            for student in choices.mapped("student_id") - students:
                notes.append(_("New: %s of %s") % (student.name, source.display_name))
        notes.insert(
            0, _("Groups copied: %s, members: %s") % (count_group, count_member)
        )
        return notes

    def _prepare_group_values(self, source):
        """Build the values of the group of the target term.

        :param source: the source ``school_study_group``
        :return: dict of ``school_study_group`` values
        """
        self.ensure_one()
        return {
            "school_id": source.school_id.id,
            "academic_term_id": self.target_term_id.id,
            "grade_id": source.grade_id.id,
            "subject_id": source.subject_id.id,
            "previous_group_id": source.id,
        }
