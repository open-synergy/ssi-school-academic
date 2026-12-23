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
VERSION = "14.0.1.34.0"
LINE_TABLE = "school_curriculum_line"
STANDARD_LINE_TABLE = "school_curriculum_standard_line"
# Old selection key of each line, in the order the lines are created.
OLD_KEYS = ["arts", "mandatory_service", None, "unknown"]


@tagged("post_install", "-at_install")
class TestSchoolSubjectCategoryMigration(YamlTransactionCase):
    """Cover the migration scripts of version 14.0.1.34.0.

    The pre script copies the old ``category`` column to a legacy
    column and the post script points ``category_id`` to the master
    record of the same key. Both are loaded from their files, which
    the YAML runner cannot do.
    """

    def setUp(self):
        """Create four curriculum lines and four standard lines.

        :return: None
        """
        super().setUp()
        env = self.env
        count = env["school"].search_count([])
        grade_type = env["school_grade_type"].create(
            {"name": "SSCAT Type", "code": "SSCATGT%d" % count}
        )
        school = env["school"].create(
            {
                "name": "SSCAT School",
                "code": "SSCATSC%d" % count,
                "grade_type_id": grade_type.id,
            }
        )
        year = env["school_academic_year"].create(
            {
                "name": "SSCAT Year",
                "code": "SSCATAY%d" % count,
                "date_start": date(2026, 7, 1),
                "date_end": date(2027, 6, 30),
            }
        )
        grade = env["school_grade"].create(
            {
                "name": "SSCAT Grade",
                "code": "SSCATG%d" % count,
                "type_id": grade_type.id,
            }
        )
        curriculum = env["school_curriculum"].create(
            {
                "title": "SSCAT Curriculum",
                "grade_id": grade.id,
                "school_id": school.id,
                "academic_year_id": year.id,
                "effective_start": date(2026, 7, 1),
                "effective_end": date(2027, 6, 30),
                "user_id": env.ref("base.user_admin").id,
            }
        )
        standard = env["school_curriculum_standard"].create(
            {
                "name": "SSCAT Standard",
                "code": "SSCATST%d" % count,
                "effective_weeks": 36,
            }
        )
        self.lines = env[LINE_TABLE]
        self.standard_lines = env[STANDARD_LINE_TABLE]
        for index in range(len(OLD_KEYS)):
            subject = env["school_subject"].create(
                {
                    "name": "SSCAT Subject %d" % index,
                    "code": "SSCATSU%d_%d" % (count, index),
                    "subject_group": "general",
                    "grade_ids": [(6, 0, [grade.id])],
                }
            )
            self.lines |= env[LINE_TABLE].create(
                {
                    "curriculum_id": curriculum.id,
                    "subject_id": subject.id,
                    "grade_id": grade.id,
                    "total_class": 1,
                }
            )
            self.standard_lines |= env[STANDARD_LINE_TABLE].create(
                {
                    "standard_id": standard.id,
                    "subject_id": subject.id,
                    "grade_id": grade.id,
                }
            )

    def _load_script(self, name):
        """Load one migration script of version 14.0.1.34.0.

        :param str name: file name of the script
        :return: the loaded module
        """
        path = os.path.join(get_module_path(MODULE), "migrations", VERSION, name)
        spec = importlib.util.spec_from_file_location(
            "ssi_school_academic_subject_category_%s" % name.replace("-", "_")[:-3],
            path,
        )
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        return script

    def _plant_old_category(self):
        """Add the old category column and fill it on the four rows.

        :return: None
        """
        cr = self.env.cr
        self.env[LINE_TABLE].flush()
        self.env[STANDARD_LINE_TABLE].flush()
        for table, records in (
            (LINE_TABLE, self.lines),
            (STANDARD_LINE_TABLE, self.standard_lines),
        ):
            cr.execute(
                "ALTER TABLE %s ADD COLUMN IF NOT EXISTS category varchar" % table
            )
            cr.execute("UPDATE %s SET category_id = NULL" % table)
            for record, key in zip(records, OLD_KEYS):
                cr.execute(
                    "UPDATE %s SET category = %%s WHERE id = %%s" % table,
                    (key, record.id),
                )

    def _read_category_ids(self, table, records):
        """Read the category of each row as an XML ID name with SQL.

        :param str table: table of the lines
        :param records: the lines in the order of ``OLD_KEYS``
        :return: the XML ID name of the category of each row, or None
        :rtype: list
        """
        cr = self.env.cr
        names = []
        for record in records:
            cr.execute(
                "SELECT data.name FROM %s line "
                "LEFT JOIN ir_model_data data "
                "ON data.model = 'school_subject_category' "
                "AND data.module = %%s AND data.res_id = line.category_id "
                "WHERE line.id = %%s" % table,
                (MODULE, record.id),
            )
            names.append(cr.fetchone()[0])
        return names

    def _run(self, name):
        """Run the pre or the post script.

        :param str name: file name of the script
        :return: None
        """
        self._load_script(name).migrate(self.env.cr, "14.0.1.33.1")

    def test_old_categories_become_master_records(self):
        """Point each old category to the master record of the same key.

        Pure Python because of P10 and L-01: the scripts must be loaded
        from their files and the old column planted with SQL, which
        ``EVAL:`` cannot do. The lines hold ``arts``,
        ``mandatory_service``, an empty value and a value of no record.
        The empty and the unknown value stay empty. Both scripts run
        twice to show the second run changes nothing.
        """
        self._plant_old_category()
        expected = [
            "school_subject_category_arts",
            "school_subject_category_mandatory_service",
            None,
            None,
        ]
        for _run in range(2):
            self._run("pre-migrate.py")
            self._run("post-migrate.py")
            for table, records in (
                (LINE_TABLE, self.lines),
                (STANDARD_LINE_TABLE, self.standard_lines),
            ):
                self.assertEqual(self._read_category_ids(table, records), expected)
        legacy = openupgrade.get_legacy_name("category")
        for table in (LINE_TABLE, STANDARD_LINE_TABLE):
            self.assertTrue(openupgrade.column_exists(self.env.cr, table, legacy))

    def test_chosen_category_is_not_replaced(self):
        """Keep a category the user already chose.

        Pure Python because of P10 and L-01, same as the test above.
        The post script writes only the rows whose ``category_id`` is
        still empty.
        """
        self._plant_old_category()
        self._run("pre-migrate.py")
        chosen = self.env.ref("ssi_school_academic.school_subject_category_elective")
        self.lines[0].category_id = chosen
        self.lines[0].flush()
        self._run("post-migrate.py")
        names = self._read_category_ids(LINE_TABLE, self.lines)
        self.assertEqual(names[0], "school_subject_category_elective")
        self.assertEqual(names[1], "school_subject_category_mandatory_service")

    def test_post_without_legacy_column_changes_nothing(self):
        """Skip the tables that have no legacy category column.

        Pure Python because of P10 and L-01: the script must be loaded
        from its file and the legacy column dropped with SQL, which
        ``EVAL:`` cannot do. The pre script does not run, so a database
        that never had the old column reaches the post script. It must
        raise nothing and leave ``category_id`` as it is.
        """
        cr = self.env.cr
        legacy = openupgrade.get_legacy_name("category")
        chosen = self.env.ref("ssi_school_academic.school_subject_category_elective")
        self.lines[0].category_id = chosen
        self.lines[0].flush()
        for table in (LINE_TABLE, STANDARD_LINE_TABLE):
            cr.execute('ALTER TABLE %s DROP COLUMN IF EXISTS "%s"' % (table, legacy))
            self.assertFalse(openupgrade.column_exists(cr, table, legacy))
        self._run("post-migrate.py")
        names = self._read_category_ids(LINE_TABLE, self.lines)
        self.assertEqual(
            names,
            ["school_subject_category_elective", None, None, None],
        )
        self.assertEqual(
            self._read_category_ids(STANDARD_LINE_TABLE, self.standard_lines),
            [None, None, None, None],
        )
