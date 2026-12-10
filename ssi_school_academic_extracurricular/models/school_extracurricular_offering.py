# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SchoolExtracurricularOffering(models.Model):
    # Extension class: the offering exposes the Letter Grade option of
    # its activity so that the participants tab can hide the column of
    # the grading mode that the activity does not use.
    _name = "school_extracurricular_offering"
    _inherit = ["school_extracurricular_offering"]

    use_letter_grade = fields.Boolean(
        string="Letter Grade Used",
        related="extracurricular_id.use_letter_grade",
        help="Tells whether the activity is assessed with a letter "
        "grade. Taken from the activity.",
    )
