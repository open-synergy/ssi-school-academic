# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SchoolCoCurricularDimension(models.Model):
    """Represents one dimension a co-curricular assessment grades.

    A dimension is a fixed aspect of the student profile, for example
    Faith and Piety or Creativity. The module ships eight dimensions
    and the school can add more. The sequence orders the dimensions in
    the assessment and in the sentence written on the report card.
    """

    _name = "school_co_curricular_dimension"
    _inherit = ["mixin.master_data"]
    _description = "School Co-Curricular Dimension"
    _order = "sequence, id"

    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Order of the dimension in the assessment and in the "
        "sentence written on the report card.",
    )
