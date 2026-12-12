# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SchoolTeachingAssignmentAmendment(
    models.Model
):  # pylint: disable=too-few-public-methods
    # Extension class: gives the amendment of a teaching assignment the
    # operating units of the assignment it amends. The amendment is a
    # document derived from its assignment, so the units are read from the
    # assignment instead of copied, and they stay the same when the units
    # of the assignment change. The lines of the amendment have no
    # operating unit; they follow the header.
    _inherit = "school_teaching_assignment_amendment"

    operating_unit_ids = fields.Many2many(
        string="Operating Unit",
        comodel_name="operating.unit",
        related="assignment_id.operating_unit_ids",
        readonly=True,
        help="Operating units of the amended teaching assignment. The "
        "amendment is visible only to the users of these units, or to "
        "every user when the assignment has no unit.",
    )
