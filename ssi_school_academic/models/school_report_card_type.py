# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import math

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools import float_compare, float_round


class SchoolReportCardType(models.Model):
    """
    Represents a kind of report card, e.g. Mid-Term or Final.
    It stores how the final score is calculated: which components are
    averaged, the weight of the average and of every other component,
    the columns printed on the report card (component, title and order),
    and the decimal threshold
    used to round the final score.
    """

    _name = "school_report_card_type"
    _inherit = ["mixin.master_data"]
    _description = "School Report Card Type"

    term_type = fields.Selection(
        string="Term Type",
        selection=[
            ("mid_term", "Mid-Term"),
            ("final", "Final"),
        ],
        required=True,
        help=(
            "Kind of term the report card covers: "
            "Mid-Term = mid-term report card, "
            "Final = end-of-term report card."
        ),
    )
    auto_create_on_enrollment_open = fields.Boolean(
        string="Auto-Create on Enrollment Open",
        default=False,
        help=(
            "When checked, a draft report card of this type is created, "
            "with one line per subject of the grade and no score, for "
            "every enrollment that has a homeroom and matches the "
            "Applicable Schools and Applicable Grades (empty = all) when "
            "the enrollment is opened. The draft report card is "
            "cancelled with the enrollment. The scores stay empty until "
            "Compute Scores."
        ),
    )
    school_ids = fields.Many2many(
        string="Applicable Schools",
        comodel_name="school",
        relation="rel_school_report_card_type_2_school",
        column1="type_id",
        column2="school_id",
        help=(
            "Schools whose enrollments get a draft report card of this "
            "type. Leave empty to apply to all schools. Only used by the "
            "automatic creation on enrollment open."
        ),
    )
    grade_ids = fields.Many2many(
        string="Applicable Grades",
        comodel_name="school_grade",
        relation="rel_school_report_card_type_2_grade",
        column1="type_id",
        column2="grade_id",
        help=(
            "Grades whose enrollments get a draft report card of this "
            "type. Leave empty to apply to all grades. Only used by the "
            "automatic creation on enrollment open."
        ),
    )
    assessment_mode = fields.Selection(
        string="Assessment Mode",
        selection=[
            ("numeric", "Numeric"),
            ("narrative", "Narrative"),
        ],
        required=True,
        default="numeric",
        help=(
            "How the report card of this type is assessed: "
            "Numeric = scores weighted into a final score, "
            "Narrative = predicates and descriptions only, with no "
            "weights and no score columns."
        ),
    )
    photo_slot_count = fields.Integer(
        string="Activity Photo Slots",
        default=0,
        help=(
            "Number of activity photos, with a caption each, that a "
            "subject line or a co-curricular line of the report card may "
            "hold. 0 turns the activity photos off."
        ),
    )
    print_action_id = fields.Many2one(
        string="Print Action",
        comodel_name="ir.actions.report",
        domain=[("model", "=", "school_report_card")],
        ondelete="set null",
        help="Report action used by the Print Report Card button for this "
        "type. Leave empty to print with the standard report card.",
    )
    average_component_ids = fields.Many2many(
        string="Averaged Components",
        comodel_name="school_score_component",
        relation="school_report_card_type_average_component_rel",
        column1="type_id",
        column2="component_id",
        help=(
            "Score components whose scores are averaged into one part "
            "of the final score. A component without a score is left "
            "out of the average."
        ),
    )
    average_weight = fields.Float(
        string="Average Weight (%)",
        help=(
            "Weight, in percent, of the average of the averaged "
            "components in the final score."
        ),
    )
    weight_ids = fields.One2many(
        string="Component Weights",
        comodel_name="school_report_card_type_weight",
        inverse_name="type_id",
        help=(
            "Weight of every score component that is not averaged. "
            "The average weight plus these weights must total 100%."
        ),
    )
    print_column_ids = fields.One2many(
        string="Printed Columns",
        comodel_name="school_report_card_type_print_column",
        inverse_name="type_id",
        help=(
            "Score component columns printed on the mid-term report card, "
            "at most four, in the order of their sequence. Leave empty to "
            "print only the final score."
        ),
    )
    display_component_ids = fields.Many2many(
        string="Displayed Columns",
        comodel_name="school_score_component",
        compute="_compute_display_component_ids",
        readonly=True,
        help=(
            "Score components printed as score columns on the report "
            "card, taken from the printed columns in order."
        ),
    )
    rounding_threshold = fields.Float(
        string="Rounding Threshold",
        required=True,
        default=0.56,
        digits=(3, 2),
        help=(
            "Decimal part from which the final score is rounded up. "
            "With 0.56, a score of 87.56 becomes 88 and 87.55 "
            "becomes 87. It must be between 0 and 1."
        ),
    )

    total_weight = fields.Float(
        string="Total Weight",
        compute="_compute_total_weight",
        store=True,
        readonly=True,
        help=(
            "Average weight plus the weights of all component lines. "
            "It must total 100%."
        ),
    )

    @api.depends("print_column_ids.component_id", "print_column_ids.sequence")
    def _compute_display_component_ids(self):
        """Compute the printed score components in column order.

        The result follows the sequence of the printed columns, so it is
        the single source of truth for the columns of the report card.
        """
        for record in self:
            result = record.print_column_ids.sorted("sequence").mapped("component_id")
            record.display_component_ids = result

    @api.depends("average_weight", "weight_ids.weight")
    def _compute_total_weight(self):
        """Compute the sum of the average weight and the line weights.

        Stored, so a change to any weight line recomputes it and the
        total weight check runs after all lines of a save are written.
        """
        for record in self:
            result = record.average_weight + sum(record.weight_ids.mapped("weight"))
            record.total_weight = result

    @api.constrains("total_weight", "assessment_mode")
    def _check_total_weight(self):
        """Reject a configuration whose weights do not total 100%.

        :raises ValidationError: when ``_check_total_weight_condition``
            returns False.
        """
        for record in self.sudo():
            if not record._check_total_weight_condition():
                error_message = (
                    _(
                        """
Context: Validate report card type
Database ID: %s
Problem: Total weight must be 100%%.
Solution: Adjust the average weight and the component weights to total 100%%
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_total_weight_condition(self):
        """Tell whether the average weight and line weights total 100.

        Extension point: override to change the expected total without
        touching the error message.

        :return: True when the type is narrative, or when the sum is 100
            to two decimals; never raises.
        """
        self.ensure_one()
        if self.assessment_mode == "narrative":
            return True
        total = self.average_weight + sum(self.weight_ids.mapped("weight"))
        return float_compare(total, 100.0, precision_digits=2) == 0

    @api.model
    def _get_photo_slot_count(self, grade, term_type=False):
        """Return the activity photo slots a grade may use.

        The slots are the highest ``photo_slot_count`` of the active
        report card types whose Applicable Grades are empty or hold the
        grade. The types are read as the superuser, because a teacher
        may not read the report card types.

        :param grade: the ``school_grade`` record
        :param term_type: only the types of this term type are taken
            (``mid_term`` or ``final``); every type when False
        :return: the number of slots, 0 when no type applies
        :rtype: int
        """
        domain = [("active", "=", True)] + (
            [("term_type", "=", term_type)] if term_type else []
        )
        types = self.sudo().search(domain)
        types = types.filtered(lambda t: not t.grade_ids or grade in t.grade_ids)
        return max(types.mapped("photo_slot_count") or [0])

    @api.constrains("print_action_id")
    def _check_print_action_model(self):
        """Refuse a print action that does not print report cards.

        :raises ValidationError: when the model of the print action is
            not ``school_report_card``.
        """
        for record in self.sudo():
            action = record.print_action_id
            if action and action.model != "school_report_card":
                error_message = (
                    _(
                        """
Context: Save report card type
Database ID: %s
Problem: The print action %s does not print report cards.
Solution: Choose a report action of the report card
"""
                    )
                    % (record.id, action.name)
                )
                raise ValidationError(error_message)

    @api.constrains("photo_slot_count")
    def _check_photo_slot_count(self):
        """Reject a negative number of activity photo slots.

        :raises ValidationError: when
            ``_check_photo_slot_count_condition`` returns False.
        """
        for record in self.sudo():
            if not record._check_photo_slot_count_condition():
                error_message = (
                    _(
                        """
Context: Validate report card type
Database ID: %s
Problem: Activity photo slots must not be negative.
Solution: Enter 0 to turn the photos off, or a positive number of slots
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_photo_slot_count_condition(self):
        """Tell whether the number of photo slots is not negative.

        Extension point: override to change the accepted range without
        touching the error message.

        :return: True when ``photo_slot_count`` is 0 or more; never
            raises.
        """
        self.ensure_one()
        return self.photo_slot_count >= 0

    @api.constrains("average_component_ids", "weight_ids")
    def _check_component_weighted_once(self):
        """Reject a component that is weighted more than once.

        :raises ValidationError: when
            ``_check_component_weighted_once_condition`` returns False.
        """
        for record in self.sudo():
            if not record._check_component_weighted_once_condition():
                error_message = (
                    _(
                        """
Context: Validate report card type
Database ID: %s
Problem: A component may only be weighted once.
Solution: Keep each component either averaged or in one weight line
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_component_weighted_once_condition(self):
        """Tell whether no component is averaged and weighted twice.

        Extension point: override to allow repeated components without
        touching the error message.

        :return: True when the weight lines and the averaged components
            share no component and no weight line repeats a component;
            never raises.
        """
        self.ensure_one()
        line_components = self.weight_ids.mapped("component_id")
        if len(line_components) != len(self.weight_ids):
            return False
        return not (line_components & self.average_component_ids)

    @api.constrains("average_weight", "average_component_ids")
    def _check_average_components_required(self):
        """Reject an average weight without averaged components.

        :raises ValidationError: when
            ``_check_average_components_required_condition`` returns
            False.
        """
        for record in self.sudo():
            if not record._check_average_components_required_condition():
                error_message = (
                    _(
                        """
Context: Validate report card type
Database ID: %s
Problem: Averaged components are required when the average weight is set.
Solution: Select the averaged components or set the average weight to 0
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_average_components_required_condition(self):
        """Tell whether an average weight has averaged components.

        Extension point: override to relax the rule without touching
        the error message.

        :return: True when the average weight is not above 0 or at
            least one component is averaged; never raises.
        """
        self.ensure_one()
        if self.average_weight > 0.0:
            return bool(self.average_component_ids)
        return True

    @api.constrains("rounding_threshold")
    def _check_rounding_threshold(self):
        """Reject a rounding threshold outside the 0 to 1 range.

        :raises ValidationError: when
            ``_check_rounding_threshold_condition`` returns False.
        """
        for record in self.sudo():
            if not record._check_rounding_threshold_condition():
                error_message = (
                    _(
                        """
Context: Validate report card type
Database ID: %s
Problem: Rounding threshold must be between 0 and 1.
Solution: Enter a rounding threshold above 0 and below 1
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_rounding_threshold_condition(self):
        """Tell whether the rounding threshold is between 0 and 1.

        Extension point: override to change the accepted range without
        touching the error message.

        :return: True when 0 < ``rounding_threshold`` < 1; never
            raises.
        """
        self.ensure_one()
        return 0.0 < self.rounding_threshold < 1.0

    def compute_average_score(self, scores):
        """Compute the rounded mean of the averaged components.

        The mean of the scores of the averaged components is rounded
        to a whole number half-up, before it is weighted. A component
        without a score is not in the mean, and a score of 0 that is in
        the dict counts as a score.

        :param dict scores: score per component, ``{component_id:
            float}``; a component without a score is not in the dict.
        :return: the rounded mean, or None when no averaged component
            has a score.
        :rtype: float or None
        """
        self.ensure_one()
        average_scores = [
            scores[component.id]
            for component in self.average_component_ids
            if component.id in scores
        ]
        if not average_scores:
            return None
        mean = sum(average_scores) / len(average_scores)
        return float_round(mean, precision_digits=0)

    def compute_final_score(self, scores):
        """Compute the rounded final score from the component scores.

        The averaged components give one part (their mean, rounded to
        a whole number half-up before it is weighted) and every weight
        line gives one part, left unrounded. A part without a score is
        left out and the remaining weights are normalized, so a missing
        score never pulls the final score down to 0. A score of 0 that
        is in the dict counts as a score and enters the mean.

        :param dict scores: score per component, ``{component_id:
            float}``; a component without a score is not in the dict.
        :return: the final score rounded with the rounding threshold,
            or 0.0 when no part has a score.
        :rtype: float
        """
        self.ensure_one()
        parts = []
        average = self.compute_average_score(scores)
        if average is not None:
            parts.append((self.average_weight, average))
        for line in self.weight_ids:
            if line.component_id.id in scores:
                parts.append((line.weight, scores[line.component_id.id]))
        total_weight = sum(weight for weight, _score in parts)
        if not total_weight:
            return 0.0
        raw = sum(weight * score for weight, score in parts) / total_weight
        rounded = float_round(raw, precision_digits=2)
        floor_value = math.floor(rounded)
        fraction = rounded - floor_value
        if float_compare(fraction, self.rounding_threshold, precision_digits=2) >= 0:
            floor_value += 1
        return float(floor_value)
