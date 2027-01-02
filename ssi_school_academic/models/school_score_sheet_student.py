# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.osv import expression

from ..tools.display_name import join_name_parts, name_search_on_fields


class SchoolScoreSheetStudent(models.Model):
    """Represents the row of one student on a score sheet.

    A score sheet has one student row per enrollment of the class, for
    every subject. The row holds what is not a numeric score: the
    activity photos with a caption each, and, for a subject that is
    entered directly, the predicate and the description of the student.
    The photos are attachments bound to the row, so the teacher who owns
    the sheet can add them without reading other attachments. The
    description of a direct input row can be composed from the
    assessment journal of the student, and photos of the journal can be
    chosen without uploading them again. The Compute Scores action of
    the report card copies the row to the report card line of the
    student.
    """

    _name = "school_score_sheet_student"
    _description = "School Score Sheet Student"
    _order = "student_id, id"

    sheet_id = fields.Many2one(
        string="Score Sheet",
        comodel_name="school_score_sheet",
        required=True,
        ondelete="cascade",
        help="Score sheet this row belongs to.",
    )
    enrollment_id = fields.Many2one(
        string="Enrollment",
        comodel_name="school_enrollment",
        required=True,
        ondelete="restrict",
        help="Enrollment of the student of this row. A sheet has one "
        "row per enrollment.",
    )
    student_id = fields.Many2one(
        string="Student",
        comodel_name="school_student",
        related="enrollment_id.student_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Student of the selected Enrollment.",
    )
    is_direct_input = fields.Boolean(
        string="Direct Input",
        related="sheet_id.is_direct_input",
        readonly=True,
        help="Ticked when the subject of the sheet is entered directly: "
        "the predicate and the description are chosen here instead of "
        "computed from scores.",
    )
    allowed_predicate_line_ids = fields.Many2many(
        string="Allowed Predicates",
        comodel_name="school_score_predicate_line",
        compute="_compute_allowed_predicate_line_ids",
        compute_sudo=True,
        help="Predicates the teacher can choose: the predicates a "
        "description template of the subject can use.",
    )
    predicate_line_id = fields.Many2one(
        string="Predicate",
        comodel_name="school_score_predicate_line",
        domain="[('id', 'in', allowed_predicate_line_ids)]",
        ondelete="restrict",
        help="Predicate of the student, chosen by the teacher. It is "
        "only used by a subject that is entered directly, and it is "
        "copied to the report card when the scores are computed. "
        "Composing the narrative from the assessment journal replaces "
        "it with the most frequent achievement level of the latest "
        "journal line of each learning objective, unless the school "
        "uses the KPIL-style assessment.",
    )
    description = fields.Text(
        string="Description",
        help="Description of the student. Choosing a predicate proposes "
        "the text of the description template of the subject; the text "
        "can still be edited by hand. It is only used by a subject "
        "that is entered directly.",
    )
    photo_attachment_ids = fields.One2many(
        string="Activity Photos",
        comodel_name="ir.attachment",
        inverse_name="res_id",
        domain=[("res_model", "=", "school_score_sheet_student")],
        context={"default_res_model": "school_score_sheet_student"},
        help="Activity photos of the student. The caption of a photo "
        "is the description of its attachment. The number of photos "
        "is limited by the activity photo slots of the sheet.",
    )
    photo_count = fields.Integer(
        string="Photos",
        compute="_compute_photo_count",
        help="Number of activity photos of the row.",
    )
    journal_photo_attachment_ids = fields.Many2many(
        string="Journal Photos",
        comodel_name="ir.attachment",
        relation="rel_school_score_sheet_student_2_journal_att",
        column1="line_id",
        column2="attachment_id",
        help="Photos chosen from the assessment journal lines of this "
        "student, without uploading them again. They count in the "
        "activity photo slots with the uploaded photos and are copied "
        "to the report card with them.",
    )
    allowed_journal_photo_attachment_ids = fields.Many2many(
        string="Allowed Journal Photos",
        comodel_name="ir.attachment",
        compute="_compute_allowed_journal_photo_attachment_ids",
        compute_sudo=True,
        help="Photos of the assessment journal lines of this student "
        "that can be chosen as journal photos of the row.",
    )

    @api.depends("sheet_id.subject_id.allowed_description_predicate_line_ids")
    def _compute_allowed_predicate_line_ids(self):
        """Compute the predicates the teacher can choose from.

        Takes the predicates of the subject of the sheet, which are the
        lines of its predicate table, or of the active tables of its
        grades when it has none.
        """
        for record in self:
            subject = record.sheet_id.subject_id
            record.allowed_predicate_line_ids = (
                subject.allowed_description_predicate_line_ids
            )

    @api.depends("photo_attachment_ids")
    def _compute_photo_count(self):
        """Compute the number of activity photos of the row."""
        for record in self:
            record.photo_count = len(record.photo_attachment_ids)

    @api.depends(
        "student_id",
        "sheet_id.subject_id",
        "sheet_id.academic_term_id",
    )
    def _compute_allowed_journal_photo_attachment_ids(self):
        """Compute the journal photos the teacher can choose from.

        Takes the photos of the journal lines of the student for the
        subject and the term of the sheet; see
        ``_get_allowed_journal_photos``.
        """
        for record in self:
            record.allowed_journal_photo_attachment_ids = (
                record._get_allowed_journal_photos()
            )

    @api.constrains("sheet_id", "enrollment_id")
    def _check_unique_enrollment(self):
        """Check that an enrollment has one row per sheet.

        :raises ValidationError: when another row of the same sheet has
            the same enrollment.
        """
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("sheet_id", "=", record.sheet_id.id),
                ("enrollment_id", "=", record.enrollment_id.id),
            ]
            if self.search_count(domain):
                error_message = (
                    _(
                        """
Context: Save score sheet student
Database ID: %s
Problem: An enrollment may only appear once per score sheet.
Solution: Remove the duplicate student row
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("journal_photo_attachment_ids")
    def _check_journal_photo_allowed(self):
        """Reject a journal photo that is not of this student.

        :raises ValidationError: when a chosen journal photo is not
            one of the photos returned by ``_get_allowed_journal_photos``.
        """
        for record in self.sudo():
            chosen = record.journal_photo_attachment_ids
            if chosen - record._get_allowed_journal_photos():
                error_message = (
                    _(
                        """
Context: Save journal photos
Database ID: %s
Problem: The journal photo is not allowed for this line
Solution: Choose photos of the journal lines of the student of this row
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("photo_attachment_ids", "journal_photo_attachment_ids")
    def _check_photo_slot_count(self):
        """Reject more photos than the activity photo slots of the sheet.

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
Problem: The photos exceed the activity photo slots of the report card types.
Solution: Remove photos, or raise the activity photo slots of the type
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_photo_slot_count_condition(self):
        """Tell whether the photos fit in the slots of the sheet.

        Extension point: override to change the limit without touching
        the error message.

        The uploaded photos and the chosen journal photos are counted
        together against the slots of the sheet.

        :return: True when the number of photos is not above the
            activity photo slots of the sheet; never raises.
        :rtype: bool
        """
        self.ensure_one()
        photos = self.photo_attachment_ids | self.journal_photo_attachment_ids
        return len(photos) <= self.sheet_id.photo_slot_count

    def _get_journal_base_domain(self):
        """Return the domain of the journal lines of this row.

        Takes the lines of the student of the row whose learning
        objective belongs to the subject and to the academic term of the
        sheet, on a journal that is not cancelled. On a sheet of a sub
        subject, only the lines whose learning objective belongs to that
        sub subject are kept. Extension point for the lines that are used
        as a source.

        :return: a search domain for ``school_assessment_journal_line``
        :rtype: list
        """
        self.ensure_one()
        sheet = self.sheet_id
        domain = [
            ("student_id", "=", self.student_id.id),
            ("objective_id.subject_id", "=", sheet.subject_id.id),
            ("objective_id.academic_term_id", "=", sheet.academic_term_id.id),
            ("journal_id.state", "!=", "cancel"),
        ]
        if sheet.sub_subject_id:
            domain.append(("objective_id.sub_subject_id", "=", sheet.sub_subject_id.id))
        return domain

    def _get_journal_line_domain(self):
        """Return the domain of the journal lines that make the narrative.

        The lines of ``_get_journal_base_domain`` that are a learning
        objective achievement and have an achievement level. With the
        KPIL style of the school, the achievement level is not needed.

        :return: a search domain for ``school_assessment_journal_line``
        :rtype: list
        """
        self.ensure_one()
        domain = self._get_journal_base_domain() + [
            ("note_type", "=", "achievement"),
        ]
        if not self._is_journal_kpil_style():
            domain.append(("predicate_line_id", "!=", False))
        return domain

    def _is_journal_kpil_style(self):
        """Tell whether the school of the row uses the KPIL style.

        :return: True when the school of the enrollment has the
            KPIL-Style Assessment option on.
        :rtype: bool
        """
        self.ensure_one()
        return self.sudo().enrollment_id.school_id.kpil_assessment_ok

    def _get_journal_photo_line_domain(self):
        """Return the domain of the journal lines whose photos are offered.

        The lines of ``_get_journal_base_domain`` that have a photo,
        whatever their note type. Extension point, for example to filter
        the photos by consent.

        :return: a search domain for ``school_assessment_journal_line``
        :rtype: list
        """
        self.ensure_one()
        return self._get_journal_base_domain() + [
            ("photo_attachment_ids", "!=", False),
        ]

    def _get_journal_lines(self):
        """Return the journal lines that make the narrative of the row.

        Read as superuser: the record rule of the journal limits a
        subject teacher to the journals of the own homeroom.

        :return: the lines found by ``_get_journal_line_domain``
        :rtype: recordset of ``school_assessment_journal_line``
        """
        self.ensure_one()
        return (
            self.env["school_assessment_journal_line"]
            .sudo()
            .search(self._get_journal_line_domain())
        )

    def _get_allowed_journal_photos(self):
        """Return the journal photos that can be chosen for this row.

        Read as superuser, for the same reason as ``_get_journal_lines``.

        :return: the photos of the lines found by
            ``_get_journal_photo_line_domain``
        :rtype: recordset of ``ir.attachment``
        """
        self.ensure_one()
        lines = (
            self.env["school_assessment_journal_line"]
            .sudo()
            .search(self._get_journal_photo_line_domain())
        )
        return lines.mapped("photo_attachment_ids")

    def _get_journal_learning_objective_text(self):
        """Build the learning objective sentences from the journal lines.

        A unit is a pair of learning objective and indicator; only the
        latest line of a unit is used, the one with the highest date
        and then id. The description of a unit is the one of its
        indicator, or of its learning objective when the indicator has
        none. The units are grouped by achievement level, from the
        highest minimum score. A group that is not marked as needing
        improvement gives one sentence; the marked groups give one last
        sentence together. The student is named by the nickname, or by
        the name when there is no nickname.

        :return: the sentences separated by one space, or an empty
            string when no unit has a description.
        :rtype: str
        """
        self.ensure_one()
        scoped = self.sudo()
        latest = {}
        for line in scoped._get_journal_lines().sorted(lambda r: (r.date, r.id)):
            latest[(line.objective_id.id, line.indicator_id.id)] = line
        grouped = {}
        for line in latest.values():
            grouped.setdefault(line.predicate_line_id, []).append(line)
        student = scoped.student_id
        name = student.contact_id.nickname or student.name
        join = self.env["school_report_card_line"]._join_objective_descriptions
        sentences = []
        improving = []
        for level in sorted(grouped, key=lambda r: (-r.min_score, r.id)):
            lines = grouped[level]
            if level.needs_improvement:
                improving.extend(lines)
                continue
            predicate = (level.description or "").strip().lower() or level.name
            phrase = join(scoped._get_journal_unit_records(lines))
            if phrase:
                sentences.append(
                    _("%(name)s is already %(predicate)s in %(indicators)s.")
                    % {"name": name, "predicate": predicate, "indicators": phrase}
                )
        phrase = join(scoped._get_journal_unit_records(improving))
        if phrase:
            sentences.append(
                _("%(name)s still needs improvement in %(indicators)s.")
                % {"name": name, "indicators": phrase}
            )
        return " ".join(sentences)

    def _get_journal_unit_records(self, lines):
        """Return the records that describe the units of journal lines.

        :param lines: journal lines, one per unit
        :type lines: list of ``school_assessment_journal_line``
        :return: per line the indicator when it has a description,
            otherwise the learning objective, ordered by the sequence
            and id of the objective and then the id of the indicator
        :rtype: list
        """
        ordered = sorted(
            lines,
            key=lambda r: (
                r.objective_id.sequence,
                r.objective_id.id,
                r.indicator_id.id,
            ),
        )
        return [
            line.indicator_id if line.indicator_id.description else line.objective_id
            for line in ordered
        ]

    def _get_journal_trend_text(self):
        """Build the narrative of the KPIL style from the journal lines.

        A unit is a pair of learning objective and indicator; the number
        of lines of a unit earns its trend label through the thresholds
        of the school. A unit without a label is left out. There is one
        paragraph per learning outcome, ordered by code and id, that
        names the units from consistent down to starting to show. The
        student is named by the nickname, or by the name when there is
        no nickname.

        :return: the paragraphs separated by one empty line, or an empty
            string when no unit has a label and a description.
        :rtype: str
        """
        self.ensure_one()
        scoped = self.sudo()
        units = {}
        for line in scoped._get_journal_lines().sorted(lambda r: (r.date, r.id)):
            key = (line.objective_id.id, line.indicator_id.id)
            units.setdefault(key, []).append(line)
        school = scoped.enrollment_id.school_id
        outcomes = {}
        for lines in units.values():
            trend = school._get_assessment_trend(len(lines))
            if trend:
                outcome = lines[-1].objective_id.outcome_id
                labels = outcomes.setdefault(outcome, {})
                labels.setdefault(trend, []).append(lines[-1])
        student = scoped.student_id
        name = student.contact_id.nickname or student.name
        paragraphs = []
        for outcome in sorted(outcomes, key=lambda r: (r.code or "", r.id)):
            phrases = scoped._get_journal_trend_phrases(outcomes[outcome])
            if phrases:
                paragraphs.append(
                    _("%(name)s is already %(phrases)s.")
                    % {"name": name, "phrases": phrases}
                )
        return "\n\n".join(paragraphs)

    def _get_journal_trend_phrases(self, labels):
        """Join the units of one learning outcome by trend label.

        :param dict labels: per ``trend`` key, the journal lines that
            stand for the units with that label, one line per unit
        :return: the phrases from consistent down to starting to show,
            joined by commas and "and"; empty when no unit has a
            description.
        :rtype: str
        """
        self.ensure_one()
        join = self.env["school_report_card_line"]._join_objective_descriptions
        templates = [
            ("consistent", _("consistent in %s")),
            ("developing", _("developing in %s")),
            ("emerging", _("starting to show in %s")),
        ]
        phrases = []
        for trend, template in templates:
            units = join(self._get_journal_unit_records(labels.get(trend, [])))
            if units:
                phrases.append(template % units)
        if len(phrases) < 2:
            return "".join(phrases)
        if len(phrases) == 2:
            return _("%(first)s and %(last)s") % {
                "first": phrases[0],
                "last": phrases[1],
            }
        return _("%(items)s, and %(last)s") % {
            "items": ", ".join(phrases[:-1]),
            "last": phrases[-1],
        }

    def action_compose_journal_narrative(self):
        """Compose the description of the row from the assessment journal.

        The description is replaced by the sentences built from the
        journal lines of the student for the subject and the term of the
        sheet. A row without such a line keeps its description. The
        text can still be edited by hand. With the KPIL style of the
        school, the text is one paragraph per learning outcome and the
        predicate is left as it is.

        :return: nothing
        """
        for record in self.sudo():
            record._compose_journal_narrative()

    def _compose_journal_narrative(self):
        """Write the narrative built from the journal in the description.

        :raises UserError: when the sheet is not draft or the subject
            of the sheet is not entered directly.
        :return: nothing
        """
        self.ensure_one()
        sheet = self.sheet_id
        if sheet.state != "draft" or not sheet.is_direct_input:
            error_message = (
                _(
                    """
Document Type: %s
Context: Compose narrative from journal
Database ID: %s
Problem: The narrative can only be composed on a draft score sheet of a direct input subject
Solution: Restart the document, or use a score sheet of a direct input subject
"""
                )
                % (sheet._description, sheet.id)
            )
            raise UserError(error_message)
        if not self._get_journal_lines():
            return
        if self._is_journal_kpil_style():
            text = self._get_journal_trend_text()
            if text:
                self.description = text
        else:
            self.description = self._get_journal_learning_objective_text()
            predicate = self._get_journal_predicate_line()
            if predicate and predicate in self.allowed_predicate_line_ids:
                self.predicate_line_id = predicate

    def _get_journal_predicate_line(self):
        """Return the predicate that the journal gives to the row.

        Per learning objective only the latest journal line counts (the
        greatest ``(date, id)``; the indicator is ignored). The result
        is the predicate that most of these lines have. On a tie the
        predicate with the lowest minimum score wins, then the lowest
        id.

        :return: a ``school_score_predicate_line`` record, or an empty
            recordset when the journal has no line with a predicate.
        """
        self.ensure_one()
        latest = {}
        lines = self.sudo()._get_journal_lines()
        for line in lines.sorted(lambda r: (r.date, r.id)):
            latest[line.objective_id.id] = line
        counts = {}
        for line in latest.values():
            level = line.predicate_line_id
            if level:
                counts[level] = counts.get(level, 0) + 1
        if not counts:
            return self.env["school_score_predicate_line"]
        best = max(counts.values())
        tied = [level for level, count in counts.items() if count == best]
        return sorted(tied, key=lambda r: (r.min_score, r.id))[0]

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
        template = scoped.sheet_id.subject_id.description_template_ids.filtered(
            lambda t: t.predicate_line_id == scoped.predicate_line_id
        )[:1]
        if not template:
            return ""
        student = scoped.student_id
        nickname = student.contact_id.nickname or student.name or ""
        return (template.description or "").replace("{nickname}", nickname)

    @api.onchange("predicate_line_id")
    def onchange_description(self):
        """Fill the description from the template of the predicate.

        Only a subject that has a template for the chosen predicate is
        filled; the text can still be edited by hand.
        """
        for record in self:
            text = record._get_template_description()
            if text:
                record.description = text

    def name_get(self):
        """Return the display name of each record.

        The name reads ``score sheet - student``; an empty part is
        left out. The names are read with ``sudo()`` because the record
        may be shown to a user who cannot read the related records; only
        text leaves this method.

        :return: list of ``(id, name)`` tuples
        :rtype: list
        """
        result = []
        for record in self.sudo():
            name = join_name_parts(
                record.sheet_id.name or "/",
                record.student_id.name,
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search the records by the text of the fields that name them.

        A negative operator or an empty text falls back to the standard
        search.

        :param str name: text typed by the user
        :param list args: extra domain
        :param str operator: comparison operator
        :param int limit: maximum number of results
        :param int name_get_uid: user used to check the access rights
        :return: ids of the matching records
        """
        if not name or operator in expression.NEGATIVE_TERM_OPERATORS:
            return super()._name_search(
                name,
                args=args,
                operator=operator,
                limit=limit,
                name_get_uid=name_get_uid,
            )
        return name_search_on_fields(
            self,
            [
                "sheet_id.name",
                "student_id.name",
            ],
            name,
            args,
            operator,
            limit,
            name_get_uid,
        )
