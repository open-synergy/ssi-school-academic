# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, models
from odoo.exceptions import UserError

from odoo.addons.ssi_decorator import ssi_decorator


class SchoolStudentMutation(models.Model):
    # Moves the score lines of the mutated student to the score sheet
    # of the destination class, and refuses a mutation that would lose
    # a score or move it into a sheet that cannot take it.
    _inherit = "school_student_mutation"

    def _get_score_sheet_lines(self):
        """Return the score lines the mutation moves.

        The lines are the ones of the mutated enrollment on the score
        sheets that are not cancelled, in the academic term of the
        enrollment, and in the source grade class. The source grade
        class is the snapshot of the mutation; when it is empty, every
        grade class other than the destination counts as the source.
        The lines are read as the superuser.

        :return: ``school_score_sheet_line`` records
        """
        self.ensure_one()
        enrollment = self.enrollment_id
        domain = [
            ("enrollment_id", "=", enrollment.id),
            ("sheet_id.state", "!=", "cancel"),
            ("sheet_id.academic_term_id", "=", enrollment.academic_term_id.id),
            ("sheet_id.study_group_id", "=", False),
        ]
        if self.source_grade_class_id:
            domain.append(
                ("sheet_id.grade_class_id", "=", self.source_grade_class_id.id)
            )
        else:
            domain.append(
                ("sheet_id.grade_class_id", "!=", self.destination_grade_class_id.id)
            )
        return self.env["school_score_sheet_line"].sudo().search(domain)

    def _get_destination_score_sheet(self, sheet):
        """Return the score sheet that takes the lines of a source sheet.

        The destination sheet has the same academic term and subject as
        the source sheet, and the destination grade class of the
        mutation. A cancelled sheet does not count.

        :param sheet: the source ``school_score_sheet`` record
        :return: the destination ``school_score_sheet`` record, empty
            when there is none
        """
        self.ensure_one()
        return (
            self.env["school_score_sheet"]
            .sudo()
            .search(
                [
                    ("state", "!=", "cancel"),
                    ("academic_term_id", "=", sheet.academic_term_id.id),
                    ("grade_class_id", "=", self.destination_grade_class_id.id),
                    ("study_group_id", "=", False),
                    ("subject_id", "=", sheet.subject_id.id),
                ],
                limit=1,
            )
        )

    def _raise_score_sheet_move(self, problem, solution):
        """Raise the error of a score sheet that cannot take the move.

        :param str problem: the problem line of the message
        :param str solution: the solution line of the message
        :raises UserError: always.
        """
        self.ensure_one()
        error_message = (
            _(
                """
Context: Complete class mutation
Database ID: %s
Problem: %s
Solution: %s
"""
            )
            % (self.id, problem, solution)
        )
        raise UserError(error_message)

    @ssi_decorator.pre_done_check()
    def _20_check_score_sheet_move(self):
        """Refuse completion when the scores cannot move to the new class.

        Pre-done hook: for each score sheet that holds a line of the
        enrollment, the sheet must be draft, the destination sheet of
        the same subject must exist and be draft, none of the lines may
        be in a locked column, and the same column of the destination
        sheet must not be locked. The message names the sheet and the
        column, so no score is lost silently.

        :raises UserError: when a score sheet cannot take the move.
        """
        self.ensure_one()
        lines = self._get_score_sheet_lines()
        for sheet in lines.mapped("sheet_id"):
            label = "%s (%s)" % (sheet.display_name, sheet.subject_id.display_name)
            if sheet.state != "draft":
                self._raise_score_sheet_move(
                    _("The score sheet %s is not in draft state.") % (label,),
                    _("Restart the score sheet, or cancel the mutation"),
                )
            sheet_lines = lines.filtered(lambda r, s=sheet: r.sheet_id == s)
            locked = sheet_lines.filtered("is_locked").mapped("component_id")
            if locked:
                self._raise_score_sheet_move(
                    _("The column %s of the score sheet %s is locked.")
                    % (", ".join(locked.mapped("display_name")), label),
                    _("Unlock the column before completing the mutation"),
                )
            destination = self._get_destination_score_sheet(sheet)
            if not destination:
                self._raise_score_sheet_move(
                    _(
                        "The destination class has no score sheet for the "
                        "subject of the score sheet %s."
                    )
                    % (label,),
                    _("Create the score sheet of the destination class first"),
                )
            if destination.state != "draft":
                self._raise_score_sheet_move(
                    _("The destination score sheet %s is not in draft state.")
                    % (destination.display_name,),
                    _("Restart the destination score sheet first"),
                )
            target_locked = destination.column_ids.filtered("is_locked").mapped(
                "component_id"
            ) & sheet_lines.mapped("component_id")
            if target_locked:
                self._raise_score_sheet_move(
                    _("The column %s of the destination score sheet %s is locked.")
                    % (", ".join(target_locked.mapped("display_name")), label),
                    _("Unlock the column before completing the mutation"),
                )

    @ssi_decorator.post_done_action()
    def _30_move_score_sheet_line(self):
        """Move the score lines to the sheet of the destination class.

        Post-done hook: each line of the enrollment on a source sheet is
        written to the destination sheet of the same subject, with its
        score. The lines are moved as the superuser, because the user
        who completes a mutation may not write a score sheet.

        :return: nothing
        """
        self.ensure_one()
        lines = self._get_score_sheet_lines()
        for sheet in lines.mapped("sheet_id"):
            destination = self._get_destination_score_sheet(sheet)
            lines.filtered(lambda r, s=sheet: r.sheet_id == s).write(
                {"sheet_id": destination.id}
            )
