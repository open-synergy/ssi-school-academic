# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class SchoolStudyGroup(models.Model):  # pylint: disable=too-few-public-methods
    # Extension class: adds the single operating unit mixin to
    # school_study_group. The unit follows the homerooms of the members
    # when they share one; otherwise it stays as filled by hand.
    _name = "school_study_group"
    _inherit = [
        "school_study_group",
        "mixin.single_operating_unit",
    ]

    operating_unit_id = fields.Many2one(
        compute="_compute_operating_unit_id",
        store=True,
        readonly=False,
        compute_sudo=True,
    )

    @api.depends("homeroom_ids.operating_unit_id")
    def _compute_operating_unit_id(self):
        """Take the operating unit shared by the homerooms of the members."""
        for record in self:
            result = record.operating_unit_id
            units = record.homeroom_ids.mapped("operating_unit_id")
            if len(units) == 1:
                result = units
            record.operating_unit_id = result
