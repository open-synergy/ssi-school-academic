# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models

from .school_curriculum_grade_summary import SchoolCurriculumGradeSummary


class SchoolCurriculumGradeCategorySummary(models.Model):
    """Summarises the yearly hours of a curriculum per grade and category.

    A read-only SQL view with one row per curriculum, grade and
    category, from the same query as the grade summary. Lines and
    standard lines without a category are grouped in the row with an
    empty category. It holds only the hours ranges; the status stays on
    the grade summary. It feeds the category summary tab of the
    curriculum form.
    """

    _name = "school_curriculum_grade_category_summary"
    _description = "School Curriculum Grade Category Summary"
    _auto = False
    _order = "curriculum_id, grade_id, category_sequence, category_id"
    _rec_name = "category_id"
    # Same models as the grade summary, and the sequence of the category.
    _depends = dict(
        SchoolCurriculumGradeSummary._depends,
        school_subject_category=["sequence"],
    )

    curriculum_id = fields.Many2one(
        string="Curriculum",
        comodel_name="school_curriculum",
        readonly=True,
        help="Curriculum the summary row belongs to.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        readonly=True,
        help="Grade the hours are summed for.",
    )
    category_id = fields.Many2one(
        string="Category",
        comodel_name="school_subject_category",
        readonly=True,
        help="Category the hours are summed for. Empty for the lines "
        "without a category.",
    )
    category_sequence = fields.Integer(
        string="Category Sequence",
        readonly=True,
        help="Sequence of the category, used to order the rows.",
    )
    standard_intracurricular_yearly_hours_min = fields.Integer(
        string="Standard Intracurricular Yearly Hours Min",
        readonly=True,
        help="Lower bound of the intracurricular yearly hours of the " "standard.",
    )
    standard_intracurricular_yearly_hours = fields.Integer(
        string="Standard Intracurricular Yearly Hours",
        readonly=True,
        help="Upper bound of the intracurricular yearly hours of the " "standard.",
    )
    standard_co_curricular_yearly_hours_min = fields.Integer(
        string="Standard Co-Curricular Yearly Hours Min",
        readonly=True,
        help="Lower bound of the co-curricular yearly hours of the standard.",
    )
    standard_co_curricular_yearly_hours = fields.Integer(
        string="Standard Co-Curricular Yearly Hours",
        readonly=True,
        help="Upper bound of the co-curricular yearly hours of the standard.",
    )
    intracurricular_yearly_hours_min = fields.Integer(
        string="Intracurricular Yearly Hours Min",
        readonly=True,
        help="Fewest intracurricular yearly hours a student takes.",
    )
    intracurricular_yearly_hours = fields.Integer(
        string="Intracurricular Yearly Hours",
        readonly=True,
        help="Most intracurricular yearly hours a student takes.",
    )
    co_curricular_yearly_hours_min = fields.Integer(
        string="Co-Curricular Yearly Hours Min",
        readonly=True,
        help="Fewest co-curricular yearly hours a student takes.",
    )
    co_curricular_yearly_hours = fields.Integer(
        string="Co-Curricular Yearly Hours",
        readonly=True,
        help="Most co-curricular yearly hours a student takes.",
    )

    @property
    def _table_query(self):
        """Return the SQL query that backs this view model.

        :return: SQL string selecting one row per curriculum, grade and
            category
        """
        contribution = self.env[
            "school_curriculum_grade_summary"
        ]._get_category_contribution_query()
        return """
        SELECT
            ROW_NUMBER() OVER (
                ORDER BY d.curriculum_id, d.grade_id, d.category_id
            ) AS id,
            d.curriculum_id AS curriculum_id,
            d.grade_id AS grade_id,
            d.category_id AS category_id,
            COALESCE(cat.sequence, 0) AS category_sequence,
            d.standard_intra_min AS standard_intracurricular_yearly_hours_min,
            d.standard_intra_max AS standard_intracurricular_yearly_hours,
            d.standard_co_min AS standard_co_curricular_yearly_hours_min,
            d.standard_co_max AS standard_co_curricular_yearly_hours,
            d.school_intra_min AS intracurricular_yearly_hours_min,
            d.school_intra_max AS intracurricular_yearly_hours,
            d.school_co_min AS co_curricular_yearly_hours_min,
            d.school_co_max AS co_curricular_yearly_hours
        FROM (%s) d
        LEFT JOIN school_subject_category cat ON cat.id = d.category_id
        """ % (
            contribution,
        )
