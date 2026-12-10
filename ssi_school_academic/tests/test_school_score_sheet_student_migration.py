# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import importlib.util
import os

from odoo_yaml_test import YamlTransactionCase

from odoo.modules.module import get_module_path
from odoo.tests import tagged

MODULE = "ssi_school_academic"
VERSION = "14.0.1.36.0"
OLD_TABLE = "rel_school_report_card_line_2_attachment"
RULE_NAME = "school_report_card_line_subject_teacher_rule"
VIEW_NAME = "school_report_card_line_entry_view_tree"


@tagged("post_install", "-at_install")
class TestSchoolScoreSheetStudentMigration(YamlTransactionCase):
    """Cover the migration scripts of version 14.0.1.36.0.

    The pre script deletes the records of the old report card line
    entry and the post script drops the old photo relation and adds the
    student rows to the score sheets. Both are loaded from their files,
    which the YAML runner cannot do.
    """

    def _load_script(self, name):
        """Load one migration script of version 14.0.1.36.0.

        :param str name: file name of the script
        :return: the loaded module
        """
        path = os.path.join(get_module_path(MODULE), "migrations", VERSION, name)
        spec = importlib.util.spec_from_file_location(
            "ssi_school_academic_student_%s" % name.replace("-", "_")[:-3], path
        )
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        return script

    def _plant_xml_id(self, name, record):
        """Give a record the XML ID of a record the old module had.

        :param str name: the XML ID name, without the module
        :param record: the record that gets the XML ID
        :return: None
        """
        self.env["ir.model.data"].create(
            {
                "module": MODULE,
                "name": name,
                "model": record._name,
                "res_id": record.id,
            }
        )

    def _table_exists(self):
        """Tell whether the old photo relation table exists.

        :return: True when the table exists
        :rtype: bool
        """
        self.env.cr.execute("SELECT to_regclass(%s)", (OLD_TABLE,))
        return bool(self.env.cr.fetchone()[0])

    def test_pre_script_deletes_the_old_entry(self):
        """Delete the old rule and view, and tolerate a second run.

        Pure Python because of P10 and L-11: the script must be loaded
        from its file and the old records planted with XML IDs. The
        records of the other XML IDs are missing on a new database and
        are skipped, which covers the skip of the helper.
        """
        model = self.env["ir.model"]._get("school_report_card_line")
        rule = self.env["ir.rule"].create(
            {
                "name": "Planted subject teacher rule",
                "model_id": model.id,
                "domain_force": "[(1, '=', 1)]",
            }
        )
        view = self.env["ir.ui.view"].create(
            {
                "name": "Planted entry tree",
                "model": "school_report_card_line",
                "arch": "<tree><field name='subject_id'/></tree>",
            }
        )
        self._plant_xml_id(RULE_NAME, rule)
        self._plant_xml_id(VIEW_NAME, view)
        script = self._load_script("pre-migrate.py")
        for _run in range(2):
            script.migrate(self.env.cr, "14.0.1.35.1")
            self.assertFalse(
                self.env.ref("%s.%s" % (MODULE, RULE_NAME), raise_if_not_found=False)
            )
            self.assertFalse(
                self.env.ref("%s.%s" % (MODULE, VIEW_NAME), raise_if_not_found=False)
            )

    def test_post_script_adds_the_student_rows(self):
        """Drop the old relation and add the missing student rows.

        Pure Python because of P10 and L-11: the script must be loaded
        from its file and the old table planted with SQL. The scenarios
        leave score sheets with student rows in the shared transaction;
        the rows are deleted with SQL, so the script has to make them
        again. The script runs twice to show the second run changes
        nothing.
        """
        self.run_yaml_scenario("test_school_report_card_direct_input.yaml")
        cr = self.env.cr
        cr.execute("CREATE TABLE IF NOT EXISTS %s (line_id integer)" % OLD_TABLE)
        self.assertTrue(self._table_exists())
        sheets = self.env["school_score_sheet"].search(
            [("subject_id.name", "=", "RCDI Subject D")], order="id desc", limit=1
        )
        self.assertTrue(sheets)
        cr.execute(
            "DELETE FROM school_score_sheet_student WHERE sheet_id = %s",
            (sheets.id,),
        )
        sheets.invalidate_cache(["student_line_ids"])
        self.assertFalse(sheets.student_line_ids)
        script = self._load_script("post-migrate.py")
        for _run in range(2):
            script.migrate(cr, "14.0.1.35.1")
            self.assertFalse(self._table_exists())
            sheets.invalidate_cache(["student_line_ids"])
            self.assertEqual(len(sheets.student_line_ids), 1)
