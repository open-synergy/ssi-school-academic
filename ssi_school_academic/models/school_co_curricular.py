# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SchoolCoCurricular(models.Model):
    """Represents one co-curricular module of a grade and a term.

    A module is a project or theme the students of one grade work on
    in one academic term, for example a project about the local
    culture. The name is the title of the module. The assessment of
    the homeroom picks the module that matches its grade, term and
    term type.
    """

    _name = "school_co_curricular"
    _inherit = ["mixin.master_data"]
    _description = "School Co-Curricular"

    theme = fields.Char(
        string="Theme",
        required=True,
        help="Theme the module belongs to. It is printed before the "
        "title of the module on the report card.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        required=True,
        ondelete="restrict",
        help="Grade the module is made for.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        required=True,
        ondelete="restrict",
        help="Academic term the module is run in.",
    )
    term_type = fields.Selection(
        string="Term Type",
        selection=[
            ("mid_term", "Mid-Term"),
            ("final", "Final"),
        ],
        required=True,
        help="Kind of report the module is assessed for: Mid-Term = "
        "mid-term report card, Final = end-of-term report card.",
    )
