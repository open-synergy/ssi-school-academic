# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import re

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.osv import expression

from ..tools.display_name import join_name_parts, name_search_on_fields


class SchoolAssessmentJournalLine(models.Model):
    """Represents the line of one student on an assessment journal.

    A line records one observation of a student: its note type, an
    optional learning objective with indicator and achievement level,
    the anecdotal note and the photos with a caption. The lines can be
    loaded from the homeroom in one click. A line can only be changed
    while the journal is in draft. The line also lists the learning
    objectives and indicators whose keywords appear in its note, as a
    suggestion that never changes the choice of the teacher.
    """

    _name = "school_assessment_journal_line"
    _description = "School Assessment Journal Line"
    _order = "journal_id, student_id, id"

    journal_id = fields.Many2one(
        string="# Journal",
        comodel_name="school_assessment_journal",
        required=True,
        ondelete="cascade",
        help="Journal this line belongs to.",
    )
    enrollment_id = fields.Many2one(
        string="Enrollment",
        comodel_name="school_enrollment",
        required=True,
        ondelete="restrict",
        help="Enrollment of the student of this line. It belongs to "
        "the homeroom of the journal.",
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
    note_type = fields.Selection(
        string="Note Type",
        selection=[
            ("achievement", "Learning Objective Achievement"),
            ("character", "Character"),
            ("special", "Special Note"),
        ],
        default="achievement",
        required=True,
        help="Kind of observation: Learning Objective Achievement "
        "needs a learning objective when the journal is confirmed; "
        "Character and Special Note do not.",
    )
    objective_id = fields.Many2one(
        string="Learning Objective",
        comodel_name="school_subject_outcome_objective",
        ondelete="restrict",
        help="Learning objective (TP) the note is about. Optional; "
        "required on confirm for an achievement note.",
    )
    indicator_id = fields.Many2one(
        string="Indicator",
        comodel_name="school_subject_outcome_objective_indicator",
        ondelete="restrict",
        help="Achievement indicator (IKTP) of the selected Learning "
        "Objective. Optional.",
    )
    allowed_predicate_line_ids = fields.Many2many(
        string="Allowed Achievement Levels",
        comodel_name="school_score_predicate_line",
        compute="_compute_allowed_predicate_line_ids",
        store=False,
        compute_sudo=True,
        help="Achievement levels the teacher can choose for the line: "
        "the lines of the predicate table of the subject of the "
        "learning objective, or of the Grade table of the journal when "
        "the subject has none. Empty on a line without a learning "
        "objective.",
    )
    predicate_line_id = fields.Many2one(
        string="Achievement Level",
        comodel_name="school_score_predicate_line",
        domain="[('id', 'in', allowed_predicate_line_ids)]",
        ondelete="restrict",
        help="Achievement level, a line of the predicate table of the "
        "subject of the learning objective, like the Score Sheet and "
        "the report card. Only a line with a learning objective can "
        "have one. Optional.",
    )
    date = fields.Date(
        string="Date",
        required=True,
        help="Day the observation was made. A new line takes the start "
        "date of the journal.",
    )
    context = fields.Char(
        string="Context",
        help="Activity or situation in which the observation was made.",
    )
    note = fields.Text(
        string="Anecdotal Note",
        help="What the teacher observed of the student.",
    )
    photo_attachment_ids = fields.Many2many(
        string="Photos",
        comodel_name="ir.attachment",
        relation="rel_school_assessment_journal_line_2_attachment",
        column1="line_id",
        column2="attachment_id",
        help="Photos of the observation.",
    )
    photo_caption = fields.Char(
        string="Photo Caption",
        help="Caption of the photos of the line.",
    )
    objective_suggestion = fields.Text(
        string="Objective Suggestions",
        compute="_compute_objective_suggestion",
        store=False,
        compute_sudo=True,
        help="Learning objectives and indicators of the grade and "
        "academic term of the journal whose keywords appear in the "
        "note, the most matching first, each with the matching "
        "keywords. It is a suggestion only: the objective and the "
        "indicator are chosen by the teacher.",
    )

    @api.depends(
        "objective_id.subject_id.predicate_id.line_ids",
        "journal_id.grade_id",
    )
    def _compute_allowed_predicate_line_ids(self):
        """Compute the achievement levels the line can choose from.

        A line without a learning objective has none. Otherwise the
        table of the subject of the objective wins; the Grade table of
        the journal is the fallback, like the report card.
        """
        for record in self:
            result = self.env["school_score_predicate_line"]
            if record.objective_id:
                table = record.objective_id.subject_id.predicate_id
                if not table:
                    table = record.journal_id.predicate_id
                result = table.line_ids
            record.allowed_predicate_line_ids = result

    @api.depends("note", "journal_id.grade_id", "journal_id.academic_term_id")
    @api.depends_context("lang")
    def _compute_objective_suggestion(self):
        """Compute the suggestion of objectives from the note.

        A keyword matches when it appears in the note as a whole word
        or phrase, without regard to upper or lower case. The score of
        a candidate is the number of its distinct matching keywords;
        candidates without a match are dropped. They are sorted by
        score, then by the code of the objective and of the indicator.
        The choice of the teacher is never written. The connecting
        text of each line follows the language of the user.
        """
        for record in self:
            result = False
            note = (record.note or "").lower()
            if note:
                matches = []
                objectives, indicators = record._get_objective_suggestion_candidates()
                for objective in objectives:
                    found = record._match_keywords(objective.keywords, note)
                    if found:
                        matches.append(
                            (len(found), objective.code, "", objective, found)
                        )
                for indicator in indicators:
                    found = record._match_keywords(indicator.keywords, note)
                    if found:
                        matches.append(
                            (
                                len(found),
                                indicator.objective_id.code,
                                indicator.code,
                                indicator,
                                found,
                            )
                        )
                matches.sort(key=lambda m: (-m[0], m[1], m[2]))
                lines = []
                for _score, _tp_code, _iktp_code, candidate, found in matches:
                    code = candidate.code
                    if candidate._name == "school_subject_outcome_objective_indicator":
                        code = "%s / %s" % (candidate.objective_id.code, code)
                    lines.append(
                        _("%(code)s %(description)s \u2014 Match: %(keywords)s")
                        % {
                            "code": code,
                            "description": candidate.description,
                            "keywords": ", ".join(found),
                        }
                    )
                result = "\n".join(lines) or False
            record.objective_suggestion = result

    def _get_objective_suggestion_candidates(self):
        """Return the learning objectives and indicators to match.

        It is an extension point. The candidates are the objectives of
        the grade and academic term of the journal that have keywords,
        and the indicators of those objectives that have keywords.
        Odoo has no recordset of mixed models, so the two sets come
        as a pair.

        :return: the candidate objectives and the candidate indicators.
        :rtype: tuple of two recordsets
        """
        self.ensure_one()
        journal = self.journal_id
        objective_model = self.env["school_subject_outcome_objective"]
        indicator_model = self.env["school_subject_outcome_objective_indicator"]
        scope = objective_model.search(
            [
                ("grade_id", "=", journal.grade_id.id),
                ("academic_term_id", "=", journal.academic_term_id.id),
            ]
        )
        objectives = scope.filtered("keywords")
        indicators = indicator_model.search(
            [("objective_id", "in", scope.ids), ("keywords", "!=", False)]
        )
        return objectives, indicators

    @api.model
    def _match_keywords(self, keywords, note):
        """Find the keywords that appear in a note.

        :param str keywords: keywords separated by commas.
        :param str note: the note in lower case.
        :return: the distinct matching keywords in lower case, in the
            order they are listed.
        :rtype: list of str
        """
        result = []
        for keyword in (keywords or "").split(","):
            keyword = keyword.strip().lower()
            if (
                keyword
                and keyword not in result
                and re.search(r"\b%s\b" % re.escape(keyword), note)
            ):
                result.append(keyword)
        return result

    @api.model_create_multi
    def create(self, vals_list):
        """Create lines and refuse them on a journal not in draft.

        Fills the date of a line without one with the start date of
        its journal.

        :param list vals_list: values of the lines to create.
        :return: the new lines.
        :rtype: recordset of ``school_assessment_journal_line``
        :raises ValidationError: when a line is added to a journal that
            is not draft.
        """
        journal_model = self.env["school_assessment_journal"]
        ids = [v["journal_id"] for v in vals_list if v.get("journal_id")]
        for journal in journal_model.browse(ids).sudo():
            if journal.state != "draft":
                journal._raise_not_draft()
        for vals in vals_list:
            if not vals.get("date") and vals.get("journal_id"):
                journal = journal_model.browse(vals["journal_id"]).sudo()
                vals["date"] = journal.date_start or fields.Date.today()
        return super().create(vals_list)

    def write(self, vals):
        """Write the lines and refuse changes outside draft.

        :param dict vals: values to write.
        :return: True
        :rtype: bool
        :raises ValidationError: when a line of a journal that is not
            draft is written.
        """
        for journal in self.mapped("journal_id").sudo():
            if journal.state != "draft":
                journal._raise_not_draft()
        return super().write(vals)

    def unlink(self):
        """Delete the lines and refuse it outside draft.

        :return: True
        :rtype: bool
        :raises ValidationError: when a line of a journal that is not
            draft is deleted.
        """
        for journal in self.mapped("journal_id").sudo():
            if journal.state != "draft":
                journal._raise_not_draft()
        return super().unlink()

    @api.constrains("journal_id", "enrollment_id")
    def _check_enrollment_homeroom(self):
        """Check that the enrollment belongs to the journal homeroom.

        :raises ValidationError: when the enrollment is of another
            homeroom.
        """
        for record in self.sudo():
            if record.enrollment_id.homeroom_id != record.journal_id.homeroom_id:
                error_message = (
                    _(
                        """
Document: School Assessment Journal
Context: Save journal line
Database ID: %s
Problem: The enrollment is not of the homeroom of the journal.
Solution: Choose an enrollment of the homeroom of the journal
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("objective_id", "indicator_id")
    def _check_indicator_objective(self):
        """Check that the indicator belongs to the learning objective.

        :raises ValidationError: when an indicator is set that is not
            an indicator of the learning objective.
        """
        for record in self.sudo():
            if (
                record.indicator_id
                and record.indicator_id.objective_id != record.objective_id
            ):
                error_message = (
                    _(
                        """
Document: School Assessment Journal
Context: Save journal line
Database ID: %s
Problem: The indicator is not of the learning objective of the line.
Solution: Choose an indicator of the learning objective
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains("journal_id", "objective_id", "predicate_line_id")
    def _check_predicate_line(self):
        """Check that the achievement level is of the subject table.

        :raises ValidationError: when the achievement level is not a
            line of the predicate table of the subject of the learning
            objective.
        """
        for record in self.sudo():
            if (
                record.predicate_line_id
                and record.predicate_line_id not in record.allowed_predicate_line_ids
            ):
                error_message = (
                    _(
                        """
Document: School Assessment Journal
Context: Save journal line
Database ID: %s
Problem: The achievement level is not of the predicate table of the subject of
the learning objective.
Solution: Choose an achievement level of that table, or leave it empty on a line
without a learning objective
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def name_get(self):
        """Return the display name of each record.

        The name reads ``journal - student``; an empty part is
        left out. The names are read with ``sudo()`` because the record
        may be shown to a user who cannot read the related records; only
        text leaves this method.

        :return: list of ``(id, name)`` tuples
        :rtype: list
        """
        result = []
        for record in self.sudo():
            name = join_name_parts(
                record.journal_id.name or "/",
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
                "journal_id.name",
                "student_id.name",
            ],
            name,
            args,
            operator,
            limit,
            name_get_uid,
        )
