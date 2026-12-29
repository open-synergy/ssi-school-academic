# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolCurriculumLine(models.Model):
    # Adds the sub subject rows of a curriculum line.
    _name = "school_curriculum_line"
    _inherit = ["school_curriculum_line"]

    sub_subject_ids = fields.One2many(
        string="Sub Subjects",
        comodel_name="school_curriculum_line_sub_subject",
        inverse_name="line_id",
        copy=True,
        help="Split of the weekly hours over sub subjects. Leave empty "
        "when the subject is not split.",
    )

    def action_open_sub_subject(self):
        """Open the sub subjects of the line in a dialog.

        :return: ``ir.actions.act_window`` dictionary with the dialog of
            the line
        :rtype: dict
        """
        self.ensure_one()
        view = self.env.ref(
            "ssi_school_academic_sub_subject."
            "school_curriculum_line_view_sub_subject_form"
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("Sub Subjects"),
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "view_id": view.id,
            "views": [(view.id, "form")],
            "target": "new",
        }

    def _get_sub_subject_policy_problem(self):
        """Return why the line may not have sub subjects.

        The policy is the strictest one: a line with sub subjects has no
        co-curricular hours and no block hours, and its category is not
        chosen per group (religion, student or individual).

        :return: translated sentence saying what is wrong, False when
            the line may have sub subjects
        :rtype: str
        """
        self.ensure_one()
        if self.co_curricular_yearly_hours:
            return _("A line with sub subjects cannot have co-curricular hours.")
        if self.block_weekly_hours:
            return _("A line with sub subjects cannot have block hours.")
        basis = self._get_category_rule().selection_basis
        if basis in ("religion", "student", "individual"):
            return _("A subject chosen in groups cannot have sub subjects.")
        return False

    def _raise_sub_subject_line_error(self, problem):
        """Raise the error of a line that cannot have sub subjects.

        :param str problem: translated sentence saying what is wrong.
        :raises ValidationError: always.
        """
        self.ensure_one()
        error_message = (
            _(
                """
Document: School Curriculum Line
Context: Save curriculum line
Database ID: %s
Problem: %s
Solution: Remove the sub subjects of the line or change the line
"""
            )
            % (self.id, problem)
        )
        raise ValidationError(error_message)

    def _check_sub_subject_policy(self):
        """Check the lines that have sub subjects against the policy.

        :raises ValidationError: see
            ``_get_sub_subject_policy_problem``.
        """
        for record in self.filtered("sub_subject_ids"):
            problem = record._get_sub_subject_policy_problem()
            if problem:
                record._raise_sub_subject_line_error(problem)

    @api.constrains(
        "sub_subject_ids",
        "co_curricular_yearly_hours",
        "block_weekly_hours",
        "category_id",
        "grade_id",
        "subject_id",
        "curriculum_id",
    )
    def _check_sub_subject_rows(self):
        """Check the line again when its values or rows change.

        :raises ValidationError: when the line cannot have sub subjects
            or a row belongs to another subject.
        """
        self.mapped("sub_subject_ids")._check_subject()
        self._check_sub_subject_policy()
