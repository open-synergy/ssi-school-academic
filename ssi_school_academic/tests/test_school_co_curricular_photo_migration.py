# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import importlib.util
import os

from odoo_yaml_test import YamlTransactionCase

from odoo.modules.module import get_module_path
from odoo.tests import tagged

MODULE = "ssi_school_academic"
VERSION = "14.0.1.37.0"
OLD_TABLE = "rel_school_report_card_co_curricular_2_attachment"
VIEW_NAME = "school_report_card_co_curricular_photo_view_form"


@tagged("post_install", "-at_install")
class TestSchoolCoCurricularPhotoMigration(YamlTransactionCase):
    """Cover the migration scripts of version 14.0.1.37.0.

    The pre script deletes the view of the old co-curricular photos
    dialog and the post script drops the old photo relation and adds the
    student rows to the draft co-curricular assessments. Both are loaded
    from their files, which the YAML runner cannot do.
    """

    def _load_script(self, name):
        """Load one migration script of version 14.0.1.37.0.

        :param str name: file name of the script
        :return: the loaded module
        """
        path = os.path.join(get_module_path(MODULE), "migrations", VERSION, name)
        spec = importlib.util.spec_from_file_location(
            "ssi_school_academic_photo_%s" % name.replace("-", "_")[:-3], path
        )
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        return script

    def _table_exists(self):
        """Tell whether the old photo relation table exists.

        :return: True when the table exists
        :rtype: bool
        """
        self.env.cr.execute("SELECT to_regclass(%s)", (OLD_TABLE,))
        return bool(self.env.cr.fetchone()[0])

    def test_pre_script_deletes_the_old_view(self):
        """Delete the old photos dialog view, and tolerate a second run.

        Pure Python because of P10 and L-11: the script must be loaded
        from its file and the old view planted with an XML ID. The
        second run finds nothing and is skipped by the helper.
        """
        view = self.env["ir.ui.view"].create(
            {
                "name": "Planted co-curricular photos dialog",
                "model": "school_report_card_co_curricular",
                "arch": "<form><field name='theme'/></form>",
            }
        )
        self.env["ir.model.data"].create(
            {
                "module": MODULE,
                "name": VIEW_NAME,
                "model": view._name,
                "res_id": view.id,
            }
        )
        script = self._load_script("pre-migrate.py")
        for _run in range(2):
            script.migrate(self.env.cr, "14.0.1.36.0")
            self.assertFalse(
                self.env.ref("%s.%s" % (MODULE, VIEW_NAME), raise_if_not_found=False)
            )

    def test_post_script_adds_the_student_rows(self):
        """Drop the old relation and add the missing student rows.

        Pure Python because of P10 and L-11: the script must be loaded
        from its file and the old table planted with SQL. The scenarios
        leave draft assessments with student rows in the shared
        transaction; the rows of one are deleted with SQL, so the script
        has to make them again. The script runs twice to show the second
        run changes nothing.
        """
        self.run_yaml_scenario("test_school_co_curricular_assessment.yaml")
        cr = self.env.cr
        cr.execute("CREATE TABLE IF NOT EXISTS %s (line_id integer)" % OLD_TABLE)
        self.assertTrue(self._table_exists())
        assessment = self.env["school_co_curricular_assessment"].search(
            [("state", "=", "draft"), ("student_ids", "!=", False)],
            order="id desc",
            limit=1,
        )
        self.assertTrue(assessment)
        expected = len(assessment.student_ids)
        cr.execute(
            "DELETE FROM school_co_curricular_assessment_student "
            "WHERE assessment_id = %s",
            (assessment.id,),
        )
        assessment.invalidate_cache(["student_ids"])
        self.assertFalse(assessment.student_ids)
        script = self._load_script("post-migrate.py")
        for _run in range(2):
            script.migrate(cr, "14.0.1.36.0")
            self.assertFalse(self._table_exists())
            assessment.invalidate_cache(["student_ids"])
            self.assertEqual(len(assessment.student_ids), expected)
