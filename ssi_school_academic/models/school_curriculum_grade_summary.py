# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class SchoolCurriculumGradeSummary(models.Model):
    """Summarises the yearly hours of a curriculum per grade.

    A read-only SQL view with one row per curriculum and grade. The
    grades are those listed in the curriculum lines, in the lines of its
    curriculum standard and in its category rules. A curriculum with a
    grade only reads the standard lines of that grade. Both sides are
    ranges: the standard goes from the minimum to the maximum hours its
    lines and category rules allow, the curriculum from the fewest to
    the most hours its category rules let a student take. A category
    rule that does not count in the total is left out of both sides.
    The view is always computed from the current tables, so it follows
    the standard without any recomputation. It feeds the grade summary
    tab of the curriculum form.
    """

    _name = "school_curriculum_grade_summary"
    _description = "School Curriculum Grade Summary"
    _auto = False
    _order = "curriculum_id, grade_id"
    _rec_name = "grade_id"
    # Models the view reads from, flushed before the view is searched.
    _depends = {
        "school_curriculum": ["standard_id", "grade_id"],
        "school_curriculum_line": [
            "curriculum_id",
            "grade_id",
            "category_id",
            "intracurricular_yearly_hours",
            "co_curricular_yearly_hours",
            "intracurricular_weekly_hours",
            "minutes_per_hour",
        ],
        "school_curriculum_standard_line": [
            "standard_id",
            "grade_id",
            "category_id",
            "intracurricular_yearly_hours",
            "co_curricular_yearly_hours",
            "hours_limit_type",
        ],
        "school_curriculum_standard_effective_week": [
            "standard_id",
            "grade_id",
            "weekly_minutes_limit",
            "weekly_minutes_limit_type",
        ],
        "school_curriculum_category_rule": [
            "curriculum_id",
            "grade_id",
            "category_id",
            "rule_type",
            "min_select",
            "max_select",
            "counts_in_total",
        ],
        "school_curriculum_standard_category_rule": [
            "standard_id",
            "grade_id",
            "category_id",
            "intracurricular_yearly_hours_min",
            "intracurricular_yearly_hours_max",
            "co_curricular_yearly_hours_min",
            "co_curricular_yearly_hours_max",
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
    intracurricular_yearly_hours_min = fields.Integer(
        string="Intracurricular Yearly Hours Min",
        readonly=True,
        help="Fewest intracurricular yearly hours a student takes in the " "grade.",
    )
    intracurricular_yearly_hours = fields.Integer(
        string="Intracurricular Yearly Hours",
        readonly=True,
        help="Most intracurricular yearly hours a student takes in the grade. "
        "It is the total of the curriculum lines when no choice rule limits "
        "them.",
    )
    co_curricular_yearly_hours_min = fields.Integer(
        string="Co-Curricular Yearly Hours Min",
        readonly=True,
        help="Fewest co-curricular yearly hours a student takes in the " "grade.",
    )
    co_curricular_yearly_hours = fields.Integer(
        string="Co-Curricular Yearly Hours",
        readonly=True,
        help="Most co-curricular yearly hours a student takes in the grade. "
        "It is the total of the curriculum lines when no choice rule limits "
        "them.",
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
    intracurricular_hours_status = fields.Selection(
        string="Intracurricular Status",
        selection=[
            ("equal", "Equal"),
            ("lower", "Lower"),
            ("higher", "Higher"),
            ("within", "Within Limit"),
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
            ("within", "Within Limit"),
            ("not_in_standard", "Not in Standard"),
        ],
        readonly=True,
        help="Total co-curricular yearly hours compared with the "
        "standard. Empty when the curriculum has no standard.",
    )
    weekly_minutes = fields.Integer(
        string="Weekly Minutes",
        readonly=True,
        help="Intracurricular weekly hours times minutes per hour, added "
        "up over the curriculum lines of the grade.",
    )
    standard_weekly_minutes_limit = fields.Integer(
        string="Standard Weekly Minutes Limit",
        readonly=True,
        help="Weekly minutes limit of the standard for the grade. 0 means " "no limit.",
    )
    standard_weekly_minutes_limit_type = fields.Selection(
        string="Standard Weekly Minutes Limit Type",
        selection=[
            ("exact", "Exact"),
            ("max", "Maximum"),
            ("min", "Minimum"),
        ],
        readonly=True,
        help="How the weekly minutes limit of the standard is read.",
    )
    weekly_minutes_status = fields.Selection(
        string="Weekly Minutes Status",
        selection=[
            ("equal", "Equal"),
            ("lower", "Lower"),
            ("higher", "Higher"),
            ("within", "Within Limit"),
        ],
        readonly=True,
        help="Weekly minutes compared with the limit of the standard. Empty "
        "when the standard sets no limit for the grade.",
    )

    @property
    def _table_query(self):
        """Return the SQL query that backs this view model.

        :return: SQL string selecting one row per curriculum and grade
        """
        return "%s %s" % (self._select(), self._from())

    @api.model
    def _get_status_case(self, school, standard, prefix):
        """Return the SQL CASE that compares two ranges of hours.

        :param str school: SQL name of the columns of the curriculum
            range without the ``_min`` or ``_max`` suffix.
        :param str standard: SQL name of the columns of the standard
            range without the ``_min`` or ``_max`` suffix.
        :param str prefix: alias of the query that holds the columns.
        :return: SQL fragment giving ``equal``, ``within``, ``lower``,
            ``higher``, ``not_in_standard`` or NULL.
        :rtype: str
        """
        return """
            CASE
                WHEN c.standard_id IS NULL THEN NULL
                WHEN NOT {p}.std_present THEN 'not_in_standard'
                WHEN {p}.{school}_max < {p}.{standard}_min THEN 'lower'
                WHEN NOT {p}.std_unbounded
                    AND {p}.{standard}_min = {p}.{standard}_max
                    AND {p}.{school}_min = {p}.{standard}_max
                    AND {p}.{school}_max = {p}.{standard}_max
                    THEN 'equal'
                WHEN NOT {p}.std_unbounded
                    AND {p}.{school}_min > {p}.{standard}_max THEN 'higher'
                ELSE 'within'
            END
        """.format(
            school=school, standard=standard, p=prefix
        )

    @api.model
    def _get_category_contribution_query(self):
        """Return the query of the hours per grade and category.

        One row per curriculum, grade and category (the category is NULL
        for lines without one). It holds the range of the hours of the
        standard, the range of the curriculum, whether the standard
        prescribes anything, whether it has no upper bound and whether
        the row counts in the grade totals. A choice rule makes the
        range of the curriculum go from the smallest ``min_select`` to
        the biggest ``max_select`` lines; a combined rule and a choice
        rule with a standard rule take the standard range from the
        standard rule.

        :return: SQL query
        :rtype: str
        """
        return """
        WITH line AS (
            SELECT
                curriculum_id,
                grade_id,
                COALESCE(category_id, 0) AS category_key,
                intracurricular_yearly_hours AS intra,
                co_curricular_yearly_hours AS co,
                ROW_NUMBER() OVER (
                    PARTITION BY curriculum_id, grade_id,
                        COALESCE(category_id, 0)
                    ORDER BY intracurricular_yearly_hours, id
                ) AS intra_low,
                ROW_NUMBER() OVER (
                    PARTITION BY curriculum_id, grade_id,
                        COALESCE(category_id, 0)
                    ORDER BY intracurricular_yearly_hours DESC, id
                ) AS intra_high,
                ROW_NUMBER() OVER (
                    PARTITION BY curriculum_id, grade_id,
                        COALESCE(category_id, 0)
                    ORDER BY co_curricular_yearly_hours, id
                ) AS co_low,
                ROW_NUMBER() OVER (
                    PARTITION BY curriculum_id, grade_id,
                        COALESCE(category_id, 0)
                    ORDER BY co_curricular_yearly_hours DESC, id
                ) AS co_high
            FROM school_curriculum_line
        ),
        std_line AS (
            SELECT
                c.id AS curriculum_id,
                sl.grade_id AS grade_id,
                COALESCE(sl.category_id, 0) AS category_key,
                SUM(sl.intracurricular_yearly_hours) AS intra_max,
                SUM(CASE WHEN sl.hours_limit_type = 'max' THEN 0
                    ELSE sl.intracurricular_yearly_hours END) AS intra_min,
                SUM(sl.co_curricular_yearly_hours) AS co_max,
                SUM(CASE WHEN sl.hours_limit_type = 'max' THEN 0
                    ELSE sl.co_curricular_yearly_hours END) AS co_min,
                BOOL_OR(sl.hours_limit_type = 'min') AS unbounded
            FROM school_curriculum c
            JOIN school_curriculum_standard_line sl
                ON sl.standard_id = c.standard_id
                AND (c.grade_id IS NULL OR sl.grade_id = c.grade_id)
            GROUP BY c.id, sl.grade_id, COALESCE(sl.category_id, 0)
        ),
        rule AS (
            SELECT
                r.curriculum_id,
                r.grade_id,
                r.category_id AS category_key,
                r.rule_type,
                r.min_select,
                r.max_select,
                r.counts_in_total,
                sr.id AS standard_rule_row_id,
                sr.intracurricular_yearly_hours_min AS std_intra_min,
                sr.intracurricular_yearly_hours_max AS std_intra_max,
                sr.co_curricular_yearly_hours_min AS std_co_min,
                sr.co_curricular_yearly_hours_max AS std_co_max
            FROM school_curriculum_category_rule r
            JOIN school_curriculum c ON c.id = r.curriculum_id
            LEFT JOIN school_curriculum_standard_category_rule sr
                ON sr.standard_id = c.standard_id
                AND sr.grade_id = r.grade_id
                AND sr.category_id = r.category_id
        ),
        key AS (
            SELECT curriculum_id, grade_id, category_key FROM line
            UNION
            SELECT curriculum_id, grade_id, category_key FROM std_line
            UNION
            SELECT curriculum_id, grade_id, category_key FROM rule
        ),
        school_side AS (
            SELECT
                l.curriculum_id,
                l.grade_id,
                l.category_key,
                SUM(l.intra) AS intra_all,
                SUM(l.co) AS co_all,
                SUM(CASE WHEN l.intra_low <= COALESCE(r.min_select, 0)
                    THEN l.intra ELSE 0 END) AS intra_min,
                SUM(CASE WHEN l.intra_high <= COALESCE(r.max_select, 0)
                    THEN l.intra ELSE 0 END) AS intra_max,
                SUM(CASE WHEN l.co_low <= COALESCE(r.min_select, 0)
                    THEN l.co ELSE 0 END) AS co_min,
                SUM(CASE WHEN l.co_high <= COALESCE(r.max_select, 0)
                    THEN l.co ELSE 0 END) AS co_max
            FROM line l
            LEFT JOIN rule r
                ON r.curriculum_id = l.curriculum_id
                AND r.grade_id = l.grade_id
                AND r.category_key = l.category_key
            GROUP BY l.curriculum_id, l.grade_id, l.category_key
        )
        SELECT
            k.curriculum_id,
            k.grade_id,
            NULLIF(k.category_key, 0) AS category_id,
            CASE
                WHEN r.rule_type IN ('choice', 'combined')
                    AND r.standard_rule_row_id IS NOT NULL
                THEN COALESCE(r.std_intra_min, 0)
                ELSE COALESCE(s.intra_min, 0)
            END AS standard_intra_min,
            CASE
                WHEN r.rule_type IN ('choice', 'combined')
                    AND r.standard_rule_row_id IS NOT NULL
                THEN COALESCE(r.std_intra_max, 0)
                ELSE COALESCE(s.intra_max, 0)
            END AS standard_intra_max,
            CASE
                WHEN r.rule_type IN ('choice', 'combined')
                    AND r.standard_rule_row_id IS NOT NULL
                THEN COALESCE(r.std_co_min, 0)
                ELSE COALESCE(s.co_min, 0)
            END AS standard_co_min,
            CASE
                WHEN r.rule_type IN ('choice', 'combined')
                    AND r.standard_rule_row_id IS NOT NULL
                THEN COALESCE(r.std_co_max, 0)
                ELSE COALESCE(s.co_max, 0)
            END AS standard_co_max,
            CASE
                WHEN r.rule_type IN ('choice', 'combined')
                    AND r.standard_rule_row_id IS NOT NULL
                THEN FALSE
                ELSE COALESCE(s.unbounded, FALSE)
            END AS std_unbounded,
            (
                s.curriculum_id IS NOT NULL
                OR (
                    r.rule_type IN ('choice', 'combined')
                    AND r.standard_rule_row_id IS NOT NULL
                )
            ) AS std_present,
            COALESCE(
                CASE WHEN r.rule_type = 'choice' THEN l.intra_min
                    ELSE l.intra_all END, 0
            ) AS school_intra_min,
            COALESCE(
                CASE WHEN r.rule_type = 'choice' THEN l.intra_max
                    ELSE l.intra_all END, 0
            ) AS school_intra_max,
            COALESCE(
                CASE WHEN r.rule_type = 'choice' THEN l.co_min
                    ELSE l.co_all END, 0
            ) AS school_co_min,
            COALESCE(
                CASE WHEN r.rule_type = 'choice' THEN l.co_max
                    ELSE l.co_all END, 0
            ) AS school_co_max,
            COALESCE(r.counts_in_total, TRUE) AS counted
        FROM key k
        LEFT JOIN school_side l
            ON l.curriculum_id = k.curriculum_id
            AND l.grade_id = k.grade_id
            AND l.category_key = k.category_key
        LEFT JOIN std_line s
            ON s.curriculum_id = k.curriculum_id
            AND s.grade_id = k.grade_id
            AND s.category_key = k.category_key
        LEFT JOIN rule r
            ON r.curriculum_id = k.curriculum_id
            AND r.grade_id = k.grade_id
            AND r.category_key = k.category_key
        """

    @api.model
    def _select(self):
        """Return the SELECT clause of the summary view.

        :return: SQL fragment selecting the totals and the statuses
        """
        select_str = """
        SELECT
            ROW_NUMBER() OVER (ORDER BY t.curriculum_id, t.grade_id) AS id,
            t.curriculum_id AS curriculum_id,
            t.grade_id AS grade_id,
            t.school_intra_min AS intracurricular_yearly_hours_min,
            t.school_intra_max AS intracurricular_yearly_hours,
            t.school_co_min AS co_curricular_yearly_hours_min,
            t.school_co_max AS co_curricular_yearly_hours,
            t.standard_intra_min AS standard_intracurricular_yearly_hours_min,
            t.standard_intra_max AS standard_intracurricular_yearly_hours,
            t.standard_co_min AS standard_co_curricular_yearly_hours_min,
            t.standard_co_max AS standard_co_curricular_yearly_hours,
            %s AS intracurricular_hours_status,
            %s AS co_curricular_hours_status,
            COALESCE(m.weekly_minutes, 0) AS weekly_minutes,
            COALESCE(w.weekly_minutes_limit, 0)
                AS standard_weekly_minutes_limit,
            w.weekly_minutes_limit_type AS standard_weekly_minutes_limit_type,
            CASE
                WHEN COALESCE(w.weekly_minutes_limit, 0) = 0 THEN NULL
                WHEN w.weekly_minutes_limit_type = 'min' THEN
                    CASE WHEN COALESCE(m.weekly_minutes, 0)
                        >= w.weekly_minutes_limit
                    THEN 'within' ELSE 'lower' END
                WHEN w.weekly_minutes_limit_type = 'max'
                    AND COALESCE(m.weekly_minutes, 0) < w.weekly_minutes_limit
                    THEN 'within'
                WHEN COALESCE(m.weekly_minutes, 0) = w.weekly_minutes_limit
                    THEN 'equal'
                WHEN COALESCE(m.weekly_minutes, 0) < w.weekly_minutes_limit
                    THEN 'lower'
                ELSE 'higher'
            END AS weekly_minutes_status
        """ % (
            self._get_status_case("school_intra", "standard_intra", "t"),
            self._get_status_case("school_co", "standard_co", "t"),
        )
        return select_str

    @api.model
    def _from(self):
        """Return the FROM clause of the summary view.

        :return: SQL fragment adding up the hours per category and the
            weekly minutes per grade
        """
        total = "COALESCE(SUM(d.%s) FILTER (WHERE d.counted), 0) AS %s"
        columns = ", ".join(
            total % (name, name)
            for name in (
                "standard_intra_min",
                "standard_intra_max",
                "standard_co_min",
                "standard_co_max",
                "school_intra_min",
                "school_intra_max",
                "school_co_min",
                "school_co_max",
            )
        )
        from_str = """
        FROM (
            SELECT
                d.curriculum_id,
                d.grade_id,
                %s,
                BOOL_OR(d.std_present) AS std_present,
                COALESCE(
                    BOOL_OR(d.std_unbounded) FILTER (WHERE d.counted), FALSE
                ) AS std_unbounded
            FROM (%s) d
            GROUP BY d.curriculum_id, d.grade_id
        ) t
        JOIN school_curriculum c ON c.id = t.curriculum_id
        LEFT JOIN (
            SELECT
                curriculum_id,
                grade_id,
                SUM(
                    COALESCE(intracurricular_weekly_hours, 0)
                    * COALESCE(minutes_per_hour, 0)
                ) AS weekly_minutes
            FROM school_curriculum_line
            GROUP BY curriculum_id, grade_id
        ) m ON m.curriculum_id = t.curriculum_id AND m.grade_id = t.grade_id
        LEFT JOIN school_curriculum_standard_effective_week w
            ON w.standard_id = c.standard_id AND w.grade_id = t.grade_id
        """ % (
            columns,
            self._get_category_contribution_query(),
        )
        return from_str
