# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolCoCurricular(models.Model):
    """Represents one co-curricular module of a grade and a term.

    A module is a project or theme the students of one grade work on
    in one academic term, for example a project about the local
    culture. The name is the title of the module. The assessment of
    the homeroom picks the module that matches its grade, term and
    term type.
    """

    _name = "school_co_curricular"
    _inherit = ["mixin.master_data"]
    _description = "School Co-Curricular"

    theme = fields.Char(
        string="Theme",
        required=True,
        help="Theme the module belongs to. It is printed before the "
        "title of the module on the report card.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        required=True,
        ondelete="restrict",
        help="Grade the module is made for.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        required=True,
        ondelete="restrict",
        help="Academic term the module is run in.",
    )
    term_type = fields.Selection(
        string="Term Type",
        selection=[
            ("mid_term", "Mid-Term"),
            ("final", "Final"),
        ],
        required=True,
        help="Kind of report the module is assessed for: Mid-Term = "
        "mid-term report card, Final = end-of-term report card.",
    )
    predicate_id = fields.Many2one(
        string="Predicate Table",
        comodel_name="school_score_predicate",
        domain="[('usage', '=', 'special')]",
        ondelete="restrict",
        help="Predicate table the assessments of this module are filled "
        "with. Leave it empty to use the four default predicates (Very "
        "Good, Good, Fair, Poor).",
    )

    @api.constrains("predicate_id")
    def _check_predicate_table_scores(self):
        """Reject a table that differs from the one already used.

        :raises ValidationError: when ``_check_predicate_table_scores_condition``
            returns False.
        """
        for record in self.sudo():
            if not record._check_predicate_table_scores_condition():
                error_message = (
                    _(
                        """
Document: School Co-Curricular
Context: Change predicate table
Database ID: %s
Problem: The assessments of this module already hold predicates of \
another predicate table.
Solution: Keep the predicate table, or clear the predicates of the \
assessments first
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_predicate_table_scores_condition(self):
        """Tell whether the table matches the filled score lines.

        Extension point: override to allow another table without
        touching the error message. Scores of cancelled assessments
        are ignored.

        :return: False when a score of an assessment that is not
            cancelled has a table line of another table than the one
            of the module; never raises.
        :rtype: bool
        """
        self.ensure_one()
        scores = self.env["school_co_curricular_assessment_score"].search(
            [
                ("assessment_id.co_curricular_id", "=", self.id),
                ("assessment_id.state", "!=", "cancel"),
                ("predicate_line_id", "!=", False),
            ]
        )
        return all(
            line.predicate_id == self.predicate_id
            for line in scores.mapped("predicate_line_id")
        )
