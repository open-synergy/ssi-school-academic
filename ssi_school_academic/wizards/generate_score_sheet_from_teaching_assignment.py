# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models


class GenerateScoreSheetFromTeachingAssignment(models.TransientModel):
    """Creates the score sheets of the main teachers in one go.

    The user picks one or more teaching assignments. For every main
    line of them the wizard creates a draft score sheet for the term,
    grade class and subject of the line, owned by the user of the
    teacher, so only that teacher sees it. Only assignments that are on
    progress are handled. A line that already has a live score sheet,
    and a teacher who has no user, are skipped. The skipped lines are
    written to the result note, which the wizard shows after it ran.
    """

    _name = "generate_score_sheet_from_teaching_assignment"
    _description = "Generate Score Sheet From Teaching Assignment"

    assignment_ids = fields.Many2many(
        string="Teaching Assignments",
        comodel_name="school_teaching_assignment",
        relation="generate_score_sheet_assignment_rel",
        column1="wizard_id",
        column2="assignment_id",
        help="Teaching assignments whose main lines get a score sheet.",
    )
    result_note = fields.Text(
        string="Result",
        readonly=True,
        help="What the wizard did: the number of score sheets created "
        "and every line that was skipped, with the reason.",
    )

    @api.model
    def default_get(self, fields_list):
        """Prefill the wizard with the assignments it was opened from.

        :param fields_list: field names requested by the client
        :return: dict of default values
        """
        res = super().default_get(fields_list)
        if self.env.context.get("active_model") == "school_teaching_assignment":
            active_ids = self.env.context.get("active_ids")
            if active_ids:
                res["assignment_ids"] = [(6, 0, active_ids)]
        return res

    def action_generate(self):
        """Create the score sheets and show the result again.

        The teaching assignments are checked with the rights of the
        user before the sheets are created as the superuser, so a user
        cannot generate sheets for assignments that user cannot read.

        :return: an ``ir.actions.act_window`` dict reopening the wizard
        """
        self.mapped("assignment_ids").check_access_rights("read")
        self.mapped("assignment_ids").check_access_rule("read")
        for record in self.sudo():
            result = record._generate_score_sheets()
        return result

    def _generate_score_sheets(self):
        """Create a draft score sheet for each main line without one.

        Side effect: writes the outcome on ``result_note``.

        :return: an ``ir.actions.act_window`` dict reopening the wizard
        """
        self.ensure_one()
        sheets, notes, _no_user_lines = self._create_score_sheets()
        notes.insert(0, _("Score sheets created: %s") % (len(sheets),))
        self.write({"result_note": "\n".join(notes)})
        return {
            "type": "ir.actions.act_window",
            "name": self._description,
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "new",
        }

    def _create_score_sheets(self):
        """Create the draft score sheets and report what was skipped.

        Shared by the button of the wizard and by the hook that runs
        when a teaching assignment opens. Only an assignment that is
        on progress is handled; the other ones are skipped. A main line
        that already has a live score sheet, a main line whose subject
        is entered directly on the report card, and a main line whose
        teacher has no user, are skipped too.

        :return: a tuple ``(sheets, notes, no_user_lines)``: the score
            sheets created, the list of skip messages, and the lines
            skipped because the teacher has no user
        :rtype: tuple
        """
        self.ensure_one()
        sheet_model = self.env["school_score_sheet"]
        sheets = sheet_model.browse()
        no_user_lines = self.env["school_teaching_assignment_line"].browse()
        notes = []
        for assignment in self.assignment_ids:
            if assignment.state != "open":
                notes.append(
                    _("Skipped %s: the assignment is not in progress.")
                    % (assignment.display_name,)
                )
                continue
            for line in assignment.line_ids:
                if line.role != "main":
                    continue
                label = line.display_name
                if not self._check_line_needs_score_sheet(line):
                    notes.append(
                        _(
                            "Skipped %s: the subject is entered directly "
                            "on the report card."
                        )
                        % (label,)
                    )
                    continue
                if sheet_model.search_count(self._get_existing_sheet_criteria(line)):
                    notes.append(
                        _("Skipped %s: a score sheet already exists.") % (label,)
                    )
                    continue
                if not line.teacher_id.employee_id.user_id:
                    notes.append(_("Skipped %s: the teacher has no user.") % (label,))
                    no_user_lines |= line
                    continue
                sheets |= sheet_model.create(self._prepare_score_sheet_values(line))
        return sheets, notes, no_user_lines

    def _check_line_needs_score_sheet(self, line):
        """Tell whether a main line needs a score sheet.

        Extension point: override to skip the lines of other subjects
        that are scored without a score sheet.

        :param line: the ``school_teaching_assignment_line`` record
        :return: False when the subject of the line is a direct input
            subject, whose predicate and description are entered on the
            report card; True otherwise; never raises.
        :rtype: bool
        """
        self.ensure_one()
        return not line.subject_id.direct_input

    def _get_existing_sheet_criteria(self, line):
        """Return the domain of the score sheets that block a line.

        Extension point: a score sheet that is not cancelled for the
        same academic term, grade class and subject as the line.

        :param line: the ``school_teaching_assignment_line`` record
        :return: domain for ``school_score_sheet``
        """
        self.ensure_one()
        return [
            ("state", "!=", "cancel"),
            ("academic_term_id", "=", line.academic_term_id.id),
            ("grade_class_id", "=", line.grade_class_id.id),
            ("subject_id", "=", line.subject_id.id),
        ]

    def _prepare_score_sheet_values(self, line):
        """Build the values of the score sheet made for a line.

        Extension point. The sheet is owned by the user of the teacher
        of the line, so the record rule shows it to that teacher only.

        :param line: the ``school_teaching_assignment_line`` record
        :return: dict of ``school_score_sheet`` values
        """
        self.ensure_one()
        return {
            "academic_term_id": line.academic_term_id.id,
            "grade_class_id": line.grade_class_id.id,
            "subject_id": line.subject_id.id,
            "teacher_id": line.teacher_id.id,
            "teaching_assignment_line_id": line.id,
            "user_id": line.teacher_id.employee_id.user_id.id,
        }
