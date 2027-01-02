# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class HrJob(models.Model):
    # Extension of the job position: adds the weekly teaching hours that
    # holding it as an additional duty is worth, and the limit group of
    # those hours. Both values are meant for duties without a transaction
    # of their own.
    _inherit = "hr.job"

    teaching_hour_equivalent = fields.Integer(
        string="Teaching Hour Equivalent",
        default=0,
        help="Face to face teaching hours per week that holding this job "
        "position as an additional duty is worth. It is meant for a duty "
        "without a transaction of its own, recorded through an additional "
        "duty assignment. Zero means the duty does not reduce the "
        "mandatory teaching hours.",
    )
    teaching_hour_limit_group = fields.Selection(
        string="Teaching Hour Limit Group",
        selection=[
            ("structural", "Structural"),
            ("other", "Other Duty"),
        ],
        required=True,
        default="other",
        help="Structural: the equivalent hours reduce the mandatory hours "
        "in full, and the reduction of other duties does not apply. Other "
        "Duty: the equivalent hours of all other duties are added up and "
        "then capped.",
    )

    @api.constrains("teaching_hour_equivalent")
    def _check_teaching_hour_equivalent(self):
        """Reject a negative teaching hour equivalent.

        :raises ValidationError: when the equivalent hours are negative.
        """
        for job in self.sudo():
            if job.teaching_hour_equivalent < 0:
                error_message = (
                    _(
                        """
Context: Validate job position teaching hour equivalent
Database ID: %s
Problem: Teaching hour equivalent must not be negative.
Solution: Enter zero or a positive number of hours
"""
                    )
                    % (job.id,)
                )
                raise ValidationError(error_message)
