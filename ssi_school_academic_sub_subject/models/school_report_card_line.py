# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


class SchoolReportCardLine(models.Model):
    # The score of a subject with sub subjects is the average over the
    # score sheets of the sub subjects.
    _name = "school_report_card_line"
    _inherit = ["school_report_card_line"]

    # Overrides the parent without super(): the parent keeps the score
    # of one sheet only. With one sheet the result is the same.
    def _get_component_scores(self):
        """Average the scores of the student per component.

        Reads the scored lines of the locked columns of every score
        sheet of the subject and takes the plain mean per component,
        without weighting the sub subjects and without rounding.

        :return: score per component, ``{component_id: score}``.
        :rtype: dict
        """
        self.ensure_one()
        # The score sheets are owned by their teachers; the report card
        # reads them for the homeroom teacher, so sudo is needed.
        lines = (
            self.env["school_score_sheet_line"]
            .sudo()
            .search(self._get_scored_line_domain())
        )
        scores = {}
        for line in lines:
            scores.setdefault(line.component_id.id, []).append(line.score)
        return {key: sum(values) / len(values) for key, values in scores.items()}

    def _get_sub_subject_curriculum_line(self):
        """Return the curriculum line of the subject of this line.

        It is the line of the open curriculum of the school of the
        enrollment, the academic year of the term of the report card
        and the grade of the report card.

        :return: the ``school_curriculum_line``, empty when there is
            none
        :rtype: recordset of ``school_curriculum_line``
        """
        self.ensure_one()
        card = self.report_card_id
        curriculum = (
            self.env["school_curriculum"]
            .sudo()
            .search(
                [
                    ("state", "=", "open"),
                    ("school_id", "=", card.enrollment_id.school_id.id),
                    ("academic_year_id", "=", card.academic_term_id.year_id.id),
                    ("grade_id", "=", card.grade_id.id),
                ],
                limit=1,
            )
        )
        return curriculum.line_ids.filtered(lambda r: r.subject_id == self.subject_id)[
            :1
        ]
