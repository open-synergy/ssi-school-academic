# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import importlib.util
import os
from datetime import date

from odoo_yaml_test import YamlTransactionCase

from odoo.modules.module import get_module_path
from odoo.tests import tagged

MODULE = "ssi_school_academic"
VERSION = "14.0.1.27.0"


@tagged("post_install", "-at_install")
class TestSchoolCurriculumMigration(YamlTransactionCase):
    """Cover the pre-migration script of version 14.0.1.27.0.

    The script gives the existing curriculum lines their yearly hours
    from the old weekly hours and clears the old categories. It is
    loaded from its file, which the YAML runner cannot do.
    """

    def setUp(self):
        """Create a curriculum with one line.

        :return: None
        """
        super().setUp()
        env = self.env
        count = env["school"].search_count([])
        grade_type = env["school_grade_type"].create(
            {"name": "SSCM Type", "code": "SSCMGT%d" % count}
        )
        school = env["school"].create(
            {
                "name": "SSCM School",
                "code": "SSCMSC%d" % count,
                "grade_type_id": grade_type.id,
            }
        )
        year = env["school_academic_year"].create(
            {
                "name": "SSCM Year",
                "code": "SSCMAY%d" % count,
                "date_start": date(2026, 7, 1),
                "date_end": date(2027, 6, 30),
            }
        )
        grade = env["school_grade"].create(
            {"name": "SSCM Grade", "code": "SSCMG%d" % count, "type_id": grade_type.id}
        )
        subject = env["school_subject"].create(
            {
                "name": "SSCM Subject",
                "code": "SSCMSU%d" % count,
                "subject_group": "general",
                "grade_ids": [(6, 0, [grade.id])],
            }
        )
        curriculum = env["school_curriculum"].create(
            {
                "title": "SSCM Curriculum",
                "grade_id": grade.id,
                "school_id": school.id,
                "academic_year_id": year.id,
                "effective_start": date(2026, 7, 1),
                "effective_end": date(2027, 6, 30),
                "user_id": env.ref("base.user_admin").id,
            }
        )
        self.line = env["school_curriculum_line"].create(
            {
                "curriculum_id": curriculum.id,
                "subject_id": subject.id,
                "grade_id": grade.id,
                "total_class": 2,
            }
        )

    def _load_script(self):
        """Load the pre-migration script of version 14.0.1.27.0.

        :return: the loaded module
        """
        path = os.path.join(
            get_module_path(MODULE), "migrations", VERSION, "pre-migrate.py"
        )
        spec = importlib.util.spec_from_file_location(
            "ssi_school_academic_curriculum_pre_migrate", path
        )
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        return script

    def _plant_old_columns(self):
        """Drop the yearly columns, add the old category and set the hours.

        :return: None
        """
        cr = self.env.cr
        self.env["school_curriculum_line"].flush()
        cr.execute(
            "ALTER TABLE school_curriculum_line "
            "DROP COLUMN intracurricular_yearly_hours, "
            "DROP COLUMN co_curricular_yearly_hours"
        )
        # The old selection column no longer exists on a new database.
        cr.execute(
            "ALTER TABLE school_curriculum_line "
            "ADD COLUMN IF NOT EXISTS category varchar"
        )
        cr.execute(
            "UPDATE school_curriculum_line "
            "SET weekly_hours = 4, category = 'general' WHERE id = %s",
            (self.line.id,),
        )

    def _read_line(self):
        """Read the migrated columns of the line with SQL.

        :return: the intracurricular and co-curricular yearly hours
            and the category
        :rtype: tuple
        """
        self.env.cr.execute(
            "SELECT intracurricular_yearly_hours, co_curricular_yearly_hours, "
            "category FROM school_curriculum_line WHERE id = %s",
            (self.line.id,),
        )
        return self.env.cr.fetchone()

    def test_old_lines_get_yearly_hours(self):
        """Turn the old weekly hours into yearly hours and drop category.

        Pure Python because of P10 and L-01: the script must be loaded
        from its file and the yearly columns dropped with SQL, which
        ``EVAL:`` cannot do. It runs twice to show the second run changes
        nothing.
        """
        script = self._load_script()
        self._plant_old_columns()
        script.migrate(self.env.cr, "14.0.1.26.1")
        self.assertEqual(self._read_line(), (144, 0, None))
        script.migrate(self.env.cr, "14.0.1.26.1")
        self.assertEqual(self._read_line(), (144, 0, None))
