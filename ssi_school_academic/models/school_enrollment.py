# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError

from odoo.addons.ssi_decorator import ssi_decorator


class SchoolEnrollment(models.Model):
    # Adds the report cards and the score sheet lines that follow the
    # enrollment: draft report cards are created when it opens and
    # cancelled when it is cancelled, and the student is added to the
    # draft score sheets of the class when it opens and removed from
    # them when it is cancelled.
    _inherit = "school_enrollment"

    phase = fields.Char(
        string="Phase",
        compute="_compute_phase",
        compute_sudo=True,
        store=True,
        readonly=False,
        help="Curriculum phase of the student in this enrollment. It is "
        "taken from the grade and can be changed while the enrollment is "
        "draft or open. It is printed on the report card.",
    )
    phase_note = fields.Text(
        string="Phase Note",
        groups="ssi_school_academic.school_special_needs_assessment_group",
        help="Note or reference of the assessment that sets the phase.",
    )

    @api.depends("grade_id")
    def _compute_phase(self):
        """Take the phase from the grade of the enrollment."""
        for record in self:
            record.phase = record.grade_id.phase

    subject_choice_ids = fields.One2many(
        string="Subject Choices",
        comodel_name="school_enrollment_subject",
        inverse_name="enrollment_id",
        help="Subjects the student takes in the choice categories.",
    )

    def _get_subject_choice_curriculum(self):
        """Return the open curriculum of the enrollment.

        :return: the open curriculum of the school, academic year and
            grade, empty when there is none.
        :rtype: recordset of ``school_curriculum``
        """
        self.ensure_one()
        return (
            self.env["school_curriculum"]
            .sudo()
            .search(
                [
                    ("state", "=", "open"),
                    ("school_id", "=", self.school_id.id),
                    ("academic_year_id", "=", self.academic_year_id.id),
                    ("grade_id", "=", self.grade_id.id),
                ],
                limit=1,
            )
        )

    def _get_choice_rules(self):
        """Return the choice rules of the curriculum of the enrollment.

        :return: rules of the grade whose type is ``choice``
        :rtype: recordset of ``school_curriculum_category_rule``
        """
        self.ensure_one()
        curriculum = self._get_subject_choice_curriculum()
        return curriculum.category_rule_ids.filtered(
            lambda r: r.rule_type == "choice" and r.grade_id == self.grade_id
        )

    def _get_unchosen_subjects(self):
        """Return the subjects of choice rules the student does not take.

        :return: subjects of the choice categories without a choice that
            is not excluded
        :rtype: recordset of ``school_subject``
        """
        self.ensure_one()
        offered = self.env["school_subject"]
        for rule in self._get_choice_rules():
            offered |= rule._get_lines().mapped("subject_id")
        chosen = self.sudo().subject_choice_ids.filtered(lambda r: not r.excluded)
        return offered - chosen.mapped("subject_id")

    def action_fill_subject_choice(self):
        """Fill the choices of the rules that have none.

        Only draft and open enrollments are handled. For an open
        enrollment the draft score sheets are brought in line too.
        Choices that exist are not changed.

        :return: nothing
        """
        for record in self.sudo():
            if record.state not in ("draft", "open"):
                continue
            record._fill_subject_choice()
            if record.state == "open":
                subjects = record.subject_choice_ids.mapped("subject_id")
                record._sync_subject_score_sheet_line(subjects)

    def _fill_subject_choice(self):
        """Create the choices of every choice rule that has none.

        A religion rule takes the subject of the religion of the student,
        a school rule every subject offered, a student rule the choices
        of the previous enrollment of the student, an individual rule
        nothing.

        :return: nothing
        """
        self.ensure_one()
        choices = self.subject_choice_ids
        taken = choices.mapped("subject_id")
        for rule in self._get_choice_rules():
            if choices.filtered(lambda r, rule=rule: r.category_rule_id == rule):
                continue
            offered = rule._get_lines().mapped("subject_id")
            subjects, context = self._get_default_subject_choice(rule, offered)
            subjects -= taken
            taken |= subjects
            if subjects:
                self.env["school_enrollment_subject"].with_context(**context).create(
                    [
                        {
                            "enrollment_id": self.id,
                            "category_rule_id": rule.id,
                            "subject_id": subject.id,
                            "source": rule.selection_basis,
                        }
                        for subject in subjects
                    ]
                )

    def _get_default_subject_choice(self, rule, offered):
        """Return the subjects a rule gives to the student by default.

        :param rule: the choice rule.
        :param offered: subjects offered under the rule.
        :return: the subjects and the context to create them with
        :rtype: tuple
        """
        self.ensure_one()
        result = offered.browse()
        context = {}
        if rule.selection_basis == "religion":
            religion = self.student_id.religion_id
            if religion:
                result = offered.filtered(lambda r: r.religion_id == religion)[:1]
        elif rule.selection_basis == "school":
            result = offered
        elif rule.selection_basis == "student":
            previous = self._get_previous_enrollment()
            chosen = previous.subject_choice_ids.filtered(lambda r: not r.excluded)
            result = offered & chosen.mapped("subject_id")
            context = {"subject_choice_copy": True}
        return result, context

    def _get_previous_enrollment(self):
        """Return the latest earlier enrollment of the student.

        :return: the open or done enrollment of the term before this one,
            empty when there is none
        :rtype: recordset of ``school_enrollment``
        """
        self.ensure_one()
        enrollments = self.search(
            [
                ("id", "!=", self.id),
                ("student_id", "=", self.student_id.id),
                ("state", "in", ["open", "done"]),
                (
                    "academic_term_id.date_start",
                    "<",
                    self.academic_term_id.date_start,
                ),
            ]
        )
        return enrollments.sorted(
            key=lambda r: (r.academic_term_id.date_start, r.id), reverse=True
        )[:1]

    @ssi_decorator.post_open_action()
    def _40_fill_subject_choice(self):
        """Fill the subject choices when the enrollment opens.

        Post-open hook: runs before the report cards are created.

        :return: nothing
        """
        self.ensure_one()
        self.sudo()._fill_subject_choice()

    @ssi_decorator.post_open_action()
    def _45_check_subject_choice(self):
        """Check the number of subjects chosen under every rule.

        Post-open hook: runs after the choices are filled. A religion
        rule without a matching subject only posts a warning.

        :return: nothing
        :raises UserError: when a rule has too few or too many choices.
        """
        self.ensure_one()
        record = self.sudo()
        for rule in record._get_choice_rules():
            chosen = record.subject_choice_ids.filtered(
                lambda r, rule=rule: r.category_rule_id == rule and not r.excluded
            )
            count = len(chosen)
            if rule.min_select <= count <= rule.max_select:
                continue
            if count < rule.min_select and record._is_religion_unmatched(rule):
                record.message_post(
                    body=_("No subject of the religion of the student in %s.")
                    % (rule.category_id.display_name,)
                )
                continue
            error_message = (
                _(
                    """
Document: School Enrollment
Context: Open enrollment
Database ID: %s
Problem: %s needs %s to %s subjects, %s chosen.
Solution: Correct the subject choices while the enrollment is draft
"""
                )
                % (
                    record.id,
                    rule.category_id.display_name,
                    rule.min_select,
                    rule.max_select,
                    count,
                )
            )
            raise UserError(error_message)

    def _is_religion_unmatched(self, rule):
        """Tell whether a religion rule has no subject for the student.

        :param rule: the choice rule.
        :return: True for a religion rule when the student has no religion
            or no offered subject has it.
        :rtype: bool
        """
        self.ensure_one()
        if rule.selection_basis != "religion":
            return False
        religion = self.student_id.religion_id
        offered = rule._get_lines().mapped("subject_id")
        return not religion or not offered.filtered(lambda r: r.religion_id == religion)

    def _sync_subject_score_sheet_line(self, subjects):
        """Bring the draft score sheets of the subjects in line.

        The draft sheets of the term and subjects that belong to the
        class of the enrollment or to a study group of its grade get the
        lines the enrollment should have, and lose the lines it should
        not have. Locked columns are not touched.

        :param subjects: subjects to check.
        :type subjects: recordset of ``school_subject``
        :return: nothing
        """
        self.ensure_one()
        sheet_model = self.env["school_score_sheet"].sudo()
        sheets = sheet_model.search(
            [
                ("state", "=", "draft"),
                ("academic_term_id", "=", self.academic_term_id.id),
                ("subject_id", "in", subjects.ids),
                "|",
                ("grade_class_id", "=", self.grade_class_id.id or 0),
                ("study_group_id.grade_id", "=", self.grade_id.id),
            ]
        )
        line_model = self.env["school_score_sheet_line"].sudo()
        values = []
        for sheet in sheets:
            members = self.sudo().search(
                sheet._get_enrollment_domain() + [("id", "=", self.id)]
            )
            lines = line_model.search(
                [("sheet_id", "=", sheet.id), ("enrollment_id", "=", self.id)]
            )
            locked = sheet.column_ids.filtered("is_locked").mapped("component_id")
            if not members:
                lines.filtered(lambda r: not r.is_locked).unlink()
                continue
            components = self.env["school_score_component"].search(
                sheet._get_component_domain(), order="sequence, id"
            )
            for component in components - locked - lines.mapped("component_id"):
                values.append(sheet._prepare_line_values(self, component))
        if values:
            line_model.create(values)

    def write(self, vals):
        """Refuse changes of the phase outside draft and open.

        :param dict vals: values to write.
        :return: True
        :rtype: bool
        :raises UserError: when ``phase`` or ``phase_note`` is written on
            an enrollment that is not draft or open.
        """
        if "phase" in vals or "phase_note" in vals:
            for record in self.filtered(lambda r: r.state not in ("draft", "open")):
                record._raise_phase_locked()
        return super().write(vals)

    def _raise_phase_locked(self):
        """Raise the error of a phase change in a locked state.

        :raises UserError: always.
        """
        self.ensure_one()
        error_message = (
            _(
                """
Document: School Enrollment
Context: Change phase
Database ID: %s
Problem: The phase can only be changed in draft or open state.
Solution: Restart the enrollment before changing the phase
"""
            )
            % (self.id,)
        )
        raise UserError(error_message)

    @ssi_decorator.post_open_action()
    def _50_create_report_card(self):
        """Create the draft report cards of the types set to auto-create.

        Post-open hook: does nothing without a homeroom. Every active
        report card type checked as auto-create, matching the school and
        grade of the enrollment (see
        ``_get_report_card_type_criteria``), and without a live
        report card for this enrollment, gets a draft report card with
        one line per subject and no score.

        :return: nothing
        """
        self.ensure_one()
        if not self.homeroom_id:
            return
        report_card_types = self.env["school_report_card_type"].search(
            self._get_report_card_type_criteria()
        )
        live_types = (
            self.env["school_report_card"]
            .search(
                [
                    ("enrollment_id", "=", self.id),
                    ("state", "!=", "cancel"),
                ]
            )
            .mapped("type_id")
        )
        for report_card_type in report_card_types - live_types:
            report_card = self.env["school_report_card"].create(
                {
                    "enrollment_id": self.id,
                    "type_id": report_card_type.id,
                }
            )
            report_card._generate_subject_lines()

    def _get_report_card_type_criteria(self):
        """Build the domain of the report card types to auto-create.

        Extension point: override to change which types match an
        enrollment. A type with no applicable school, or no applicable
        grade, matches every school, or every grade.

        :return: search domain on ``school_report_card_type``.
        :rtype: list
        """
        self.ensure_one()
        return [
            ("auto_create_on_enrollment_open", "=", True),
            "|",
            ("school_ids", "=", False),
            ("school_ids", "in", self.school_id.ids),
            "|",
            ("grade_ids", "=", False),
            ("grade_ids", "in", self.grade_id.ids),
        ]

    @ssi_decorator.post_cancel_action()
    def _50_cancel_draft_report_card(self):
        """Cancel the draft report cards of this enrollment.

        Post-cancel hook: report cards that are confirmed, done or
        already cancelled are left as they are.

        :return: nothing
        """
        self.ensure_one()
        report_cards = self.env["school_report_card"].search(
            [
                ("enrollment_id", "=", self.id),
                ("state", "=", "draft"),
            ]
        )
        report_cards.with_context(bypass_policy_check=True).action_cancel()

    @ssi_decorator.post_open_action()
    def _60_add_score_sheet_line(self):
        """Add the enrollment to the draft score sheets of its class.

        Post-open hook: does nothing without a grade class. For every
        draft score sheet of the academic term and grade class of the
        enrollment, a line is added for each active score component
        whose column is not locked and that has no line of this
        enrollment yet. Score sheets that are confirmed, done or
        cancelled are left as they are. The sheets are handled as the
        superuser, because the user who opens an enrollment may not
        write a score sheet.

        :return: nothing
        """
        self.ensure_one()
        if not self.grade_class_id:
            return
        sheets = (
            self.env["school_score_sheet"]
            .sudo()
            .search(
                [
                    ("state", "=", "draft"),
                    ("academic_term_id", "=", self.academic_term_id.id),
                    ("grade_class_id", "=", self.grade_class_id.id),
                ]
            )
        )
        line_model = self.env["school_score_sheet_line"].sudo()
        values = []
        for sheet in sheets:
            if not self.sudo().search_count(
                sheet._get_enrollment_domain() + [("id", "=", self.id)]
            ):
                continue
            locked = sheet.column_ids.filtered("is_locked").mapped("component_id")
            existing = line_model.search(
                [
                    ("sheet_id", "=", sheet.id),
                    ("enrollment_id", "=", self.id),
                ]
            ).mapped("component_id")
            components = self.env["school_score_component"].search(
                sheet._get_component_domain(), order="sequence, id"
            )
            for component in components - locked - existing:
                values.append(sheet._prepare_line_values(self, component))
        if values:
            line_model.create(values)

    @ssi_decorator.post_cancel_action()
    def _60_remove_score_sheet_line(self):
        """Remove the enrollment from the draft score sheets.

        Post-cancel hook: the lines of this enrollment are deleted from
        the draft score sheets, including the lines that hold a score,
        except the lines of a locked column. Score sheets that are
        confirmed, done or cancelled are left as they are. The lines
        are deleted as the superuser, because the user who cancels an
        enrollment may not write a score sheet.

        :return: nothing
        """
        self.ensure_one()
        lines = (
            self.env["school_score_sheet_line"]
            .sudo()
            .search(
                [
                    ("enrollment_id", "=", self.id),
                    ("sheet_id.state", "=", "draft"),
                    ("is_locked", "=", False),
                ]
            )
        )
        lines.unlink()
