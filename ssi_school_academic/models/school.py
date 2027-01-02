# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

# Thresholds of a new school: (minimum occurrences, trend).
DEFAULT_ASSESSMENT_TREND_THRESHOLDS = [
    (1, "emerging"),
    (2, "developing"),
    (4, "consistent"),
]
# Trends from the lowest to the highest.
ASSESSMENT_TREND_ORDER = [
    trend for _count, trend in DEFAULT_ASSESSMENT_TREND_THRESHOLDS
]


class School(models.Model):
    # Extension of the school: adds the weekly teaching hours a teacher is
    # required to carry and the factor applied to co-teaching hours. Both
    # values are read by the manpower planning workload recap. It also adds
    # the option that switches the assessment journals of the school to the
    # KPIL style of anecdotal notes, and the trend thresholds that label how
    # often a learning objective appears in those notes.
    _inherit = "school"

    teacher_mandatory_weekly_hours = fields.Integer(
        string="Teacher Mandatory Weekly Hours",
        default=0,
        help="Teaching hours per week every teacher of this school must "
        "carry. It is used by the teaching hour workload recap of Manpower "
        "Planning. Zero means not set, so the recap does not judge a "
        "shortage or an excess of hours.",
    )
    co_teaching_hour_factor = fields.Float(
        string="Co-Teaching Hour Factor",
        default=0.5,
        help="Share of the subject hours counted for a co-teacher, from 0 "
        "to 1. For example 0.5 counts half of the subject hours. It is "
        "used by the teaching hour workload recap of Manpower Planning.",
    )
    kpil_assessment_ok = fields.Boolean(
        string="KPIL-Style Assessment",
        default=False,
        help="When enabled, the assessment journals of this school are kept "
        "as KPIL anecdotal notes: the Achievement Level is hidden from the "
        "journal lines, the Weekly Report only holds the dated anecdotes, "
        "and the narrative of the score sheet is composed per CP.",
    )

    assessment_trend_threshold_ids = fields.One2many(
        string="Assessment Trend Thresholds",
        comodel_name="school_assessment_trend_threshold",
        inverse_name="school_id",
        default=lambda self: self._default_assessment_trend_threshold_ids(),
        help="Minimum number of occurrences in the assessment journal for "
        "each trend label of a learning objective or indicator.",
    )

    @api.model
    def _default_assessment_trend_threshold_ids(self):
        """Return the commands that create the default thresholds.

        :return: one create command per default threshold
        :rtype: list
        """
        return [
            (0, 0, {"min_count": min_count, "trend": trend})
            for min_count, trend in DEFAULT_ASSESSMENT_TREND_THRESHOLDS
        ]

    def write(self, vals):
        """Write the schools, checking the thresholds after all rows.

        The rows of the thresholds are written one at a time, so their
        set is only checked when all of them are saved.

        :param dict vals: values to write.
        :return: True
        :rtype: bool
        """
        records = self
        if "assessment_trend_threshold_ids" in vals:
            records = self.with_context(skip_trend_threshold_check=True)
        return super(School, records).write(vals)

    @api.constrains("assessment_trend_threshold_ids")
    def _check_assessment_trend_threshold_set(self):
        """Check that the thresholds of a school are consistent.

        :raises ValidationError: when two thresholds have the same
            trend or the same minimum occurrences, or when the minimum
            occurrences do not rise from emerging to consistent.
        """
        threshold_model = self.env["school_assessment_trend_threshold"].sudo()
        for school in self.sudo():
            rows = threshold_model.search([("school_id", "=", school.id)])
            trends = rows.mapped("trend")
            counts = [row.min_count for row in rows]
            if len(set(trends)) != len(trends) or len(set(counts)) != len(counts):
                error_message = (
                    _(
                        """
Context: Validate assessment trend thresholds
Database ID: %s
Problem: A trend or a minimum occurrences value is used more than once.
Solution: Keep one threshold per trend, each with its own minimum occurrences
"""
                    )
                    % (school.id,)
                )
                raise ValidationError(error_message)
            ordered = rows.sorted(key=lambda r: ASSESSMENT_TREND_ORDER.index(r.trend))
            ordered_counts = [row.min_count for row in ordered]
            if ordered_counts != sorted(ordered_counts):
                error_message = (
                    _(
                        """
Context: Validate assessment trend thresholds
Database ID: %s
Problem: The minimum occurrences must rise from Emerging to Consistent.
Solution: Give Developing more than Emerging, and Consistent more than Developing
"""
                    )
                    % (school.id,)
                )
                raise ValidationError(error_message)

    def _create_default_assessment_trend_thresholds(self):
        """Create the default thresholds of the schools without any.

        A school that already has a threshold is left as it is, so
        running the method again changes nothing.

        :return: nothing
        """
        for school in self:
            if not school.assessment_trend_threshold_ids:
                commands = school._default_assessment_trend_threshold_ids()
                school.write({"assessment_trend_threshold_ids": commands})

    def _get_assessment_trend(self, count):
        """Return the trend that a number of occurrences earns.

        :param int count: occurrences of a learning objective or
            indicator in the assessment journal
        :return: the ``trend`` key of the threshold with the greatest
            minimum occurrences not above ``count``, or False when no
            threshold is reached.
        :rtype: str or bool
        """
        self.ensure_one()
        reached = self.sudo().assessment_trend_threshold_ids.filtered(
            lambda r: r.min_count <= count
        )
        if not reached:
            return False
        return max(reached, key=lambda r: r.min_count).trend

    @api.constrains("teacher_mandatory_weekly_hours", "co_teaching_hour_factor")
    def _check_teaching_hour_settings(self):
        """Reject a negative mandatory hour or an out of range factor.

        :raises ValidationError: when the mandatory weekly hours are
            negative, or when the co-teaching factor is outside 0 to 1.
        """
        for school in self.sudo():
            if school.teacher_mandatory_weekly_hours < 0:
                error_message = (
                    _(
                        """
Context: Validate school teaching hour settings
Database ID: %s
Problem: Teacher mandatory weekly hours must not be negative.
Solution: Enter zero or a positive number of hours
"""
                    )
                    % (school.id,)
                )
                raise ValidationError(error_message)
            if not 0 <= school.co_teaching_hour_factor <= 1:
                error_message = (
                    _(
                        """
Context: Validate school teaching hour settings
Database ID: %s
Problem: Co-teaching hour factor must be between 0 and 1.
Solution: Enter a factor from 0 to 1
"""
                    )
                    % (school.id,)
                )
                raise ValidationError(error_message)
