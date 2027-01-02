# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.osv import expression

from ..tools.display_name import join_name_parts, name_search_on_fields


class SchoolAssessmentTrendThreshold(models.Model):
    """Represents one trend threshold of a school.

    A school has one threshold per trend (emerging, developing,
    consistent). The threshold is the minimum number of times a learning
    objective or indicator has to appear in the assessment journal to get
    the label of that trend. The labels are fixed; a school only chooses
    the numbers, which must rise from emerging to consistent.
    """

    _name = "school_assessment_trend_threshold"
    _description = "School Assessment Trend Threshold"
    _order = "school_id, min_count, id"

    school_id = fields.Many2one(
        string="School",
        comodel_name="school",
        required=True,
        ondelete="cascade",
        help="School this threshold belongs to.",
    )
    min_count = fields.Integer(
        string="Minimum Occurrences",
        required=True,
        help="Minimum number of times a learning objective or indicator "
        "appears in the assessment journal to get this trend label.",
    )
    trend = fields.Selection(
        string="Trend",
        selection=[
            ("emerging", "Emerging"),
            ("developing", "Developing"),
            ("consistent", "Consistent"),
        ],
        required=True,
        help="Trend label given from the Minimum Occurrences on.",
    )

    @api.constrains("min_count")
    def _check_min_count(self):
        """Reject a minimum number of occurrences below one.

        :raises ValidationError: when ``min_count`` is lower than 1.
        """
        for record in self.sudo():
            if record.min_count < 1:
                error_message = (
                    _(
                        """
Context: Save assessment trend threshold
Database ID: %s
Problem: The minimum occurrences must be at least one.
Solution: Enter one or more
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("school_id", "min_count", "trend")
    def _check_school_thresholds(self):
        """Check the thresholds of the school as a whole.

        It is skipped while the school writes its thresholds: the rows
        are then written one at a time, and the school checks them once
        they are all saved.

        :raises ValidationError: see
            ``school._check_assessment_trend_threshold_set``.
        """
        if self.env.context.get("skip_trend_threshold_check"):
            return
        self.sudo().mapped("school_id")._check_assessment_trend_threshold_set()

    def name_get(self):
        """Return the display name of each record.

        The name reads ``school - trend``. The names are read with
        ``sudo()`` because the record may be shown to a user who cannot
        read the school; only text leaves this method.

        :return: list of ``(id, name)`` tuples
        :rtype: list
        """
        result = []
        for record in self.sudo():
            labels = dict(record._fields["trend"]._description_selection(record.env))
            name = join_name_parts(record.school_id.name, labels.get(record.trend))
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search the records by the school name or the trend.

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
                "school_id.name",
                "trend",
            ],
            name,
            args,
            operator,
            limit,
            name_get_uid,
        )
