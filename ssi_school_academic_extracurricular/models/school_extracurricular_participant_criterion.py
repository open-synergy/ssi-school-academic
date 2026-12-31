# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.osv import expression


class SchoolExtracurricularParticipantCriterion(models.Model):
    """Letter grade of one sub-criterion of a participant.

    Detail of ``school_extracurricular_participant``. The coach adds
    one line per sub-criterion to grade, choosing the letter grade from
    the table of the activity.
    """

    _name = "school_extracurricular_participant_criterion"
    _description = "Extracurricular Participant Criterion"
    _order = "participant_id, id"

    participant_id = fields.Many2one(
        string="# Participant",
        comodel_name="school_extracurricular_participant",
        required=True,
        ondelete="cascade",
        help="Participation this grade belongs to.",
    )
    criterion_id = fields.Many2one(
        string="Sub-Criterion",
        comodel_name="school_extracurricular_criterion",
        required=True,
        ondelete="restrict",
        help="Sub-criterion that is graded. Only the sub-criteria of "
        "the activity of the participant are offered.",
    )
    predicate_line_id = fields.Many2one(
        string="Letter Grade",
        comodel_name="school_score_predicate_line",
        required=True,
        ondelete="restrict",
        help="Letter grade of the participant for this sub-criterion. "
        "Only the lines of the letter grade table of the activity "
        "are accepted.",
    )

    def name_get(self):
        """Return the participant and the sub-criterion as display name.

        The model has no ``name`` field, so the name is made of the
        number of the participation and the name of the sub-criterion,
        for example ``XCP/2026/000001 - Speaking``. An empty part is
        left out together with its separator.

        The names are read with ``sudo()`` because the user may not
        read the participation itself. Only the name string leaves this
        method; no elevated recordset is returned.

        :return: list of ``(id, display name)`` pairs
        :rtype: list
        """
        result = []
        for record in self.sudo():
            parts = (record.participant_id.name, record.criterion_id.name)
            result.append((record.id, " - ".join(part for part in parts if part)))
        return result

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search by participation number or sub-criterion name.

        An empty text or a negative operator is left to the parent.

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
        domain = [
            "|",
            ("participant_id.name", operator, name),
            ("criterion_id.name", operator, name),
        ]
        return self._search(
            expression.AND([domain, args or []]),
            limit=limit,
            access_rights_uid=name_get_uid,
        )

    @api.constrains("participant_id", "criterion_id")
    def _check_criterion_of_activity(self):
        """Reject a sub-criterion of another activity.

        :raises ValidationError: when
            ``_check_criterion_of_activity_condition`` returns False.
        """
        for record in self.sudo():
            if not record._check_criterion_of_activity_condition():
                error_message = (
                    _(
                        """
Context: Validate participant criterion
Database ID: %s
Problem: The sub-criterion does not belong to the extracurricular
activity of the participant.
Solution: Choose a sub-criterion of the activity of the participant
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_criterion_of_activity_condition(self):
        """Tell whether the sub-criterion is one of the activity.

        Extension point: override to relax the rule without touching
        the error message.

        :return: True when the sub-criterion belongs to the activity of
            the participant; never raises.
        """
        self.ensure_one()
        return (
            self.criterion_id.extracurricular_id
            == self.participant_id.extracurricular_id
        )

    @api.constrains("participant_id", "criterion_id")
    def _check_criterion_unique(self):
        """Reject a sub-criterion graded twice for one participant.

        :raises ValidationError: when
            ``_check_criterion_unique_condition`` returns False.
        """
        for record in self.sudo():
            if not record._check_criterion_unique_condition():
                error_message = (
                    _(
                        """
Context: Validate participant criterion
Database ID: %s
Problem: A sub-criterion can be graded only once for a participant.
Solution: Remove the line that grades the same sub-criterion again
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_criterion_unique_condition(self):
        """Tell whether no other line grades the same sub-criterion.

        Extension point: override to allow repeated sub-criteria
        without touching the error message.

        :return: True when no other line of the participant has the
            same sub-criterion; never raises.
        """
        self.ensure_one()
        duplicate = self.search_count(
            [
                ("id", "!=", self.id),
                ("participant_id", "=", self.participant_id.id),
                ("criterion_id", "=", self.criterion_id.id),
            ]
        )
        return not duplicate

    @api.constrains("participant_id", "predicate_line_id")
    def _check_predicate_line_of_table(self):
        """Reject a letter grade of another table.

        :raises ValidationError: when
            ``_check_predicate_line_of_table_condition`` returns False.
        """
        for record in self.sudo():
            if not record._check_predicate_line_of_table_condition():
                error_message = (
                    _(
                        """
Context: Validate participant criterion
Database ID: %s
Problem: The letter grade is not a line of the letter grade table of
the activity.
Solution: Choose a letter grade of the table of the activity
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_predicate_line_of_table_condition(self):
        """Tell whether the letter grade is a line of the table.

        Extension point: override to relax the rule without touching
        the error message.

        :return: True when the letter grade belongs to the table of
            the activity of the participant; never raises.
        """
        self.ensure_one()
        table = self.participant_id.extracurricular_id.predicate_id
        return self.predicate_line_id.predicate_id == table
