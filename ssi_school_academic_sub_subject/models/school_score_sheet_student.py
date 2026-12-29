# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


class SchoolScoreSheetStudent(models.Model):
    # The journal narrative of a sub subject sheet uses the journal
    # lines of that sub subject only.
    _name = "school_score_sheet_student"
    _inherit = ["school_score_sheet_student"]

    def _get_journal_base_domain(self):
        """Return the domain of the journal lines of this row.

        On a sheet of a sub subject, only the lines whose learning
        objective belongs to that sub subject are kept.

        :return: a search domain for ``school_assessment_journal_line``
        :rtype: list
        """
        domain = super()._get_journal_base_domain()
        sub_subject = self.sheet_id.sub_subject_id
        if sub_subject:
            domain.append(("objective_id.sub_subject_id", "=", sub_subject.id))
        return domain
