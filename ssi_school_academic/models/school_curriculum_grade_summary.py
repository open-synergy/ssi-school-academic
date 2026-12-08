# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class SchoolCurriculumGradeSummary(models.Model):
    """Summarises the yearly hours of a curriculum per grade.

    A read-only SQL view with one row per curriculum and grade. The
    grades are those listed in the curriculum lines and those listed in
    the lines of its curriculum standard. Each row holds the total
    intracurricular and co-curricular yearly hours of the curriculum
    and of the standard, and the status of each total against the
    standard. The view is always computed from the current tables, so
    it follows the standard without any recomputation. It feeds the
    grade summary tab of the curriculum form.
    """

    _name = "school_curriculum_grade_summary"
    _description = "School Curriculum Grade Summary"
    _auto = False
    _order = "curriculum_id, grade_id"
    _rec_name = "grade_id"
    # Models the view reads from, flushed before the view is searched.
    _depends = {
        "school_curriculum": ["standard_id"],
        "school_curriculum_line": [
            "curriculum_id",
            "grade_id",
            "intracurricular_yearly_hours",
            "co_curricular_yearly_hours",
        ],
        "school_curriculum_standard_line": [
            "standard_id",
            "grade_id",
            "intracurricular_yearly_hours",
            "co_curricular_yearly_hours",
        ],
    }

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
        help="Grade the totals are summed for.",
    )
    intracurricular_yearly_hours = fields.Integer(
        string="Intracurricular Yearly Hours",
        readonly=True,
        help="Total intracurricular yearly hours of the curriculum lines "
        "of the grade.",
    )
    co_curricular_yearly_hours = fields.Integer(
        string="Co-Curricular Yearly Hours",
        readonly=True,
        help="Total co-curricular yearly hours of the curriculum lines "
        "of the grade.",
    )
    standard_intracurricular_yearly_hours = fields.Integer(
        string="Standard Intracurricular Yearly Hours",
        readonly=True,
        help="Total intracurricular yearly hours of the standard lines "
        "of the grade.",
    )
    standard_co_curricular_yearly_hours = fields.Integer(
        string="Standard Co-Curricular Yearly Hours",
        readonly=True,
        help="Total co-curricular yearly hours of the standard lines " "of the grade.",
    )
    intracurricular_hours_status = fields.Selection(
        string="Intracurricular Status",
        selection=[
            ("equal", "Equal"),
            ("lower", "Lower"),
            ("higher", "Higher"),
            ("not_in_standard", "Not in Standard"),
        ],
        readonly=True,
        help="Total intracurricular yearly hours compared with the "
        "standard. Empty when the curriculum has no standard.",
    )
    co_curricular_hours_status = fields.Selection(
        string="Co-Curricular Status",
        selection=[
            ("equal", "Equal"),
            ("lower", "Lower"),
            ("higher", "Higher"),
            ("not_in_standard", "Not in Standard"),
        ],
        readonly=True,
        help="Total co-curricular yearly hours compared with the "
        "standard. Empty when the curriculum has no standard.",
    )

    @property
    def _table_query(self):
        """Return the SQL query that backs this view model.

        :return: SQL string selecting one row per curriculum and grade
        """
        return "%s %s" % (self._select(), self._from())

    @api.model
    def _select(self):
        """Return the SELECT clause of the summary view.

        :return: SQL fragment selecting the totals and the statuses
        """
        select_str = """
        SELECT
            ROW_NUMBER() OVER (ORDER BY c.id, g.grade_id) AS id,
            c.id AS curriculum_id,
            g.grade_id AS grade_id,
            COALESCE(l.intra, 0) AS intracurricular_yearly_hours,
            COALESCE(l.co, 0) AS co_curricular_yearly_hours,
            COALESCE(s.intra, 0) AS standard_intracurricular_yearly_hours,
            COALESCE(s.co, 0) AS standard_co_curricular_yearly_hours,
            CASE
                WHEN c.standard_id IS NULL THEN NULL
                WHEN s.grade_id IS NULL THEN 'not_in_standard'
                WHEN COALESCE(l.intra, 0) = s.intra THEN 'equal'
                WHEN COALESCE(l.intra, 0) < s.intra THEN 'lower'
                ELSE 'higher'
            END AS intracurricular_hours_status,
            CASE
                WHEN c.standard_id IS NULL THEN NULL
                WHEN s.grade_id IS NULL THEN 'not_in_standard'
                WHEN COALESCE(l.co, 0) = s.co THEN 'equal'
                WHEN COALESCE(l.co, 0) < s.co THEN 'lower'
                ELSE 'higher'
            END AS co_curricular_hours_status
        """
        return select_str

    @api.model
    def _from(self):
        """Return the FROM clause of the summary view.

        :return: SQL fragment joining the curriculum, its lines and the
            lines of its standard per grade
        """
        from_str = """
        FROM school_curriculum c
        JOIN (
            SELECT curriculum_id, grade_id
            FROM school_curriculum_line
            UNION
            SELECT c2.id AS curriculum_id, sl.grade_id AS grade_id
            FROM school_curriculum c2
            JOIN school_curriculum_standard_line sl
                ON sl.standard_id = c2.standard_id
        ) g ON g.curriculum_id = c.id
        LEFT JOIN (
            SELECT
                curriculum_id,
                grade_id,
                SUM(intracurricular_yearly_hours) AS intra,
                SUM(co_curricular_yearly_hours) AS co
            FROM school_curriculum_line
            GROUP BY curriculum_id, grade_id
        ) l ON l.curriculum_id = c.id AND l.grade_id = g.grade_id
        LEFT JOIN (
            SELECT
                standard_id,
                grade_id,
                SUM(intracurricular_yearly_hours) AS intra,
                SUM(co_curricular_yearly_hours) AS co
            FROM school_curriculum_standard_line
            GROUP BY standard_id, grade_id
        ) s ON s.standard_id = c.standard_id AND s.grade_id = g.grade_id
        """
        return from_str
