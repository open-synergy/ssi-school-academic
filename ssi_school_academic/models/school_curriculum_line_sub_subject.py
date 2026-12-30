# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolCurriculumLineSubSubject(models.Model):
    """Represents the weekly hours of one sub subject of a curriculum line.

    The rows of a line split its weekly hours over sub subjects of the
    subject of the line. They can only be changed while the curriculum
    is in draft, and a sub subject is listed once per line. The sum of
    the rows is checked when the curriculum is confirmed.
    """

    _name = "school_curriculum_line_sub_subject"
    _description = "School Curriculum Line Sub Subject"
    _order = "line_id, id"

    line_id = fields.Many2one(
        string="Curriculum Line",
        comodel_name="school_curriculum_line",
        required=True,
        ondelete="cascade",
        help="Curriculum line whose weekly hours are split.",
    )
    sub_subject_id = fields.Many2one(
        string="Sub Subject",
        comodel_name="school_sub_subject",
        required=True,
        ondelete="restrict",
        help="Part of the subject of the line. It must belong to that " "subject.",
    )
    weekly_hours = fields.Integer(
        string="Weekly Hours",
        required=True,
        help="Weekly lesson hours (JP) of the sub subject for one class. "
        "It must be more than 0.",
    )

    def name_get(self):
        """Return the name of the sub subject as the display name.

        :return: list of ``(id, name)`` tuples
        """
        return [(record.id, record.sub_subject_id.name or "") for record in self]

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search the rows by the name or code of their sub subject.

        :param str name: text typed by the user
        :param list args: extra domain
        :param str operator: comparison operator
        :param int limit: maximum number of results
        :param int name_get_uid: user used to check the access rights
        :return: ids of the matching rows
        """
        domain = list(args or [])
        if name:
            domain += [
                "|",
                ("sub_subject_id.name", operator, name),
                ("sub_subject_id.code", operator, name),
            ]
        return self._search(domain, limit=limit, access_rights_uid=name_get_uid)

    def _check_curriculum_draft(self, lines):
        """Refuse a change when the curriculum of a line is not draft.

        :param lines: ``school_curriculum_line`` records of the rows
        :raises ValidationError: see
            ``school_curriculum._raise_not_draft``.
        """
        for curriculum in lines.mapped("curriculum_id"):
            if curriculum.state != "draft":
                curriculum._raise_not_draft()

    @api.model_create_multi
    def create(self, vals_list):
        """Create rows and refuse them on a curriculum not in draft.

        :param list vals_list: values of the rows to create.
        :return: the new rows.
        :rtype: recordset
        :raises ValidationError: when a curriculum is not draft.
        """
        line_ids = [vals["line_id"] for vals in vals_list if vals.get("line_id")]
        self._check_curriculum_draft(
            self.env["school_curriculum_line"].browse(line_ids)
        )
        return super().create(vals_list)

    def write(self, vals):
        """Write rows and refuse changes on a curriculum not in draft.

        :param dict vals: values to write.
        :return: True
        :rtype: bool
        :raises ValidationError: when a curriculum is not draft.
        """
        lines = self.mapped("line_id")
        if vals.get("line_id"):
            lines |= lines.browse(vals["line_id"])
        self._check_curriculum_draft(lines)
        return super().write(vals)

    def unlink(self):
        """Delete rows and refuse it on a curriculum not in draft.

        :return: True
        :rtype: bool
        :raises ValidationError: when a curriculum is not draft.
        """
        self._check_curriculum_draft(self.mapped("line_id"))
        return super().unlink()

    def _raise_sub_subject_error(self, problem, solution):
        """Raise the error of an invalid row.

        :param str problem: translated sentence saying what is wrong.
        :param str solution: translated sentence saying how to fix it.
        :raises ValidationError: always.
        """
        self.ensure_one()
        error_message = (
            _(
                """
Document: School Curriculum Line Sub Subject
Context: Save sub subject of a curriculum line
Database ID: %s
Problem: %s
Solution: %s
"""
            )
            % (self.id, problem, solution)
        )
        raise ValidationError(error_message)

    @api.constrains("line_id", "sub_subject_id")
    def _check_unique_sub_subject(self):
        """Check that a sub subject is listed once per line.

        :raises ValidationError: when the line has the sub subject twice.
        """
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("line_id", "=", record.line_id.id),
                ("sub_subject_id", "=", record.sub_subject_id.id),
            ]
            if self.search_count(domain):
                record._raise_sub_subject_error(
                    _("The sub subject is already listed on this line."),
                    _("Remove the duplicate row"),
                )

    @api.constrains("weekly_hours")
    def _check_weekly_hours(self):
        """Check that the weekly hours are more than 0.

        :raises ValidationError: when the weekly hours are 0 or less.
        """
        for record in self:
            if record.weekly_hours <= 0:
                record._raise_sub_subject_error(
                    _("Weekly hours of a sub subject must be more than 0."),
                    _("Enter a value of 1 or more"),
                )

    @api.constrains("line_id", "sub_subject_id")
    def _check_subject(self):
        """Check that the sub subject belongs to the subject of the line.

        :raises ValidationError: when the subjects differ.
        """
        for record in self:
            if record.sub_subject_id.subject_id != record.line_id.subject_id:
                record._raise_sub_subject_error(
                    _("The sub subject does not belong to the subject of the line."),
                    _("Choose a sub subject of the subject of the line"),
                )

    @api.constrains("line_id", "sub_subject_id", "weekly_hours")
    def _check_line_policy(self):
        """Check that the line may have sub subjects.

        :raises ValidationError: see
            ``school_curriculum_line._check_sub_subject_policy``.
        """
        self.mapped("line_id")._check_sub_subject_policy()
