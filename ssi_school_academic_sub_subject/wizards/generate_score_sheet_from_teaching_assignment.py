# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


class GenerateScoreSheetFromTeachingAssignment(models.TransientModel):
    # Gives the score sheet the sub subject of the teaching line.
    _inherit = "generate_score_sheet_from_teaching_assignment"

    def _prepare_score_sheet_values(self, line):
        """Add the sub subject of the line to the new score sheet.

        :param line: the ``school_teaching_assignment_line`` record
        :return: dict of ``school_score_sheet`` values
        """
        values = super()._prepare_score_sheet_values(line)
        values["sub_subject_id"] = line.sub_subject_id.id
        return values
