# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


class CopyTeachingAssignmentFromPreviousTerm(models.TransientModel):
    # Copies the sub subject of the source line to the new line.
    _inherit = "copy_teaching_assignment_from_previous_term"

    def _prepare_assignment_line_values(self, line, target, homeroom):
        """Add the sub subject of the source line to the new line.

        :param line: the source ``school_teaching_assignment_line``
        :param target: the new ``school_teaching_assignment``
        :param homeroom: the ``school_homeroom`` of the target term
        :return: dict of ``school_teaching_assignment_line`` values
        """
        values = super()._prepare_assignment_line_values(line, target, homeroom)
        values["sub_subject_id"] = line.sub_subject_id.id
        return values
