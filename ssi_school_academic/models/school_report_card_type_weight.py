# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.osv import expression

from ..tools.display_name import join_name_parts, name_search_on_fields


class SchoolReportCardTypeWeight(models.Model):
    """
    Detail line of ``school_report_card_type``.
    One line stores the weight of one score component that is not part
    of the average, e.g. the mid-term exam in a mid-term report card.
    """

    _name = "school_report_card_type_weight"
    _description = "School Report Card Type Weight"
    _order = "type_id, id"

    type_id = fields.Many2one(
        string="# Report Card Type",
        comodel_name="school_report_card_type",
        required=True,
        ondelete="cascade",
        help="Report card type this weight belongs to.",
    )
    component_id = fields.Many2one(
        string="Component",
        comodel_name="school_score_component",
        required=True,
        ondelete="restrict",
        help="Score component this weight applies to.",
    )
    weight = fields.Float(
        string="Weight (%)",
        required=True,
        help="Weight, in percent, of the component in the final score.",
    )

    def name_get(self):
        """Return the display name of each record.

        The name reads ``type - component``; an empty part is
        left out. The names are read with ``sudo()`` because the record
        may be shown to a user who cannot read the related records; only
        text leaves this method.

        :return: list of ``(id, name)`` tuples
        :rtype: list
        """
        result = []
        for record in self.sudo():
            name = join_name_parts(
                record.type_id.name,
                record.component_id.name,
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search the records by the text of the fields that name them.

        A negative operator or an empty text falls back to the standard
        search.

        :param str name: text typed by the user
        :param list args: extra domain
        :param str operator: comparison operator
        :param int limit: maximum number of results
        :param int name_get_uid: user used to check the access rights
        :return: ids of the matching records
        """
        if not name or operator in expression.NEGATIVE_TERM_OPERATORS:
            return super()._name_search(
                name,
                args=args,
                operator=operator,
                limit=limit,
                name_get_uid=name_get_uid,
            )
        return name_search_on_fields(
            self,
            [
                "type_id.name",
                "component_id.name",
            ],
            name,
            args,
            operator,
            limit,
            name_get_uid,
        )
