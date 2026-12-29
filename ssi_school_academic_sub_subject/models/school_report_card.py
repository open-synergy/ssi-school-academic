# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, models
from odoo.exceptions import UserError


class SchoolReportCard(models.Model):
    # A subject with sub subjects is only computed once the score sheet
    # of every sub subject is locked.
    _name = "school_report_card"
    _inherit = ["school_report_card"]

    def _compute_scores(self):
        """Check the sub subject sheets, then fill the final scores.

        :raises UserError: see ``_check_sub_subject_sheets``; also when
            the report card is not in draft state.
        :return: nothing
        """
        self.ensure_one()
        self._check_draft_state("Compute scores")
        for line in self.line_ids:
            self._check_sub_subject_sheets(line)
        return super()._compute_scores()

    def _check_sub_subject_sheets(self, line):
        """Require a locked score sheet for every sub subject of a line.

        Nothing is checked for a subject without sub subjects in the
        curriculum. A sheet counts when it is not cancelled and holds
        the student row of the enrollment, also the sheet of the subject
        class group of the student. It is locked when it has a column
        and every column is locked.

        :param line: the ``school_report_card_line`` record
        :raises UserError: when a sub subject has no sheet, or a sheet
            has a column that is not locked.
        :return: nothing
        """
        self.ensure_one()
        rows = line._get_sub_subject_curriculum_line().sub_subject_ids
        missing = []
        unlocked = []
        for sub_subject in rows.mapped("sub_subject_id"):
            sheets = (
                self.env["school_score_sheet"]
                .sudo()
                .search(
                    [
                        ("state", "!=", "cancel"),
                        ("subject_id", "=", line.subject_id.id),
                        ("sub_subject_id", "=", sub_subject.id),
                        ("academic_term_id", "=", self.academic_term_id.id),
                        (
                            "student_line_ids.enrollment_id",
                            "=",
                            self.enrollment_id.id,
                        ),
                    ]
                )
            )
            if not sheets:
                missing.append(sub_subject.name)
            for sheet in sheets:
                columns = sheet.column_ids
                if not columns or not all(columns.mapped("is_locked")):
                    unlocked.append("%s (%s)" % (sub_subject.name, sheet.display_name))
        if missing:
            error_message = (
                _(
                    """
Document Type: %s
Context: Compute scores
Database ID: %s
Problem: Subject %s has no score sheet yet for these sub subjects: %s
Solution: Generate the score sheets of the sub subjects and lock their columns
"""
                )
                % (
                    self._description,
                    self.id,
                    line.subject_id.name,
                    ", ".join(missing),
                )
            )
            raise UserError(error_message)
        if unlocked:
            error_message = (
                _(
                    """
Document Type: %s
Context: Compute scores
Database ID: %s
Problem: Subject %s has score sheets that are not locked: %s
Solution: Lock every column of these score sheets
"""
                )
                % (
                    self._description,
                    self.id,
                    line.subject_id.name,
                    ", ".join(unlocked),
                )
            )
            raise UserError(error_message)
