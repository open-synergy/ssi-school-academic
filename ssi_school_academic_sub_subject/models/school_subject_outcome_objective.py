# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.osv import expression


class SchoolSubjectOutcomeObjective(models.Model):
    # Learning objectives (TP) per sub subject.
    _name = "school_subject_outcome_objective"
    _inherit = ["school_subject_outcome_objective"]

    sub_subject_id = fields.Many2one(
        string="Sub Subject",
        comodel_name="school_sub_subject",
        ondelete="restrict",
        domain="[('subject_id', '=', subject_id)]",
        help="Part of the subject this learning objective belongs to. "
        "Leave empty when it is not tied to one part of the subject.",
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

    # Overrides the parent without super(): the scope of the parent has
    # no sub subject. Without any sub subject the result is the same as
    # the parent.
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

    # Overrides the parent without super(), for the same reason as the
    # compute method above.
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
