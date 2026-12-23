# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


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
    parent_id = fields.Many2one(
        string="Parent Category",
        comodel_name="school_subject_category",
        ondelete="restrict",
        help="Category above this one. The report card groups subjects by "
        "the top category.",
    )
    default_rule_type = fields.Selection(
        string="Default Rule Type",
        selection=[
            ("none", "None"),
            ("choice", "Choice"),
            ("combined", "Combined"),
        ],
        required=True,
        default="none",
        help="Rule type a category rule starts with.",
    )
    default_selection_basis = fields.Selection(
        string="Default Selection Basis",
        selection=[
            ("religion", "Religion"),
            ("student", "Student"),
            ("school", "School"),
            ("individual", "Individual"),
        ],
        help="Selection basis a choice rule starts with.",
    )

    @api.constrains("parent_id")
    def _check_parent_recursion(self):
        """Check that the parent categories do not loop.

        :raises ValidationError: when a category is its own ancestor.
        """
        if not self._check_recursion():
            error_message = (
                _(
                    """
Document: School Subject Category
Context: Save subject category
Database ID: %s
Problem: A category cannot be its own parent.
Solution: Choose another parent category
"""
                )
                % (self.ids,)
            )
            raise ValidationError(error_message)

    def _get_report_category(self):
        """Return the top category, used to group the report card.

        :return: the last ancestor of the category, itself when it has
            no parent, empty for an empty record.
        :rtype: recordset of ``school_subject_category``
        """
        result = self[:1]
        while result.parent_id:
            result = result.parent_id
        return result
