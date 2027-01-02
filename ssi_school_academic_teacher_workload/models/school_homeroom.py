# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolHomeroom(models.Model):
    # Extension of the homeroom: the weekly teaching hours (JP) the
    # homeroom teacher is credited with. The teacher workload reads it.
    _inherit = "school_homeroom"

    homeroom_teacher_weekly_hours = fields.Integer(
        string="Homeroom Teacher Weekly Hours",
        default=0,
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "open": [("readonly", False)],
        },
        help="Number of lesson hours (JP) per week credited to the "
        "homeroom teacher of this homeroom. Zero means none.",
    )

    @api.constrains("homeroom_teacher_weekly_hours")
    def _check_homeroom_teacher_weekly_hours(self):
        """Check that the homeroom teacher hours are not negative.

        :raises ValidationError: when the weekly hours are below zero.
        """
        for record in self.sudo():
            if record.homeroom_teacher_weekly_hours < 0:
                error_message = (
                    _(
                        """
Context: Save homeroom
Database ID: %s
Problem: Homeroom teacher weekly hours must not be negative.
Solution: Enter zero or a positive number of hours
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)
