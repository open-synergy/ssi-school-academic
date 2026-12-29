# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, models


class CopyTeachingAssignmentFromPreviousTerm(models.TransientModel):
    # Copies the sub subject of the source line to the new line, and
    # lets each sub subject keep its own main teacher.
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

    # The two methods below override the parent without super(): the
    # parent has no extension point for its main teacher check.
    def _copy_assignments(self):
        """Create the assignments and lines of the target term.

        Same as the parent, except that only a main line of the same sub
        subject blocks a main line.

        Side effect: writes the outcome on ``result_note``.

        :return: an ``ir.actions.act_window`` dict reopening the wizard
        """
        self.ensure_one()
        header_model = self.env["school_teaching_assignment"]
        line_model = self.env["school_teaching_assignment_line"]
        count_header = 0
        count_line = 0
        notes = []
        for source in self.assignment_ids:
            if header_model.search_count(
                [
                    ("teacher_id", "=", source.teacher_id.id),
                    ("academic_term_id", "=", self.target_term_id.id),
                ]
            ):
                notes.append(
                    _("Skipped %s: the teacher already has an assignment.")
                    % (source.display_name,)
                )
                continue
            target = header_model.create(
                self._prepare_assignment_values(source, self.target_term_id)
            )
            count_header += 1
            for line in source.line_ids.filtered(lambda r: not r.ended):
                if line.study_group_id:
                    copied, note = self._copy_group_line(line, target)
                    count_line += copied
                    notes += note
                    continue
                homerooms = self.env["school_homeroom"].search(
                    self._get_target_homeroom_criteria(line)
                )
                label = line.display_name
                if len(homerooms) != 1:
                    notes.append(
                        _("Skipped %s: the target term has %s matching homerooms.")
                        % (label, len(homerooms))
                    )
                    continue
                if line.role == "main" and line_model.search_count(
                    [
                        ("role", "=", "main"),
                        ("homeroom_id", "=", homerooms.id),
                        ("subject_id", "=", line.subject_id.id),
                        ("sub_subject_id", "=", line.sub_subject_id.id),
                        ("academic_term_id", "=", self.target_term_id.id),
                    ]
                ):
                    notes.append(
                        _("Skipped %s: the subject already has a main teacher.")
                        % (label,)
                    )
                    continue
                line_model.create(
                    self._prepare_assignment_line_values(line, target, homerooms)
                )
                count_line += 1
        notes.insert(
            0,
            _("Assignments copied: %s, lines copied: %s") % (count_header, count_line),
        )
        self.write({"result_note": "\n".join(notes)})
        return {
            "type": "ir.actions.act_window",
            "name": self._description,
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "new",
        }

    def _copy_group_line(self, line, target):
        """Copy a line of a study group to the copied group of the target.

        Same as the parent, except that only a main line of the same sub
        subject blocks a main line.

        :param line: the source line with a study group
        :param target: the new ``school_teaching_assignment``
        :return: number of lines created and the skip notes
        :rtype: tuple
        """
        self.ensure_one()
        groups = self.env["school_study_group"].search(
            [
                ("previous_group_id", "=", line.study_group_id.id),
                ("academic_term_id", "=", self.target_term_id.id),
                ("state", "!=", "cancel"),
            ]
        )
        if len(groups) != 1:
            return 0, [
                _("Skipped %s: the target term has %s matching groups.")
                % (line.display_name, len(groups))
            ]
        line_model = self.env["school_teaching_assignment_line"]
        if line.role == "main" and line_model.search_count(
            [
                ("role", "=", "main"),
                ("study_group_id", "=", groups.id),
                ("sub_subject_id", "=", line.sub_subject_id.id),
            ]
        ):
            return 0, [
                _("Skipped %s: the subject already has a main teacher.")
                % (line.display_name,)
            ]
        values = self._prepare_assignment_line_values(line, target, groups.browse())
        values.update({"homeroom_id": False, "study_group_id": groups.id})
        line_model.create(values)
        return 1, []
