# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import importlib.util
import os
from datetime import date

from odoo_yaml_test import YamlTransactionCase
from openupgradelib import openupgrade

from odoo.modules.module import get_module_path
from odoo.tests import tagged

MODULE = "ssi_school_academic"
VERSION = "14.0.1.46.0"


@tagged("post_install", "-at_install")
class TestSchoolCurriculumGradeMigration(YamlTransactionCase):
    """Cover the post migration script of version 14.0.1.46.0.

    The script splits a draft curriculum of several grades and updates
    two shipped categories. It is loaded from its file and the old data
    is planted with SQL, which the YAML runner cannot do.
    """

    def setUp(self):
        """Create a draft curriculum with lines of three grades.

        :return: None
        """
        super().setUp()
        env = self.env
        count = env["school"].search_count([])
        grade_type = env["school_grade_type"].create(
            {"name": "SSCGM Type", "code": "SSCGMGT%d" % count}
        )
        school = env["school"].create(
            {
                "name": "SSCGM School",
                "code": "SSCGMSC%d" % count,
                "grade_type_id": grade_type.id,
            }
        )
        year = env["school_academic_year"].create(
            {
                "name": "SSCGM Year",
                "code": "SSCGMAY%d" % count,
                "date_start": date(2026, 7, 1),
                "date_end": date(2027, 6, 30),
            }
        )
        self.grades = env["school_grade"]
        for index in (1, 2, 3):
            self.grades |= env["school_grade"].create(
                {
                    "name": "SSCGM Grade %d" % index,
                    "code": "SSCGMG%d_%d" % (count, index),
                    "type_id": grade_type.id,
                    "sequence": index,
                }
            )
        self.curriculum = env["school_curriculum"].create(
            {
                "title": "SSCGM Curriculum",
                "school_id": school.id,
                "academic_year_id": year.id,
                "grade_id": self.grades[0].id,
                "effective_start": date(2026, 7, 1),
                "effective_end": date(2027, 6, 30),
                "user_id": env.ref("base.user_admin").id,
            }
        )
        self.lines = env["school_curriculum_line"]
        for index in range(3):
            subject = env["school_subject"].create(
                {
                    "name": "SSCGM Subject %d" % index,
                    "code": "SSCGMSU%d_%d" % (count, index),
                    "grade_ids": [(6, 0, self.grades.ids)],
                }
            )
            self.lines |= env["school_curriculum_line"].create(
                {
                    "curriculum_id": self.curriculum.id,
                    "subject_id": subject.id,
                    "grade_id": self.grades[0].id,
                }
            )

    def _load_script(self):
        """Load the post migration script of version 14.0.1.46.0.

        :return: the loaded module
        """
        path = os.path.join(
            get_module_path(MODULE), "migrations", VERSION, "post-migration.py"
        )
        spec = importlib.util.spec_from_file_location(
            "ssi_school_academic_curriculum_grade_post", path
        )
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        return script

    def _run(self):
        """Run the post migration script.

        :return: None
        """
        self._load_script().migrate(self.env.cr, "14.0.1.45.2")

    def test_draft_is_split_per_grade(self):
        """Give each grade its own draft and keep the line ids.

        Pure Python because of P10 and L-01: the script is loaded from
        its file and the grades planted with SQL, which ``EVAL:``
        cannot do. It runs twice to show the second run changes nothing.
        """
        self.env["school_curriculum_line"].flush()
        self.env["school_curriculum"].flush()
        for line, grade in zip(self.lines, self.grades):
            openupgrade.logged_query(
                self.env.cr,
                "UPDATE school_curriculum_line SET grade_id = %s WHERE id = %s",
                (grade.id, line.id),
            )
        openupgrade.logged_query(
            self.env.cr,
            "UPDATE school_curriculum SET grade_id = NULL WHERE id = %s",
            (self.curriculum.id,),
        )
        self.env.cache.invalidate()
        self._run()
        self._run()
        self.env.cache.invalidate()
        self.assertEqual(self.curriculum.grade_id, self.grades[0])
        headers = self.lines.mapped("curriculum_id")
        self.assertEqual(len(headers), 3)
        self.assertIn(self.curriculum, headers)
        for line, grade in zip(self.lines, self.grades):
            self.assertEqual(line.curriculum_id.grade_id, grade)
            self.assertEqual(line.grade_id, grade)

    def test_categories_get_choice_rule_type(self):
        """Set ``choice`` on two categories unless the user changed them.

        Pure Python because of P10 and L-01: the script is loaded from
        its file.
        """
        arts = self.env.ref("%s.school_subject_category_arts" % MODULE)
        elective = self.env.ref("%s.school_subject_category_elective" % MODULE)
        arts.write({"default_rule_type": "none"})
        elective.write({"default_rule_type": "combined"})
        self._run()
        self.assertEqual(arts.default_rule_type, "choice")
        self.assertEqual(elective.default_rule_type, "combined")
