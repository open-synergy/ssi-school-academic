# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase
from openupgradelib import openupgrade

from odoo.exceptions import UserError
from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolCurriculumRestartGrade(YamlTransactionCase):
    """Cover the restart of a curriculum that has no grade.

    Such a curriculum comes from old data, which is planted with SQL.
    """

    def setUp(self):
        """Create a draft curriculum of one grade and its subjects.

        :return: None
        """
        super().setUp()
        env = self.env
        count = env["school"].search_count([])
        grade_type = env["school_grade_type"].create(
            {"name": "SCRG Type", "code": "SCRGGT%d" % count}
        )
        school = env["school"].create(
            {
                "name": "SCRG School",
                "code": "SCRGSC%d" % count,
                "grade_type_id": grade_type.id,
            }
        )
        year = env["school_academic_year"].create(
            {
                "name": "SCRG Year",
                "code": "SCRGAY%d" % count,
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        self.grades = env["school_grade"]
        for index in (1, 2):
            self.grades |= env["school_grade"].create(
                {
                    "name": "SCRG Grade %d" % index,
                    "code": "SCRGG%d_%d" % (count, index),
                    "type_id": grade_type.id,
                    "sequence": index,
                }
            )
        self.subjects = env["school_subject"]
        for index in (1, 2):
            self.subjects |= env["school_subject"].create(
                {
                    "name": "SCRG Subject %d" % index,
                    "code": "SCRGSU%d_%d" % (count, index),
                    "grade_ids": [(6, 0, self.grades.ids)],
                }
            )
        self.curriculum = env["school_curriculum"].create(
            {
                "title": "SCRG Curriculum",
                "school_id": school.id,
                "academic_year_id": year.id,
                "grade_id": self.grades[0].id,
                "effective_start": "2026-07-01",
                "effective_end": "2027-06-30",
            }
        )

    def _plant_without_grade(self, state):
        """Remove the grade and set the state of the curriculum.

        :param str state: state to plant
        :return: None
        """
        self.env["school_curriculum"].flush()
        openupgrade.logged_query(
            self.env.cr,
            "UPDATE school_curriculum SET grade_id = NULL, state = %s " "WHERE id = %s",
            (state, self.curriculum.id),
        )
        self.env.cache.invalidate()

    def test_restart_splits_lines_per_grade(self):
        """Give each grade its own curriculum and keep the line ids.

        Pure Python because of P10 and L-01: the old data is planted
        with SQL, which ``EVAL:`` cannot do.
        """
        lines = self.env["school_curriculum_line"]
        for subject in self.subjects:
            lines |= lines.create(
                {
                    "curriculum_id": self.curriculum.id,
                    "subject_id": subject.id,
                    "grade_id": self.grades[0].id,
                }
            )
        lines.flush()
        openupgrade.logged_query(
            self.env.cr,
            "UPDATE school_curriculum_line SET grade_id = %s WHERE id = %s",
            (self.grades[1].id, lines[1].id),
        )
        self._plant_without_grade("reject")
        self.curriculum.with_context(bypass_policy_check=True).action_restart()
        self.env.cache.invalidate()
        self.assertEqual(self.curriculum.state, "draft")
        self.assertEqual(self.curriculum.grade_id, self.grades[0])
        self.assertEqual(lines[0].curriculum_id, self.curriculum)
        copy = lines[1].curriculum_id
        self.assertNotEqual(copy, self.curriculum)
        self.assertEqual(copy.grade_id, self.grades[1])
        self.assertEqual(copy.state, "draft")
        self.assertEqual(copy.line_ids, lines[1])

    def test_restart_without_lines_is_refused(self):
        """Refuse the restart when there is no line to give a grade.

        Pure Python because of P10 and L-01: the old data is planted
        with SQL, which ``EVAL:`` cannot do.
        """
        self._plant_without_grade("cancel")
        curriculum = self.curriculum.with_context(bypass_policy_check=True)
        with self.assertRaisesRegex(UserError, "no lines to take it from"):
            curriculum.action_restart()
        self.env.cache.invalidate()
        self.assertEqual(self.curriculum.state, "cancel")
