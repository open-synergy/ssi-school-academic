# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


class SchoolExtracurricularParticipant(models.Model):
    # Extension class: when the predicate of a participation is filled,
    # the draft report card of the student gets the line of the activity
    # without waiting for Compute Scores.
    _name = "school_extracurricular_participant"
    _inherit = ["school_extracurricular_participant"]

    def write(self, vals):
        """Add the report card line when the predicate or state changes.

        :param vals: values to write
        :type vals: dict
        :return: result of the parent write
        :rtype: bool
        """
        res = super().write(vals)
        if "predicate" in vals or "state" in vals:
            self._add_report_card_extracurricular()
        return res

    def _add_report_card_extracurricular(self):
        """Add the line of each ready participation to the draft report card.

        A participation is ready when it is open or done and already
        has a predicate. The report cards are the draft ones of the
        same student in the same academic term. They are read with
        ``sudo()`` because the coach may have no access to them.

        :return: nothing
        """
        report_card_model = self.env["school_report_card"].sudo()
        for participant in self:
            if participant.state not in ("open", "done"):
                continue
            if not participant.predicate:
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
