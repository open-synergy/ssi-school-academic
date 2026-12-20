# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SchoolReportCardType(models.Model):  # pylint: disable=too-few-public-methods
    # Extension class: adds the option that makes Compute Scores fill the
    # health section of the report cards of the type. The option is off
    # by default, so a type that leaves it off is not changed in any way.
    _name = "school_report_card_type"
    _inherit = ["school_report_card_type"]

    show_health_data = fields.Boolean(
        string="Show Health Data",
        default=False,
        help="Tick it to fill the health section of the report cards of "
        "this type from the latest done health examination of the student "
        "in the academic term, when the scores are computed.",
    )
