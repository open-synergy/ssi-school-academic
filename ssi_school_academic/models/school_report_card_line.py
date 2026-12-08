# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.osv import expression


class SchoolReportCardLine(models.Model):
    """Represents one subject row of a report card.

    A line holds the final score of the student for one subject, the
    minimum score (KKM) of that subject on the grade of the report card
    and the predicate the final score earns. The final score is filled
    by the compute scores action of the report card from the locked
    score columns of the score sheets. A copy of the component scores
    is kept on the line when the scores are computed, so the printed
    report card does not change when a score sheet changes later. A
    line whose subject has no entered score at all is not scored: it
    has no final score and no predicate.
    """

    _name = "school_report_card_line"
    _description = "School Report Card Line"
    _order = "report_card_id, subject_id"

    report_card_id = fields.Many2one(
        string="# Report Card",
        comodel_name="school_report_card",
        required=True,
        ondelete="cascade",
        help="Report card this line belongs to.",
    )
    subject_id = fields.Many2one(
        string="Subject",
        comodel_name="school_subject",
        required=True,
        ondelete="restrict",
        help="Subject the final score is given for.",
    )
    subject_group = fields.Selection(
        string="Subject Group",
        related="subject_id.subject_group",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Group of the selected Subject on the report card.",
    )
    final_score = fields.Float(
        string="Final Score",
        readonly=True,
        help="Final score of the subject. It is filled by the Compute "
        "Scores button of the report card, not typed by hand.",
    )
    is_scored = fields.Boolean(
        string="Scored",
        readonly=True,
        default=False,
        help="Set by the Compute Scores button of the report card when "
        "the subject has at least one entered score, a typed zero "
        "included. A line that is not scored has no final score and no "
        "predicate.",
    )
    minimum_score = fields.Float(
        string="Minimum Score",
        compute="_compute_minimum_score",
        store=True,
        compute_sudo=True,
        help="Minimum score (KKM) of the subject on the grade of the "
        "report card. It is 0 when the subject has no minimum score "
        "for that grade.",
    )
    predicate_line_id = fields.Many2one(
        string="Predicate",
        comodel_name="school_score_predicate_line",
        compute="_compute_predicate_line_id",
        store=True,
        compute_sudo=True,
        readonly=False,
        help="Predicate the final score earns in the predicate table of "
        "the subject, or of the grade when the subject has none. It is "
        "empty when no table applies. On a direct input subject it is "
        "chosen by the subject teacher and kept when the scores are "
        "computed.",
    )
    is_direct_input = fields.Boolean(
        string="Direct Input",
        related="subject_id.direct_input",
        readonly=True,
        help="Ticked when the subject is entered directly on the report "
        "card: the predicate and the description are chosen by the "
        "subject teacher instead of computed from a score sheet.",
    )
    allowed_predicate_line_ids = fields.Many2many(
        string="Allowed Predicates",
        comodel_name="school_score_predicate_line",
        compute="_compute_allowed_predicate_line_ids",
        readonly=True,
        help="Predicates of the predicate table that applies to this "
        "line. They are the only predicates the teacher can choose.",
    )
    student_id = fields.Many2one(
        string="Student",
        comodel_name="school_student",
        related="report_card_id.student_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Student of the report card. It is stored because the "
        "subject teacher cannot read the report card header.",
    )
    homeroom_id = fields.Many2one(
        string="Homeroom",
        comodel_name="school_homeroom",
        related="report_card_id.homeroom_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Homeroom of the report card. It is stored because the "
        "subject teacher cannot read the report card header.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        related="report_card_id.academic_term_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Academic term of the report card. It is stored because "
        "the subject teacher cannot read the report card header.",
    )
    report_card_state = fields.Selection(
        string="Report Card Status",
        related="report_card_id.state",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Status of the report card. The subject teacher can only "
        "enter a direct input subject while it is draft.",
    )
    is_my_teaching = fields.Boolean(
        string="My Teaching",
        compute="_compute_is_my_teaching",
        search="_search_is_my_teaching",
        store=False,
        help="Ticked when the logged in user is the main teacher of the "
        "subject, homeroom and academic term of this line, through a "
        "teaching assignment that is open. A teacher enters only the "
        "direct input lines that are ticked.",
    )
    score_ids = fields.One2many(
        string="Component Scores",
        comodel_name="school_report_card_line_score",
        inverse_name="line_id",
        readonly=True,
        help="Copy of the score of each component, taken when the "
        "scores of the report card were computed. The print reads it, "
        "so it does not change when a score sheet changes later.",
    )
    learning_objective = fields.Text(
        string="Learning Objective Achievement",
        help="Sentences about the learning objectives of the student. "
        "It is filled from the learning objectives of the daily tests "
        "and assignments that were scored: the average score of each "
        "objective earns a predicate, and one sentence is written per "
        "predicate, from the highest. The predicates marked as needing "
        "improvement share one last sentence. The text can still be "
        "edited by hand. Computing the scores only fills an empty "
        "text; the Refill Learning Objective button overwrites it. A "
        "direct input subject is never filled by either: its text is "
        "proposed from the description template when the teacher "
        "chooses a predicate.",
    )

    photo_attachment_ids = fields.Many2many(
        string="Activity Photos",
        comodel_name="ir.attachment",
        relation="rel_school_report_card_line_2_attachment",
        column1="line_id",
        column2="attachment_id",
        help="Activity photos of this line. The caption of a photo is "
        "the description of its attachment. The number of photos is "
        "limited by the activity photo slots of the report card type.",
    )
    printable_photo_attachment_ids = fields.Many2many(
        string="Printable Activity Photos",
        comodel_name="ir.attachment",
        compute="_compute_printable_photo_attachment_ids",
        readonly=True,
        help="Activity photos that may be printed: all the photos of "
        "the line when the report card type has activity photo slots, "
        "none otherwise.",
    )

    @api.depends(
        "photo_attachment_ids",
        "report_card_id.photo_slot_count",
    )
    def _compute_printable_photo_attachment_ids(self):
        """Compute the activity photos that may be printed.

        Extension point: other modules filter the result further, for
        example by consent. The photos are printable only when the
        report card type has photo slots.
        """
        for record in self:
            result = self.env["ir.attachment"]
            if record.report_card_id.photo_slot_count > 0:
                result = record.photo_attachment_ids
            record.printable_photo_attachment_ids = result

    @api.constrains("photo_attachment_ids")
    def _check_photo_slot_count(self):
        """Reject more photos than the slots of the report card type.

        :raises ValidationError: when
            ``_check_photo_slot_count_condition`` returns False.
        """
        for record in self.sudo():
            if not record._check_photo_slot_count_condition():
                error_message = (
                    _(
                        """
Context: Save activity photos
Database ID: %s
Problem: The photos exceed the activity photo slots of the report card type.
Solution: Remove photos, or raise the activity photo slots of the type
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_photo_slot_count_condition(self):
        """Tell whether the photos fit in the slots of the type.

        Extension point: override to change the limit without touching
        the error message.

        :return: True when the number of photos is not above the
            activity photo slots of the report card type; never raises.
        """
        self.ensure_one()
        slots = self.report_card_id.photo_slot_count
        return len(self.photo_attachment_ids) <= slots

    def action_open_activity_photos(self):
        """Open the activity photos of this line in a dialog.

        :return: an ``ir.actions.act_window`` dict opening the form of
            this line, with its activity photos, in a dialog.
        """
        for record in self.sudo():
            result = record._open_activity_photos()
        return result

    def _open_activity_photos(self):
        """Build the window action of the activity photos form.

        :return: an ``ir.actions.act_window`` dict with ``target`` set
            to ``new`` that opens this line on the photos form view.
        """
        self.ensure_one()
        view = self.env.ref(
            "ssi_school_academic.school_report_card_line_photo_view_form"
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("Activity Photos"),
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "views": [(view.id, "form")],
            "target": "new",
        }

    @api.depends(
        "subject_id",
        "report_card_id.grade_id",
        "subject_id.minimum_score_ids.grade_id",
        "subject_id.minimum_score_ids.minimum_score",
    )
    def _compute_minimum_score(self):
        """Compute the minimum score of the subject on the grade.

        Looks for the minimum score line of the subject that belongs to
        the grade of the report card; 0 when there is none.
        """
        for record in self:
            result = 0.0
            grade = record.report_card_id.grade_id
            for line in record.subject_id.minimum_score_ids:
                if line.grade_id == grade:
                    result = line.minimum_score
            record.minimum_score = result

    def _get_predicate_table(self):
        """Return the predicate table that applies to this line.

        The table chosen on the subject wins; otherwise the active
        Grade table of the grade of the report card is used.

        :return: the predicate table, or an empty recordset when none
            applies.
        :rtype: recordset of ``school_score_predicate``
        """
        self.ensure_one()
        table = self.subject_id.sudo().predicate_id
        if not table:
            table = (
                self.env["school_score_predicate"]
                .sudo()
                ._get_predicate_for_grade(self.report_card_id.grade_id)
            )
        return table

    @api.depends(
        "final_score",
        "is_scored",
        "report_card_id.grade_id",
        "subject_id.predicate_id",
        "subject_id.direct_input",
    )
    def _compute_predicate_line_id(self):
        """Compute the predicate the final score earns.

        A direct input subject keeps the predicate chosen by the
        teacher. Otherwise it takes the predicate table of the line and
        asks it for the line of the final score; empty when no table
        applies or when the line is not scored.
        """
        for record in self:
            result = self.env["school_score_predicate_line"]
            if record.subject_id.direct_input:
                result = record.predicate_line_id
            else:
                table = record._get_predicate_table()
                if table and record.is_scored:
                    result = table.get_predicate_line(record.final_score)
            record.predicate_line_id = result

    @api.depends(
        "report_card_id.grade_id",
        "subject_id.predicate_id",
        "subject_id.predicate_id.line_ids",
    )
    def _compute_allowed_predicate_line_ids(self):
        """Compute the predicates the teacher can choose from.

        Takes the lines of the predicate table that applies to the line.
        """
        for record in self:
            table = record._get_predicate_table()
            record.allowed_predicate_line_ids = table.line_ids

    @api.model
    def _get_my_teaching_lines(self):
        """Return the teaching lines that give the user the direct input.

        A line counts when the user is the teacher of its assignment,
        the role is main and the assignment is open. A done assignment
        no longer counts, because assignments are set to done after the
        report cards are released.

        :return: a ``school_teaching_assignment_line`` recordset
        """
        return (
            self.env["school_teaching_assignment_line"]
            .sudo()
            .search(
                [
                    ("role", "=", "main"),
                    ("assignment_id.state", "=", "open"),
                    ("teacher_id.employee_id.user_id", "=", self.env.uid),
                ]
            )
        )

    @api.depends("subject_id", "homeroom_id", "academic_term_id")
    @api.depends_context("uid")
    def _compute_is_my_teaching(self):
        """Compute whether the logged in user teaches the line.

        The line is matched with the main lines of the user on subject,
        homeroom and academic term. The result depends on the logged in
        user, so the field is not stored. The scope of each record is
        read as superuser.
        """
        scopes = {
            (line.subject_id.id, line.homeroom_id.id, line.academic_term_id.id)
            for line in self._get_my_teaching_lines()
        }
        for record in self:
            scoped = record.sudo()
            result = (
                scoped.subject_id.id,
                scoped.homeroom_id.id,
                scoped.academic_term_id.id,
            ) in scopes
            record.is_my_teaching = result

    @api.model
    def _search_is_my_teaching(self, operator, value):
        """Search the lines the logged in user teaches.

        Used by the record rule and the menu domain of the subject
        teacher. Only ``=`` and ``!=`` with a boolean value are
        supported.

        :param operator: search operator on ``is_my_teaching``
        :param value: ``True`` or ``False``
        :return: domain on the subject, homeroom and term, or on ``id``
        :raises UserError: when the operator or the value is not
            supported.
        """
        if operator not in ("=", "!=") or not isinstance(value, bool):
            error_message = (
                _(
                    """
Context: Search report card line by my teaching
Database ID: -
Problem: The operator %s with the value %s is not supported on My Teaching.
Solution: Search with = or != and the value True or False
"""
                )
                % (operator, value)
            )
            raise UserError(error_message)
        positive = (operator == "=") == value
        scopes = {
            (line.subject_id.id, line.homeroom_id.id, line.academic_term_id.id)
            for line in self._get_my_teaching_lines()
        }
        domains = [
            [
                ("subject_id", "=", subject_id),
                ("homeroom_id", "=", homeroom_id),
                ("academic_term_id", "=", term_id),
            ]
            for subject_id, homeroom_id, term_id in sorted(scopes)
        ]
        if positive:
            result = expression.OR(domains) if domains else [("id", "=", 0)]
        else:
            matched = self.browse()
            if domains:
                matched = self.sudo().search(expression.OR(domains))
            result = [("id", "not in", matched.ids)]
        return result

    def _get_template_description(self):
        """Return the description template text of the chosen predicate.

        The literal ``{nickname}`` is replaced by the nickname of the
        student, or by the name of the student when there is no
        nickname.

        :return: the description, or an empty string when the subject
            has no template for the predicate.
        :rtype: str
        """
        self.ensure_one()
        scoped = self.sudo()
        template = scoped.subject_id.description_template_ids.filtered(
            lambda t: t.predicate_line_id == scoped.predicate_line_id
        )[:1]
        if not template:
            return ""
        student = scoped.student_id
        nickname = student.contact_id.nickname or student.name or ""
        return (template.description or "").replace("{nickname}", nickname)

    @api.onchange("predicate_line_id")
    def onchange_learning_objective(self):
        """Fill the description from the template of the predicate.

        Only a direct input subject with a template for the chosen
        predicate is filled; the text can still be edited by hand.
        """
        for record in self:
            if not record.is_direct_input:
                continue
            text = record._get_template_description()
            if text:
                record.learning_objective = text

    @api.constrains("report_card_id", "subject_id")
    def _check_unique_subject(self):
        """Check that a subject appears once per report card.

        :raises ValidationError: when another line of the same report
            card has the same subject.
        """
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("report_card_id", "=", record.report_card_id.id),
                ("subject_id", "=", record.subject_id.id),
            ]
            if self.search_count(domain):
                error_message = (
                    _(
                        """
Context: Save report card line
Database ID: %s
Problem: Each subject may only appear once per report card.
Solution: Remove the duplicate line
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _get_scored_line_domain(self):
        """Return the domain of the score sheet lines of this line.

        Only lines that were scored, in a locked column, on the score
        sheets that are not cancelled, for the same enrollment, subject
        and academic term as this line.

        :return: domain for ``school_score_sheet_line``
        :rtype: list
        """
        self.ensure_one()
        card = self.report_card_id
        return [
            ("is_locked", "=", True),
            ("sheet_id.state", "!=", "cancel"),
            ("sheet_id.subject_id", "=", self.subject_id.id),
            ("sheet_id.academic_term_id", "=", card.academic_term_id.id),
            ("enrollment_id", "=", card.enrollment_id.id),
            ("is_scored", "=", True),
        ]

    def _get_component_scores(self):
        """Collect the scores of the student for the subject.

        Reads the lines of the locked columns of the score sheets for
        the same enrollment, subject and academic term as this line.
        Only lines that were scored count, so a score of 0 is included
        and a line that was never filled is skipped. The compute scores
        action of the report card copies the result to ``score_ids``.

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
        return {line.component_id.id: line.score for line in lines}

    def _get_printed_component_scores(self):
        """Return the copied scores of the line, for the print.

        Reads ``score_ids``, the copy taken when the scores were
        computed, so a score sheet that changes or is cancelled later
        does not change the print.

        :return: score per component, ``{component_id: score}``.
        :rtype: dict
        """
        self.ensure_one()
        return {score.component_id.id: score.score for score in self.score_ids}

    def _prepare_score_commands(self, component_scores):
        """Build the commands that replace the copied scores.

        :param dict component_scores: ``{component_id: score}``
        :return: x2many commands for ``score_ids``: remove all, then
            one new record per component.
        :rtype: list
        """
        self.ensure_one()
        commands = [(5, 0, 0)]
        for component_id in sorted(component_scores):
            commands.append(
                (
                    0,
                    0,
                    {
                        "component_id": component_id,
                        "score": component_scores[component_id],
                    },
                )
            )
        return commands

    def _get_objective_scores(self):
        """Collect the score of the student for each learning objective.

        Reads the scored cells of the daily test and assignment columns
        that are locked, on the score sheets that are not cancelled. The
        score of an objective is the average of the scores of the cells
        whose column carries that objective. An objective without such a
        cell is not in the result.

        :return: average score per objective,
            ``{objective_record: score}``.
        :rtype: dict
        """
        self.ensure_one()
        sheet_lines = (
            self.env["school_score_sheet_line"]
            .sudo()
            .search(
                self._get_scored_line_domain()
                + [("component_id.category", "in", ["daily_test", "assignment"])]
            )
        )
        cell_scores = {}
        for sheet_line in sheet_lines:
            key = (sheet_line.sheet_id.id, sheet_line.component_id.id)
            cell_scores.setdefault(key, []).append(sheet_line.score)
        columns = (
            self.env["school_score_sheet_component"]
            .sudo()
            .search([("sheet_id", "in", sheet_lines.mapped("sheet_id").ids)])
        )
        objective_scores = {}
        for column in columns:
            scores = cell_scores.get((column.sheet_id.id, column.component_id.id))
            if not scores:
                continue
            for objective in column.objective_ids:
                objective_scores.setdefault(objective, []).extend(scores)
        return {
            objective: sum(scores) / len(scores)
            for objective, scores in objective_scores.items()
        }

    def _join_objective_descriptions(self, objectives):
        """Join the descriptions of learning objectives into one phrase.

        Each description is cut of the spaces at its edges and of one
        dot at its end. One description stays as it is, two are joined
        by "and", and three or more by commas with "and" before the
        last. The words follow the language of the user.

        :param objectives: objectives to describe, in the order to print.
        :type objectives: list of ``school_subject_outcome_objective``
            records
        :return: the phrase, or an empty string when nothing is left.
        :rtype: str
        """
        self.ensure_one()
        descriptions = []
        for objective in objectives:
            description = (objective.description or "").strip()
            if description.endswith("."):
                description = description[:-1].rstrip()
            if description:
                descriptions.append(description)
        if not descriptions:
            return ""
        if len(descriptions) == 1:
            return descriptions[0]
        if len(descriptions) == 2:
            return _("%(first)s and %(last)s") % {
                "first": descriptions[0],
                "last": descriptions[1],
            }
        return _("%(items)s, and %(last)s") % {
            "items": ", ".join(descriptions[:-1]),
            "last": descriptions[-1],
        }

    def _get_learning_objective_text(self):
        """Build the learning objective sentences from the scored cells.

        The score of each objective comes from
        ``_get_objective_scores`` and earns a predicate line of the
        active predicate table of the grade. The objectives are grouped
        by predicate line, from the highest minimum score. A group whose
        line is not marked as needing improvement gives one sentence;
        the groups that are marked give one last sentence together.
        An objective without a matching predicate line is left out. A
        subject without a scored objective gives an empty text.

        :return: the sentences separated by one space, or an empty
            string.
        :rtype: str
        """
        self.ensure_one()
        objective_scores = self._get_objective_scores()
        table = self._get_predicate_table()
        if not objective_scores or not table:
            return ""
        grouped = {}
        for objective in sorted(
            objective_scores, key=lambda record: (record.sequence, record.id)
        ):
            line = table.get_predicate_line(objective_scores[objective])
            if line:
                grouped.setdefault(line, []).append(objective)
        sentences = []
        improving = []
        for line in table.line_ids.sorted("min_score", reverse=True):
            objectives = grouped.get(line)
            if not objectives:
                continue
            if line.needs_improvement:
                improving.extend(objectives)
                continue
            predicate = (line.description or "").strip().lower() or line.name
            phrase = self._join_objective_descriptions(objectives)
            if phrase:
                sentences.append(
                    _("The student is already %(predicate)s in %(objectives)s.")
                    % {"predicate": predicate, "objectives": phrase}
                )
        improving.sort(key=lambda record: (record.sequence, record.id))
        phrase = self._join_objective_descriptions(improving)
        if phrase:
            sentences.append(
                _("The student still needs improvement in %(objectives)s.")
                % {"objectives": phrase}
            )
        return " ".join(sentences)

    def _refill_learning_objective(self, overwrite):
        """Fill the learning objective text of the lines.

        A direct input subject is always skipped: its text is the one
        the subject teacher entered.

        :param bool overwrite: when False a line that already has a text
            is left as it is; when True every line gets the built text,
            an empty one included.
        :return: nothing
        """
        for record in self:
            if record.subject_id.direct_input:
                continue
            if record.learning_objective and not overwrite:
                continue
            text = record._get_learning_objective_text()
            if text != (record.learning_objective or ""):
                record.write({"learning_objective": text or False})
