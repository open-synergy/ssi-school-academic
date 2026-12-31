# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.osv import expression


class SchoolReportCardHealth(models.Model):
    """Represents one health aspect printed on a report card.

    A line holds the value of one aspect of the health examination of
    the student: a value picked for a choice aspect, or a number for a
    numeric aspect such as the weight. The lines are copies, so they do
    not change when the examination changes afterwards.
    """

    _name = "school_report_card_health"
    _description = "School Report Card Health"
    _order = "sequence, id"

    report_card_id = fields.Many2one(
        string="# Report Card",
        comodel_name="school_report_card",
        required=True,
        ondelete="cascade",
        help="Report card this health line belongs to.",
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Display order of the line. Lower values appear first.",
    )
    aspect_id = fields.Many2one(
        string="Aspect",
        comodel_name="school_health_aspect",
        required=True,
        ondelete="restrict",
        help="Health aspect this line is about.",
    )
    value_type = fields.Selection(
        string="Value Type",
        related="aspect_id.value_type",
        readonly=True,
        help="How the aspect is scored: a choice or a number.",
    )
    value_id = fields.Many2one(
        string="Value",
        comodel_name="school_health_aspect_value",
        ondelete="restrict",
        help="Value picked for a choice aspect.",
    )
    value_numeric = fields.Float(
        string="Number",
        help="Number of a numeric aspect, for example the weight.",
    )
    uom_label = fields.Char(
        string="Unit Label",
        related="aspect_id.uom_label",
        readonly=True,
        help="Unit of the number, for example cm or kg.",
    )

    def name_get(self):
        """Return the report card and the aspect as display name.

        The model has no ``name`` field, so the name is made of the
        number of the report card and the name of the aspect, for
        example ``RC/2026/000001 - Teeth``. A draft report card has no
        number yet and shows ``/``. An empty part is left out together
        with its separator.

        The names are read with ``sudo()`` because the user may not
        read the related records. Only the name string leaves this
        method; no elevated recordset is returned.

        :return: list of ``(id, display name)`` pairs
        :rtype: list
        """
        result = []
        for record in self.sudo():
            parts = (record.report_card_id.name, record.aspect_id.name)
            result.append((record.id, " - ".join(part for part in parts if part)))
        return result

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search by report card number or aspect name.

        An empty text or a negative operator is left to the parent.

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
        domain = [
            "|",
            ("report_card_id.name", operator, name),
            ("aspect_id.name", operator, name),
        ]
        return self._search(
            expression.AND([domain, args or []]),
            limit=limit,
            access_rights_uid=name_get_uid,
        )
