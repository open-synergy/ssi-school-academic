# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.osv import expression

from ..tools.display_name import join_name_parts, name_search_on_fields


class SchoolReportCardLineScore(models.Model):
    """Represents the copied score of one component of a report line.

    When the scores of a report card are computed, the score of the
    student for each score component is copied here. The print reads
    this copy instead of the score sheets, so a printed report card
    does not change when a score sheet is unlocked, changed or
    cancelled later.
    """

    _name = "school_report_card_line_score"
    _description = "School Report Card Line Score"
    _order = "line_id, component_id"

    line_id = fields.Many2one(
        string="Report Card Line",
        comodel_name="school_report_card_line",
        required=True,
        ondelete="cascade",
        help="Report card line the copied score belongs to.",
    )
    component_id = fields.Many2one(
        string="Score Component",
        comodel_name="school_score_component",
        required=True,
        ondelete="restrict",
        help="Score component the copied score is given for.",
    )
    score = fields.Float(
        string="Score",
        help="Score of the student for the component, as it was when "
        "the scores of the report card were computed.",
    )

    def name_get(self):
        """Return the display name of each record.

        The name reads ``report card - subject - component``; an empty part is
        left out. The names are read with ``sudo()`` because the record
        may be shown to a user who cannot read the related records; only
        text leaves this method.

        :return: list of ``(id, name)`` tuples
        :rtype: list
        """
        result = []
        for record in self.sudo():
            name = join_name_parts(
                record.line_id.report_card_id.name or "/",
                record.line_id.subject_id.name,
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
                "line_id.report_card_id.name",
                "line_id.subject_id.name",
                "component_id.name",
            ],
            name,
            args,
            operator,
            limit,
            name_get_uid,
        )
