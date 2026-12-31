# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools import float_compare


class SchoolScorePredicate(models.Model):
    """
    Represents a score predicate table, e.g. A, B, C and D.
    It stores the grades the table applies to and the predicate lines,
    each with the minimum score that earns the predicate.
    """

    _name = "school_score_predicate"
    _inherit = ["mixin.master_data"]
    _description = "School Score Predicate"

    usage = fields.Selection(
        string="Usage",
        selection=[
            ("grade", "Grade"),
            ("special", "Special"),
        ],
        default="grade",
        required=True,
        help=(
            "How the predicate table is chosen: "
            "Grade = applies to the grades listed on the table, "
            "Special = chosen explicitly, e.g. per subject on the "
            "subject form, per co-curricular module or per "
            "extracurricular activity."
        ),
    )
    grade_ids = fields.Many2many(
        string="Applicable Grades",
        comodel_name="school_grade",
        relation="school_score_predicate_grade_rel",
        column1="predicate_id",
        column2="grade_id",
        help=(
            "Grades this predicate table applies to. A grade can belong "
            "to only one active predicate table. Required when the "
            "usage is Grade."
        ),
    )
    line_ids = fields.One2many(
        string="Predicate Lines",
        comodel_name="school_score_predicate_line",
        inverse_name="predicate_id",
        help="Predicate earned from a minimum score, one line per predicate.",
    )

    @api.constrains("usage", "grade_ids")
    def _check_grade_ids_required(self):
        """Reject a grade table that has no applicable grade.

        :raises ValidationError: when
            ``_check_grade_ids_required_condition`` returns False.
        """
        for record in self.sudo():
            if not record._check_grade_ids_required_condition():
                error_message = (
                    _(
                        """
Context: Validate score predicate
Database ID: %s
Problem: A predicate table with usage Grade needs at least one grade.
Solution: Add the applicable grades or change the usage to Special
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_grade_ids_required_condition(self):
        """Tell whether the table has the grades its usage requires.

        Extension point: override to relax the requirement without
        touching the error message.

        :return: False when the usage is Grade and no grade is set;
            True otherwise; never raises.
        """
        self.ensure_one()
        if self.usage != "grade":
            return True
        return bool(self.grade_ids)

    @api.constrains("usage", "grade_ids", "active")
    def _check_grade_single_active_table(self):
        """Reject a grade that belongs to two active predicate tables.

        :raises ValidationError: when
            ``_check_grade_single_active_table_condition`` returns
            False.
        """
        for record in self.sudo():
            if not record._check_grade_single_active_table_condition():
                error_message = (
                    _(
                        """
Context: Validate score predicate
Database ID: %s
Problem: A grade may only belong to one active predicate table.
Solution: Remove the grade from the other active predicate table or archive it
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_grade_single_active_table_condition(self):
        """Tell whether no other active table shares a grade with this.

        Extension point: override to allow overlapping grades without
        touching the error message.

        :return: True when the table is archived, is not a Grade table,
            or no other active Grade table uses any of its grades;
            never raises.
        """
        self.ensure_one()
        if not self.active or self.usage != "grade":
            return True
        criteria = [
            ("id", "!=", self.id),
            ("active", "=", True),
            ("usage", "=", "grade"),
            ("grade_ids", "in", self.grade_ids.ids),
        ]
        return self.search_count(criteria) == 0

    def get_predicate_line(self, score):
        """Return the predicate line that applies to a score.

        The line with the highest minimum score that is not above the
        score wins. Scores are compared to two decimals.

        :param float score: score to look up, from 0 to 100.
        :return: the matching predicate line, or an empty recordset
            when no line has a minimum score at or below the score.
        :rtype: recordset of ``school_score_predicate_line``
        """
        self.ensure_one()
        candidates = self.line_ids.filtered(
            lambda line: float_compare(line.min_score, score, precision_digits=2) <= 0
        )
        return candidates.sorted("min_score", reverse=True)[:1]

    @api.model
    def _get_predicate_for_grade(self, grade):
        """Return the active predicate table that applies to a grade.

        :param grade: grade to look up.
        :type grade: recordset of ``school_grade``
        :return: the active Grade predicate table that includes the
            grade, or an empty recordset when no active table does.
        :rtype: recordset of ``school_score_predicate``
        """
        return self.search(
            [
                ("active", "=", True),
                ("usage", "=", "grade"),
                ("grade_ids", "in", grade.ids),
            ],
            limit=1,
        )

    @api.constrains("active", "usage")
    def _check_special_table_not_used(self):
        """Refuse to archive a Special table that is still chosen.

        Archiving is refused instead of falling back to the grade table,
        so that stored predicates never change silently. Reactivation is
        not restricted.

        :raises ValidationError: when an active subject or co-curricular
            module uses the archived table.
        """
        for record in self.sudo():
            if record.usage != "special" or record.active:
                continue
            users = record._get_active_special_table_users()
            if users:
                error_message = (
                    _(
                        """
Context: Archive score predicate
Database ID: %s
Problem: The predicate table is still used by %s.
Solution: Remove the table from the subjects and co-curricular modules first
"""
                    )
                    % (record.id, users[0].display_name)
                )
                raise ValidationError(error_message)

    def _get_active_special_table_users(self):
        """Return the active records that choose this table.

        Extension point: override and add records to the ``super()``
        result for other models that choose a Special table. They are
        read with ``sudo()``.

        :return: list of single records, ``school_subject`` first
        :rtype: list
        """
        self.ensure_one()
        domain = [("predicate_id", "=", self.id), ("active", "=", True)]
        users = []
        for model_name in ("school_subject", "school_co_curricular"):
            users += list(self.env[model_name].sudo().search(domain))
        return users
