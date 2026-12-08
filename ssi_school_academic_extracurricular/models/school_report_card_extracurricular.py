# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SchoolReportCardExtracurricular(models.Model):
    # Extension class: a line remembers the participation it was made
    # from, so the report card is not given the same line twice. It also
    # keeps a copy of the letter grade and of the grades of the
    # sub-criteria of that participation.
    _name = "school_report_card_extracurricular"
    _inherit = ["school_report_card_extracurricular"]

    participant_id = fields.Many2one(
        string="Extracurricular Participant",
        comodel_name="school_extracurricular_participant",
        ondelete="set null",
        readonly=True,
        help="Extracurricular participation this line was made from. "
        "Empty for a line typed by hand.",
    )
    predicate_line_id = fields.Many2one(
        string="Letter Grade",
        comodel_name="school_score_predicate_line",
        ondelete="restrict",
        help="Letter grade of the activity, copied from the "
        "participation. Empty when the activity has no letter grade.",
    )
    line_ids = fields.One2many(
        string="Sub-Criteria Grades",
        comodel_name="school_report_card_extracurricular_line",
        inverse_name="extracurricular_id",
        help="Letter grade of each sub-criterion, copied from the " "participation.",
    )
