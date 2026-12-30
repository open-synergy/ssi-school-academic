# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SchoolSubSubject(models.Model):
    """Represents a part of a subject that is taught on its own.

    A sub subject, for example Conversation of the subject English,
    lets a curriculum split the weekly hours of a subject, so that
    different teachers can teach different parts of it.
    """

    _name = "school_sub_subject"
    _inherit = ["mixin.master_data"]
    _description = "School Sub Subject"

    subject_id = fields.Many2one(
        string="Subject",
        comodel_name="school_subject",
        required=True,
        ondelete="restrict",
        help="Subject this sub subject is a part of.",
    )
