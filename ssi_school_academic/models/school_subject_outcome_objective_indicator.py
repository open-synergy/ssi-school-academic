# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SchoolSubjectOutcomeObjectiveIndicator(models.Model):
    """Represents an achievement indicator (IKTP) of a learning objective.

    An indicator is a detail line of one learning objective (TP). It
    has a code and a description. It has no academic term of its own:
    the term follows the learning outcome of the objective. A teacher
    manages the indicators of the objectives of the own teaching only.
    """

    _name = "school_subject_outcome_objective_indicator"
    _description = "School Subject Outcome Objective Indicator"
    _rec_name = "code"
    _order = "objective_id, sequence, id"

    objective_id = fields.Many2one(
        string="Learning Objective",
        comodel_name="school_subject_outcome_objective",
        required=True,
        ondelete="cascade",
        help="Learning objective this indicator belongs to.",
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Order of the indicator under its learning objective.",
    )
    code = fields.Char(
        string="Code",
        required=True,
        help="Short code of the indicator, for example 1.4.a.",
    )
    description = fields.Text(
        string="Description",
        required=True,
        help="Description of the achievement indicator.",
    )
    keywords = fields.Char(
        string="Keywords",
        help="Keywords separated by commas, matched without regard to "
        "upper or lower case. The assessment journal suggests this "
        "indicator for a note that contains one of them.",
    )

    def write(self, vals):
        """Write the indicators, then check the write access again.

        The record rule is checked before the write only, so moving an
        indicator to a learning objective of another scope would pass.
        The rule is checked once more after the write.

        :param vals: values to write
        :return: ``True``
        :raises AccessError: when the indicator is out of the scope of
            the user after the write.
        """
        result = super().write(vals)
        self.check_access_rule("write")
        return result
