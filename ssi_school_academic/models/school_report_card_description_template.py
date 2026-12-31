# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.osv import expression

from ..tools.display_name import join_name_parts, name_search_on_fields


class SchoolReportCardDescriptionTemplate(models.Model):
    """
    Detail line of ``school_subject``.
    One line stores the description proposed on the report card line
    when the teacher chooses one predicate for a direct input subject.
    The literal ``{nickname}`` in the description is replaced by the
    nickname of the student.
    """

    _name = "school_report_card_description_template"
    _description = "School Report Card Description Template"
    _order = "subject_id, id"

    subject_id = fields.Many2one(
        string="# Subject",
        comodel_name="school_subject",
        required=True,
        ondelete="cascade",
        help="Subject this description template belongs to.",
    )
    predicate_line_id = fields.Many2one(
        string="Predicate",
        comodel_name="school_score_predicate_line",
        required=True,
        ondelete="restrict",
        help="Predicate that proposes this description.",
    )
    description = fields.Text(
        string="Description",
        required=True,
        help=(
            "Description proposed for the predicate. Write {nickname} "
            "where the nickname of the student must appear."
        ),
    )

    @api.constrains("subject_id", "predicate_line_id")
    def _check_template_unique_predicate(self):
        """Reject a second template of the same predicate in a subject.

        :raises ValidationError: when
            ``_check_template_unique_predicate_condition`` returns
            False.
        """
        for record in self.sudo():
            if not record._check_template_unique_predicate_condition():
                error_message = (
                    _(
                        """
Context: Validate description template
Database ID: %s
Problem: Each predicate may only have one description template per subject.
Solution: Remove or merge the description templates of the same predicate
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_template_unique_predicate_condition(self):
        """Tell whether the predicate is used once in the subject.

        Extension point: override to relax the rule without touching
        the error message.

        :return: True when no other template of the subject uses the
            same predicate; never raises.
        """
        self.ensure_one()
        criteria = [
            ("subject_id", "=", self.subject_id.id),
            ("predicate_line_id", "=", self.predicate_line_id.id),
            ("id", "!=", self.id),
        ]
        return self.search_count(criteria) == 0

    @api.constrains("subject_id", "predicate_line_id")
    def _check_template_predicate_table(self):
        """Reject a predicate outside the predicate table of the subject.

        :raises ValidationError: when
            ``_check_template_predicate_table_condition`` returns
            False.
        """
        for record in self.sudo():
            if not record._check_template_predicate_table_condition():
                error_message = (
                    _(
                        """
Context: Validate description template
Database ID: %s
Problem: The predicate does not belong to the predicate table of the subject
Solution: Remove the description templates of the previous predicate table first
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_template_predicate_table_condition(self):
        """Tell whether the predicate belongs to the table of the subject.

        Extension point: override to relax the rule without touching
        the error message.

        :return: True when the predicate is among the allowed
            description predicates of the subject; never raises.
        """
        self.ensure_one()
        allowed = self.subject_id.allowed_description_predicate_line_ids
        return self.predicate_line_id in allowed

    def name_get(self):
        """Return the display name of each record.

        The name reads ``subject - predicate line``; an empty part is
        left out. The names are read with ``sudo()`` because the record
        may be shown to a user who cannot read the related records; only
        text leaves this method.

        :return: list of ``(id, name)`` tuples
        :rtype: list
        """
        result = []
        for record in self.sudo():
            name = join_name_parts(
                record.subject_id.name,
                record.predicate_line_id.name,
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
                "subject_id.name",
                "predicate_line_id.name",
            ],
            name,
            args,
            operator,
            limit,
            name_get_uid,
        )
