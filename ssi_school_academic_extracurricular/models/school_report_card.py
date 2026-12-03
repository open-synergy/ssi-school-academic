# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, models


class SchoolReportCard(models.Model):  # pylint: disable=too-few-public-methods
    # Extension class: Compute Scores also fills the Extracurricular tab
    # from the extracurricular participants of the student in the term of
    # the report card. The fields and the views of the document are unchanged.
    _name = "school_report_card"
    _inherit = ["school_report_card"]

    def _compute_scores(self):
        """Compute the scores, then fill the extracurricular lines.

        :return: nothing
        """
        super()._compute_scores()
        self._fill_extracurricular()

    def _fill_extracurricular(self):
        """Fill the extracurricular lines from the student's participation.

        Runs only when the report card has no extracurricular line yet,
        so computing again never duplicates a line and a line typed by
        hand is kept. One line is added per participant, ordered by the
        name of the activity.

        :return: nothing
        """
        self.ensure_one()
        if self.extracurricular_ids:
            return
        participants = (
            self.env["school_extracurricular_participant"]
            .sudo()
            .search(self._get_extracurricular_participant_domain())
        )
        participants = participants.sorted(
            key=lambda participant: (participant.extracurricular_id.name or "")
        )
        values = [
            self._prepare_extracurricular_values(participant)
            for participant in participants
        ]
        if values:
            self.env["school_report_card_extracurricular"].sudo().create(values)

    def _add_extracurricular_participant(self, participant):
        """Add the extracurricular line of one participation.

        Does nothing when the report card is not draft, when the
        participation is not read by Compute Scores, when a line already
        points to the participation, or when a line without a reference
        has the name of the activity, which is a line of an earlier
        compute or a line typed by hand. Other lines are kept.

        :param participant: the ``school_extracurricular_participant``
        :return: nothing
        """
        self.ensure_one()
        if self.state != "draft":
            return
        domain = self._get_extracurricular_participant_domain() + [
            ("id", "=", participant.id)
        ]
        participant = (
            self.env["school_extracurricular_participant"].sudo().search(domain)
        )
        if not participant:
            return
        values = self._prepare_extracurricular_values(participant)
        for line in self.extracurricular_ids:
            if line.participant_id == participant:
                return
            if not line.participant_id and line.name == values["name"]:
                return
        self.env["school_report_card_extracurricular"].sudo().create(values)

    def _get_extracurricular_participant_domain(self):
        """Return the domain of the participants that get a line.

        Extension point: only the participations of the student of the
        report card in its academic term, open or done and already
        assessed with a predicate, are taken.

        :return: domain for ``school_extracurricular_participant``
        """
        self.ensure_one()
        return [
            ("student_id", "=", self.student_id.id),
            ("academic_term_id", "=", self.academic_term_id.id),
            ("state", "in", ["open", "done"]),
            ("predicate", "!=", False),
        ]

    def _prepare_extracurricular_values(self, participant):
        """Build the values of one extracurricular line.

        The description is a sentence made from the predicate and the
        name of the activity. The note of the coach, when filled, is
        added after the sentence.

        :param participant: the ``school_extracurricular_participant``
        :return: dict of ``school_report_card_extracurricular`` values
        """
        self.ensure_one()
        sentences = {
            "very_good": _("Very good in joining the %s activity"),
            "good": _("Good in joining the %s activity"),
            "fair": _("Fair in joining the %s activity"),
            "poor": _("Poor in joining the %s activity"),
        }
        activity = participant.extracurricular_id.name
        description = sentences[participant.predicate] % activity
        note = (participant.note or "").strip()
        if note:
            description = "%s. %s" % (description, note)
        return {
            "report_card_id": self.id,
            "name": activity,
            "description": description,
            "participant_id": participant.id,
        }
