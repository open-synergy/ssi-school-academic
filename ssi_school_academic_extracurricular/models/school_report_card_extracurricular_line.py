# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SchoolReportCardExtracurricularLine(models.Model):
    # pylint: disable=too-few-public-methods
    """Sub-criterion grade printed under an extracurricular line.

    Detail of ``school_report_card_extracurricular``. It is a copy of
    the grade the coach gave for one sub-criterion, taken when the line
    of the report card is made, so that a later change of the
    participation does not rewrite the report card.
    """

    _name = "school_report_card_extracurricular_line"
    _description = "School Report Card Extracurricular Line"
    _order = "extracurricular_id, id"

    extracurricular_id = fields.Many2one(
        string="# Extracurricular",
        comodel_name="school_report_card_extracurricular",
        required=True,
        ondelete="cascade",
        help="Extracurricular line of the report card this grade " "belongs to.",
    )
    name = fields.Char(
        string="Sub-Criterion",
        required=True,
        help="Name of the sub-criterion, copied from the activity.",
    )
    predicate_line_id = fields.Many2one(
        string="Letter Grade",
        comodel_name="school_score_predicate_line",
        ondelete="restrict",
        help="Letter grade of the sub-criterion, copied from the " "participation.",
    )
