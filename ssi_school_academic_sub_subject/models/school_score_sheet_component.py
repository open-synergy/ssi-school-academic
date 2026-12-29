# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, models
from odoo.exceptions import ValidationError


class SchoolScoreSheetComponent(models.Model):
    # A column of a sub subject sheet measures objectives of that sub
    # subject only.
    _name = "school_score_sheet_component"
    _inherit = ["school_score_sheet_component"]

    def _check_objective_scope(self):
        """Raise when an objective is outside the scope of the sheet.

        Adds the sub subject to the scope of the parent: on a sheet of a
        sub subject, every objective must belong to that sub subject. A
        sheet without a sub subject accepts any objective of its subject.

        :raises ValidationError: when an objective belongs to another
            subject, grade, academic term or sub subject than the sheet.
        """
        super()._check_objective_scope()
        for record in self:
            sub_subject = record.sheet_id.sub_subject_id
            if not sub_subject:
                continue
            for objective in record.objective_ids:
                if objective.sub_subject_id != sub_subject:
                    error_message = (
                        _(
                            """
Context: Save score sheet component
Database ID: %s
Problem: Objective %s is not of the sub subject of the score sheet.
Solution: Choose only objectives of the sub subject of the sheet
"""
                        )
                        % (record.id, objective.display_name)
                    )
                    raise ValidationError(error_message)
