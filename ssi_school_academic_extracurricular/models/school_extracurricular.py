# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolExtracurricular(models.Model):
    # Extension class: an activity can be assessed with a letter grade
    # table and a list of sub-criteria instead of the four-level
    # predicate. The option is off by default, so an activity that does
    # not turn it on behaves as before.
    _name = "school_extracurricular"
    _inherit = ["school_extracurricular"]

    use_letter_grade = fields.Boolean(
        string="Letter Grade",
        default=False,
        help="Tick it to assess the participants of this activity with "
        "a letter grade of the chosen table and one grade per "
        "sub-criterion. Leave it off to keep the four-level "
        "predicate.",
    )
    predicate_id = fields.Many2one(
        string="Letter Grade Table",
        comodel_name="school_score_predicate",
        domain="[('usage', '=', 'special')]",
        ondelete="restrict",
        help="Predicate table that gives the letter grades of this "
        "activity. Only tables with the Special usage are offered. "
        "Required when Letter Grade is ticked.",
    )
    criterion_ids = fields.One2many(
        string="Sub-Criteria",
        comodel_name="school_extracurricular_criterion",
        inverse_name="extracurricular_id",
        help="Sub-criteria graded separately for each participant, "
        "e.g. Speaking and Listening.",
    )

    @api.constrains("use_letter_grade", "predicate_id")
    def _check_predicate_id_required(self):
        """Reject an activity with Letter Grade on and no table.

        :raises ValidationError: when
            ``_check_predicate_id_required_condition`` returns False.
        """
        for record in self.sudo():
            if not record._check_predicate_id_required_condition():
                error_message = (
                    _(
                        """
Context: Validate extracurricular letter grade
Database ID: %s
Problem: An activity with Letter Grade needs a letter grade table.
Solution: Choose the Letter Grade Table or untick Letter Grade
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_predicate_id_required_condition(self):
        """Tell whether the activity has the table its option requires.

        Extension point: override to relax the requirement without
        touching the error message.

        :return: False when Letter Grade is on and no table is chosen;
            True otherwise; never raises.
        """
        self.ensure_one()
        if not self.use_letter_grade:
            return True
        return bool(self.predicate_id)
