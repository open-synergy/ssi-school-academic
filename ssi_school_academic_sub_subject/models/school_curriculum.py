# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, models
from odoo.exceptions import UserError

from odoo.addons.ssi_decorator import ssi_decorator


class SchoolCurriculum(models.Model):
    # Checks the sub subject rows when the curriculum is confirmed.
    _name = "school_curriculum"
    _inherit = ["school_curriculum"]

    @ssi_decorator.pre_confirm_check()
    def _10_check_sub_subject_hours(self):
        """Check the sub subjects of every line before Confirm.

        :raises UserError: when the weekly hours of the sub subjects of
            a line differ from the weekly hours of the line, or the line
            cannot have sub subjects.
        """
        self.ensure_one()
        for line in self.line_ids.filtered("sub_subject_ids"):
            problem = line._get_sub_subject_policy_problem()
            total = sum(line.sub_subject_ids.mapped("weekly_hours"))
            if not problem and total != line.weekly_hours:
                problem = _(
                    "The weekly hours of the sub subjects are %s while the line "
                    "has %s."
                ) % (total, line.weekly_hours)
            if problem:
                error_message = (
                    _(
                        """
Document: School Curriculum
Context: Confirm curriculum
Database ID: %s
Problem: %s: %s
Solution: Correct the sub subjects of the line
"""
                    )
                    % (self.id, line.subject_id.name, problem)
                )
                raise UserError(error_message)
