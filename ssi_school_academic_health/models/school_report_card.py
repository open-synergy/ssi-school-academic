# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SchoolReportCard(models.Model):
    # Extension class: adds the health section of the report card, which
    # Compute Scores fills from the latest done health examination of the
    # student in the term of the report card. The section is read with
    # the access of the report card, not of the health examination.
    _name = "school_report_card"
    _inherit = ["school_report_card"]

    show_health_data = fields.Boolean(
        string="Show Health Data",
        related="type_id.show_health_data",
        readonly=True,
        help="Whether the Report Card Type shows the health section.",
    )
    health_ids = fields.One2many(
        string="Health",
        comodel_name="school_report_card_health",
        inverse_name="report_card_id",
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="Value of each health aspect of the student, copied from the "
        "health examination.",
    )
    health_note = fields.Text(
        string="Health Note",
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="Note of the health examination, copied when the scores are " "computed.",
    )

    def _compute_scores(self):
        """Compute the scores, then fill the health section.

        :return: nothing
        """
        super()._compute_scores()
        if self.type_id.show_health_data:
            self._fill_health()

    def _fill_health(self):
        """Fill the health section from the latest done examination.

        Runs only when the report card has no health line yet, so
        computing again never duplicates a line and a line or a note
        edited by hand is kept. One line is added per score of the
        examination, ordered by the sequence of the aspect, and the note
        of the examination is copied. A student without a done
        examination in the term gets no line.

        :return: nothing
        """
        self.ensure_one()
        if self.health_ids:
            return
        examination = self.student_id.sudo()._get_health_examination(
            self.academic_term_id
        )
        if not examination:
            return
        scores = examination.score_ids.sorted(
            key=lambda score: (score.aspect_id.sequence, score.id)
        )
        values = [self._prepare_health_values(score) for score in scores]
        if values:
            self.env["school_report_card_health"].sudo().create(values)
        self.sudo().health_note = examination.note

    def _prepare_health_values(self, score):
        """Build the values of one health line.

        :param score: the ``school_health_examination_score`` to copy
        :return: dict of ``school_report_card_health`` values
        """
        self.ensure_one()
        return {
            "report_card_id": self.id,
            "sequence": score.aspect_id.sequence,
            "aspect_id": score.aspect_id.id,
            "value_id": score.value_id.id,
            "value_numeric": score.value_numeric,
        }
