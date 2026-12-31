# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.osv import expression


class SchoolSubjectOutcomeObjective(models.Model):
    """Represents one learning objective (TP) of a learning outcome.

    A learning objective has a code and a description. The teacher
    links it to the daily tests and assignments of a score sheet, and
    the description is printed as the learning objective achievement of
    the report card. A teacher manages the objectives of the subject,
    grade and academic term of an own teaching assignment line only.
    An objective may belong to one sub subject of the subject.
    """

    _name = "school_subject_outcome_objective"
    _description = "School Subject Outcome Objective"
    _rec_name = "code"
    _order = "outcome_id, sequence, id"

    outcome_id = fields.Many2one(
        string="Learning Outcome",
        comodel_name="school_subject_outcome",
        required=True,
        ondelete="cascade",
        help="Learning outcome this objective belongs to.",
    )
    group_id = fields.Many2one(
        string="Sub-Element",
        comodel_name="school_subject_outcome_objective_group",
        ondelete="restrict",
        help="Sub-element that groups this objective. It must belong to "
        "the subject of the learning outcome, and to its grade when the "
        "sub-element lists grades.",
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Order of the objective. It sets the order of the "
        "descriptions on the report card.",
    )
    code = fields.Char(
        string="Code",
        required=True,
        help="Short code of the learning objective.",
    )
    description = fields.Text(
        string="Description",
        required=True,
        help="Description of the learning objective. The learning "
        "objective achievement of the report card names the objective "
        "with it, after the extra spaces and line breaks and one dot at "
        "the end are removed and the first letter is made lower case "
        "(except for an acronym, or the words Tuhan and Allah), so "
        "write it as a phrase that fits in a sentence.",
    )
    keywords = fields.Char(
        string="Keywords",
        help="Keywords separated by commas, matched without regard to "
        "upper or lower case. The assessment journal suggests this "
        "learning objective for a note that contains one of them.",
    )
    subject_id = fields.Many2one(
        string="Subject",
        comodel_name="school_subject",
        related="outcome_id.subject_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Subject of the selected Learning Outcome.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        related="outcome_id.grade_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Grade of the selected Learning Outcome.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        related="outcome_id.academic_term_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Academic term of the selected Learning Outcome.",
    )
    sub_subject_id = fields.Many2one(
        string="Sub Subject",
        comodel_name="school_sub_subject",
        ondelete="restrict",
        domain="[('subject_id', '=', subject_id)]",
        help="Part of the subject this learning objective belongs to. "
        "Leave empty when it is not tied to one part of the subject.",
    )
    indicator_ids = fields.One2many(
        string="Indicators",
        comodel_name="school_subject_outcome_objective_indicator",
        inverse_name="objective_id",
        help="Achievement indicators (IKTP) of this learning objective, "
        "in the order they are listed.",
    )
    score_sheet_component_ids = fields.Many2many(
        string="Score Sheet Components",
        comodel_name="school_score_sheet_component",
        relation="school_score_sheet_component_objective_rel",
        column1="objective_id",
        column2="sheet_component_id",
        readonly=True,
        help="Daily tests and assignments of the score sheets that "
        "measure this objective. They are chosen on the score sheet.",
    )
    is_my_teaching = fields.Boolean(
        string="My Teaching",
        compute="_compute_is_my_teaching",
        search="_search_is_my_teaching",
        store=False,
        help="Ticked when the logged in user is the main teacher of the "
        "subject, grade and academic term of this objective. The "
        "academic term must be on progress, and the teaching "
        "assignment must not be cancelled. A teacher manages only the "
        "objectives that are ticked.",
    )

    def name_get(self):
        """Return the display name with the subject and a description.

        The name reads ``[<subject>] <code> - <description>`` where the
        description has its spaces normalized and is cut at 40
        characters. The subject is read as superuser, because a teacher
        may not read the subjects.

        :return: list of ``(id, name)`` tuples
        :rtype: list
        """
        result = []
        for record in self:
            scoped = record.sudo()
            description = " ".join((scoped.description or "").split())
            if len(description) > 40:
                description = description[:40] + "\u2026"
            name = "[%s] %s \u2013 %s" % (
                scoped.subject_id.name or "",
                scoped.code or "",
                description,
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name="", args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search by the code or by the description of the objective.

        :param name: text typed in the dropdown
        :param args: extra domain
        :param operator: search operator on the text
        :param limit: maximum number of results
        :param name_get_uid: user the names are read with
        :return: ids of the matching objectives
        """
        if name:
            domain = expression.AND(
                [
                    args or [],
                    [
                        "|",
                        ("code", operator, name),
                        ("description", operator, name),
                    ],
                ]
            )
            return self._search(domain, limit=limit, access_rights_uid=name_get_uid)
        return super()._name_search(
            name=name,
            args=args,
            operator=operator,
            limit=limit,
            name_get_uid=name_get_uid,
        )

    @api.constrains("sub_subject_id", "outcome_id", "subject_id")
    def _check_sub_subject(self):
        """Check that the sub subject belongs to the subject.

        :raises ValidationError: when the sub subject belongs to another
            subject than the learning outcome.
        """
        for record in self.sudo().filtered("sub_subject_id"):
            if record.sub_subject_id.subject_id != record.subject_id:
                error_message = (
                    _(
                        """
Context: Save learning objective
Database ID: %s
Problem: The sub subject %s does not belong to the subject of the learning outcome.
Solution: Choose a sub subject of the subject of the learning outcome
"""
                    )
                    % (record.id, record.sub_subject_id.display_name)
                )
                raise ValidationError(error_message)

    @api.constrains("group_id", "subject_id", "grade_id", "outcome_id")
    def _check_group_scope(self):
        """Check that the sub-element fits the subject and the grade.

        :raises ValidationError: when the sub-element belongs to
            another subject, or lists grades that do not include the
            grade of the objective.
        """
        for record in self.sudo():
            group = record.group_id
            if not group:
                continue
            wrong_subject = group.subject_id != record.subject_id
            wrong_grade = bool(group.grade_ids) and (
                record.grade_id not in group.grade_ids
            )
            if wrong_subject or wrong_grade:
                error_message = (
                    _(
                        """
Context: Save learning objective
Database ID: %s
Problem: The sub-element %s does not fit the subject or the grade of the learning outcome.
Solution: Select a sub-element of the same subject, valid for the grade of the learning outcome
"""
                    )
                    % (record.id, group.display_name)
                )
                raise ValidationError(error_message)

    @api.constrains("outcome_id")
    def _check_score_sheet_component_scope(self):
        """Check the score sheet columns after the objective is moved.

        :raises ValidationError: when a column that measures the
            objective is outside its new subject, grade or term.
        """
        self.sudo().score_sheet_component_ids._check_objective_scope()

    def _check_unlink_score_sheet_component(self):
        """Refuse the deletion of an objective chosen on a score sheet.

        The columns are read with ``sudo()`` and every state of the
        score sheet counts.

        :raises UserError: when a score sheet column measures one of
            the objectives.
        """
        for record in self.sudo():
            columns = record.score_sheet_component_ids
            if columns:
                error_message = (
                    _(
                        """
Context: Delete learning objective
Database ID: %s
Problem: The objective is used by the score sheet columns %s.
Solution: Remove the objective from the score sheet columns first
"""
                    )
                    % (record.id, columns[0].display_name)
                )
                raise UserError(error_message)

    def unlink(self):
        """Delete the objectives after checking the score sheet columns.

        :return: ``True``
        :raises UserError: see ``_check_unlink_score_sheet_component``.
        """
        self._check_unlink_score_sheet_component()
        return super().unlink()

    @api.model
    def _get_my_teaching_lines(self):
        """Return the teaching lines that give the user the objectives.

        A line counts when the user is the teacher of its assignment,
        the role is main, the line is not ended, the assignment is not
        cancelled and the academic term is on progress.

        :return: a ``school_teaching_assignment_line`` recordset
        """
        return (
            self.env["school_teaching_assignment_line"]
            .sudo()
            .search(
                [
                    ("role", "=", "main"),
                    ("assignment_id.state", "!=", "cancel"),
                    ("ended", "=", False),
                    ("academic_term_id.state", "=", "open"),
                    ("teacher_id.employee_id.user_id", "=", self.env.uid),
                ]
            )
        )

    @api.model
    def _get_my_teaching_scopes(self):
        """Return the scopes of the main lines of the logged in user.

        :return: dict that maps ``(subject, grade, term)`` ids to the set
            of sub subject ids of the lines; ``False`` in the set stands
            for a line of the whole subject.
        :rtype: dict
        """
        scopes = {}
        for line in self._get_my_teaching_lines():
            key = (line.subject_id.id, line.grade_id.id, line.academic_term_id.id)
            scopes.setdefault(key, set()).add(line.sub_subject_id.id)
        return scopes

    @api.depends("subject_id", "grade_id", "academic_term_id", "sub_subject_id")
    @api.depends_context("uid")
    def _compute_is_my_teaching(self):
        """Compute whether the logged in user teaches the objective.

        A main line of a whole subject covers every objective of its
        subject, grade and academic term. A main line of a sub subject
        covers the objectives of that sub subject and the objectives
        without a sub subject. The scope of each record is read as
        superuser.
        """
        scopes = self._get_my_teaching_scopes()
        for record in self:
            scoped = record.sudo()
            key = (
                scoped.subject_id.id,
                scoped.grade_id.id,
                scoped.academic_term_id.id,
            )
            sub_ids = scopes.get(key, set())
            sub_id = scoped.sub_subject_id.id
            result = bool(sub_ids) and (
                not sub_id or False in sub_ids or sub_id in sub_ids
            )
            record.is_my_teaching = result

    @api.model
    def _search_is_my_teaching(self, operator, value):
        """Search the objectives the logged in user may manage.

        Used by the record rule of the teachers. The objectives are
        found from the main lines of the user, matched on subject,
        grade, academic term and sub subject. Only ``=`` and ``!=`` with
        a boolean value are supported.

        :param operator: search operator on ``is_my_teaching``
        :param value: ``True`` or ``False``
        :return: domain on the objective scope, or on ``id``
        :raises UserError: when the operator or the value is not
            supported.
        """
        if operator not in ("=", "!=") or not isinstance(value, bool):
            error_message = (
                _(
                    """
Context: Search objective by my teaching
Database ID: -
Problem: The operator %s with the value %s is not supported on My Teaching.
Solution: Search with = or != and the value True or False
"""
                )
                % (operator, value)
            )
            raise UserError(error_message)
        positive = (operator == "=") == value
        domains = []
        for key, sub_ids in sorted(self._get_my_teaching_scopes().items()):
            subject_id, grade_id, term_id = key
            domain = [
                ("subject_id", "=", subject_id),
                ("grade_id", "=", grade_id),
                ("academic_term_id", "=", term_id),
            ]
            if False not in sub_ids:
                domain = expression.AND(
                    [
                        domain,
                        [
                            "|",
                            ("sub_subject_id", "=", False),
                            ("sub_subject_id", "in", sorted(sub_ids)),
                        ],
                    ]
                )
            domains.append(domain)
        if positive:
            result = expression.OR(domains) if domains else [("id", "=", 0)]
        else:
            matched = self.browse()
            if domains:
                matched = self.sudo().search(expression.OR(domains))
            result = [("id", "not in", matched.ids)]
        return result

    def write(self, vals):
        """Write the objectives, then check the write access again.

        The record rule is checked before the write only, so moving an
        objective to a learning outcome of another scope would pass.
        The rule is checked once more after the write.

        :param vals: values to write
        :return: ``True``
        :raises AccessError: when the objective is out of the scope of
            the user after the write.
        """
        result = super().write(vals)
        self.invalidate_cache(["is_my_teaching"])
        self.check_access_rule("write")
        return result
