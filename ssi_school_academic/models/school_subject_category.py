# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SchoolSubjectCategory(models.Model):
    """Represents one curriculum category of a subject.

    A category groups the subjects of a curriculum, for example
    Mandatory or Local Content. The module ships five categories and
    the school can add, change and archive its own. The category is
    chosen on the lines of a curriculum and of a curriculum standard.
    It is global and does not belong to an operating unit.
    """

    _name = "school_subject_category"
    _inherit = ["mixin.master_data"]
    _description = "School Subject Category"
    _order = "sequence, id"

    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Order of the category in the lists. A lower number is " "listed first.",
    )
