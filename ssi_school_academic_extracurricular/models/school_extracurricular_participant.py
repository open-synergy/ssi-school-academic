# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolExtracurricularParticipant(models.Model):
    # Extension class: when the predicate or the letter grade of a
    # participation is filled, the draft report card of the student gets
    # the line of the activity without waiting for Compute Scores. The
    # letter grade and the grades of the sub-criteria are written by the
    # coach next to the four-level predicate, on activities that turned
    # Letter Grade on.
    _name = "school_extracurricular_participant"
    _inherit = ["school_extracurricular_participant"]

    use_letter_grade = fields.Boolean(
        string="Letter Grade Used",
        related="extracurricular_id.use_letter_grade",
        help="Tells whether the activity is assessed with a letter "
        "grade. Taken from the activity.",
    )
    letter_grade_predicate_id = fields.Many2one(
        string="Letter Grade Table",
        comodel_name="school_score_predicate",
        related="extracurricular_id.predicate_id",
        help="Letter grade table of the activity. It gives the letter "
        "grades offered on this participation.",
    )
    predicate_line_id = fields.Many2one(
        string="Letter Grade",
        comodel_name="school_score_predicate_line",
        domain="[('predicate_id', '=', letter_grade_predicate_id)]",
        ondelete="restrict",
        readonly=True,
        states={
            "open": [
                ("readonly", False),
            ],
            "done": [
                ("readonly", False),
            ],
        },
        help="Letter grade the coach gives to the student in the "
        "activity, chosen from the table of the activity. Filled in "
        "while the participation is open or done.",
    )
    criterion_line_ids = fields.One2many(
        string="Sub-Criteria Grades",
        comodel_name="school_extracurricular_participant_criterion",
        inverse_name="participant_id",
        readonly=True,
        states={
            "open": [
                ("readonly", False),
            ],
            "done": [
                ("readonly", False),
            ],
        },
        help="Letter grade of each sub-criterion of the activity. The "
        "coach adds one line per sub-criterion to grade.",
    )

    @api.constrains("extracurricular_id", "predicate_line_id")
    def _check_predicate_line_of_table(self):
        """Reject a letter grade of another table.

        :raises ValidationError: when
            ``_check_predicate_line_of_table_condition`` returns False.
        """
        for record in self.sudo():
            if not record._check_predicate_line_of_table_condition():
                error_message = (
                    _(
                        """
Context: Validate extracurricular participant
Database ID: %s
Problem: The letter grade is not a line of the letter grade table of
the activity.
Solution: Choose a letter grade of the table of the activity
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_predicate_line_of_table_condition(self):
        """Tell whether the letter grade is a line of the table.

        Extension point: override to relax the rule without touching
        the error message. A participation without a letter grade is
        always valid.

        :return: True when the letter grade belongs to the table of
            the activity; never raises.
        """
        self.ensure_one()
        if not self.predicate_line_id:
            return True
        table = self.extracurricular_id.predicate_id
        return self.predicate_line_id.predicate_id == table

    def write(self, vals):
        """Add the report card line when a grade or the state changes.

        :param vals: values to write
        :type vals: dict
        :return: result of the parent write
        :rtype: bool
        """
        res = super().write(vals)
        if "predicate" in vals or "predicate_line_id" in vals or "state" in vals:
            self._add_report_card_extracurricular()
        return res

    def _add_report_card_extracurricular(self):
        """Add the line of each ready participation to the draft report card.

        A participation is ready when it is open or done and already
        has a predicate or a letter grade. The report cards are the draft ones of the
        same student in the same academic term. They are read with
        ``sudo()`` because the coach may have no access to them.

        :return: nothing
        """
        report_card_model = self.env["school_report_card"].sudo()
        for participant in self:
            if participant.state not in ("open", "done"):
                continue
            if not participant.predicate and not participant.predicate_line_id:
                continue
            report_cards = report_card_model.search(
                [
                    ("state", "=", "draft"),
                    ("student_id", "=", participant.student_id.id),
                    ("academic_term_id", "=", participant.academic_term_id.id),
                ]
            )
            for report_card in report_cards:
                report_card._add_extracurricular_participant(participant)
