# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolTeacherWorkload(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the teacher workload, its terms and realization lines.

    The scenarios create documents, compute the realization from every
    source, run the workflow and check the rejected cases.
    """

    def test_workload(self):
        """Run the teacher workload scenarios."""
        self.run_yaml_scenario("test_school_teacher_workload.yaml")

    def test_display_name_and_search(self):
        """Check the names of term and line records and their search.

        Pure Python: P1, L-01, since the YAML actions discard the
        return values of ``name_get`` and ``name_search``.
        """
        env = self.env
        grade_type = env["school_grade_type"].create(
            {"name": "TW Name Type", "code": "TWNT"}
        )
        school = env["school"].create(
            {"name": "TW Name School", "code": "TWNS", "grade_type_id": grade_type.id}
        )
        year = env["school_academic_year"].create(
            {
                "name": "TW Name Year",
                "code": "TWNY",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        term = env["school_academic_term"].create(
            {
                "name": "TW Name Term",
                "code": "TWNTM",
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
            }
        )
        employee = env["hr.employee"].create({"name": "TW Name Employee"})
        teacher = env["school_teacher"].create(
            {"name": "TW Name Teacher", "code": "TWNTC", "employee_id": employee.id}
        )
        workload = env["school_teacher_workload"].create(
            {
                "teacher_id": teacher.id,
                "school_id": school.id,
                "academic_year_id": year.id,
            }
        )
        term_line = workload.term_ids
        line = env["school_teacher_workload_line"].create(
            {
                "term_id": term_line.id,
                "category": "homeroom",
                "count_type": "other_duty",
                "description": "TW Name Duty",
            }
        )

        self.assertIn(term.name, term_line.name_get()[0][1])
        self.assertIn("Homeroom Teacher", line.name_get()[0][1])
        found = env["school_teacher_workload_term"].name_search("TW Name Term")
        self.assertEqual([term_line.id], [item[0] for item in found])
        found = env["school_teacher_workload_line"].name_search("TW Name Duty")
        self.assertEqual([line.id], [item[0] for item in found])
        self.assertTrue(env["school_teacher_workload_term"].name_search(""))
        self.assertTrue(env["school_teacher_workload_line"].name_search(""))
