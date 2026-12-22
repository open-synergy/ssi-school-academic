# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class SchoolSubject(models.Model):
    """
    Represents a subject taught at the school, e.g. Mathematics.
    It stores the subject group printed on the report card, the grades
    the subject applies to, and the minimum score (KKM) a student must
    reach on each of those grades to pass the subject.
    """

    _name = "school_subject"
    _inherit = ["mixin.master_data"]
    _description = "School Subject"

    religion_id = fields.Many2one(
        string="Religion",
        comodel_name="res_partner_religion",
        ondelete="restrict",
        help="Religion the subject is taught for. Used by religion based "
        "category rules.",
    )
    subject_group = fields.Selection(
        string="Subject Group",
        selection=[
            ("general", "General"),
            ("vocational", "Vocational"),
        ],
        default="general",
        required=True,
        help=(
            "Group the subject belongs to on the report card: "
            "General = general subject group, "
            "Vocational = vocational subject group."
        ),
    )
    # grade_ids must be declared before minimum_score_ids: relational
    # fields are created in declaration order, and a minimum score line
    # checks its grade against the applicable grades of the subject.
    grade_ids = fields.Many2many(
        string="Applicable Grades",
        comodel_name="school_grade",
        help=(
            "Grades this subject is taught on. A minimum score can only "
            "be set for one of these grades."
        ),
    )
    minimum_score_ids = fields.One2many(
        string="Minimum Scores",
        comodel_name="school_subject_minimum_score",
        inverse_name="subject_id",
        help=("Minimum score (KKM) of the subject, one line per applicable " "grade."),
    )

    direct_input = fields.Boolean(
        string="Direct Input",
        default=False,
        help=(
            "Tick it to let the subject teacher choose the predicate and "
            "write the description of each student directly on the "
            "student row of the score sheet, without score lines. The "
            "report card copies them when Compute Scores runs, and "
            "Refill Learning Objective keeps them."
        ),
    )
    predicate_id = fields.Many2one(
        string="Predicate Table",
        comodel_name="school_score_predicate",
        domain="[('usage', '=', 'special')]",
        ondelete="restrict",
        help=(
            "Special predicate table this subject uses on the report card "
            "instead of the table of the grade. Leave it empty to use the "
            "table of the grade."
        ),
    )
    description_template_ids = fields.One2many(
        string="Description Templates",
        comodel_name="school_report_card_description_template",
        inverse_name="subject_id",
        help=(
            "Description proposed on the report card line when the "
            "teacher chooses a predicate of a direct input subject."
        ),
    )

    allowed_description_predicate_line_ids = fields.Many2many(
        string="Allowed Description Predicates",
        comodel_name="school_score_predicate_line",
        compute="_compute_allowed_description_predicate_line_ids",
        compute_sudo=True,
        help=(
            "Predicates a description template of this subject can use. "
            "They are the lines of the predicate table of the subject; "
            "without one, the lines of the active Grade tables that "
            "include a grade of the subject."
        ),
    )

    @api.depends("predicate_id", "predicate_id.line_ids", "grade_ids")
    def _compute_allowed_description_predicate_line_ids(self):
        """Compute the predicates the description templates can use.

        Takes the lines of the predicate table of the subject. Without
        a table, takes the lines of every active Grade table that
        shares a grade with the subject, as a report card line does.
        """
        for record in self:
            if record.predicate_id:
                result = record.predicate_id.line_ids
            else:
                tables = self.env["school_score_predicate"].search(
                    [
                        ("active", "=", True),
                        ("usage", "=", "grade"),
                        ("grade_ids", "in", record.grade_ids.ids),
                    ]
                )
                result = tables.mapped("line_ids")
            record.allowed_description_predicate_line_ids = result

    @api.constrains("predicate_id", "grade_ids")
    def _check_description_template_predicate_table(self):
        """Reject a change that leaves a template on another table.

        Re-runs the predicate table check of every description
        template, so changing the predicate table or the grades of a
        subject that still has templates of the previous table is
        refused.

        :raises ValidationError: when a description template uses a
            predicate outside the predicate table of the subject.
        """
        for record in self.sudo():
            record.description_template_ids._check_template_predicate_table()

    @api.constrains("grade_ids")
    def _check_minimum_score_grade_ids(self):
        """Reject removing a grade that still has a minimum score.

        Re-runs the applicable grade check of every minimum score line,
        so a line left on a grade the subject no longer applies to is
        refused. The check runs after all values of the save are
        written, so removing a grade and its line together passes.

        :raises ValidationError: when a minimum score line is on a grade
            outside ``grade_ids``.
        """
        for record in self.sudo():
            record.minimum_score_ids._check_minimum_score_applicable_grade()
