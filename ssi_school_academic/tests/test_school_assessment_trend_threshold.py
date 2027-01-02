# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import importlib.util
import os

from odoo_yaml_test import YamlTransactionCase

from odoo.modules.module import get_module_path
from odoo.tests import tagged

MODULE = "ssi_school_academic"
VERSION = "14.0.1.52.0"


@tagged("post_install", "-at_install")
class TestSchoolAssessmentTrendThreshold(YamlTransactionCase):
    """Cover the assessment trend thresholds of a school.

    The YAML scenarios cover the default rows and the rejected values.
    The Python tests cover the return values of the methods and the
    post migration script, which the YAML runner cannot check.
    """

    def setUp(self):
        """Create a school with its default thresholds.

        :return: None
        """
        super().setUp()
        count = self.env["school"].search_count([])
        grade_type = self.env["school_grade_type"].create(
            {"name": "SATTP Type", "code": "SATTPGT%d" % count}
        )
        self.school = self.env["school"].create(
            {
                "name": "SATTP School",
                "code": "SATTPSC%d" % count,
                "grade_type_id": grade_type.id,
            }
        )

    def test_thresholds(self):
        """Run the assessment trend threshold scenarios."""
        self.run_yaml_scenario("test_school_assessment_trend_threshold.yaml")

    def test_trend_of_occurrences(self):
        """Give the trend of the highest threshold that is reached.

        Pure Python because of P1 and L-01: the value returned by the
        method is checked.
        """
        expected = {
            0: False,
            1: "emerging",
            2: "developing",
            3: "developing",
            4: "consistent",
            9: "consistent",
        }
        for count, trend in expected.items():
            self.assertEqual(self.school._get_assessment_trend(count), trend)

    def test_display_name_and_search(self):
        """Name a threshold by school and trend and find it by them.

        Pure Python because of P1 and L-01: the values returned by
        ``name_get`` and ``name_search`` are checked.
        """
        model = self.env["school_assessment_trend_threshold"]
        row = self.school.assessment_trend_threshold_ids.filtered(
            lambda r: r.trend == "consistent"
        )
        self.assertEqual(row.name_get(), [(row.id, "SATTP School - Consistent")])
        ids = [r[0] for r in model.name_search("SATTP School")]
        self.assertIn(row.id, ids)
        self.assertEqual(len(ids), 3)
        ids = [r[0] for r in model.name_search("consist")]
        self.assertIn(row.id, ids)
        args = [("school_id", "=", self.school.id)]
        ids = [r[0] for r in model.name_search("", args=args)]
        self.assertIn(row.id, ids)

    def test_migration_fills_schools_without_thresholds(self):
        """Give the schools without thresholds the three default rows.

        Pure Python because of P10 and L-01: the script is loaded from
        its file. It runs twice to show the second run changes nothing.
        """
        self.school.write({"assessment_trend_threshold_ids": [(5, 0, 0)]})
        path = os.path.join(
            get_module_path(MODULE), "migrations", VERSION, "post-migration.py"
        )
        spec = importlib.util.spec_from_file_location(
            "ssi_school_academic_trend_threshold_post", path
        )
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        script.migrate(self.env.cr, "14.0.1.51.0")
        script.migrate(self.env.cr, "14.0.1.51.0")
        self.env.cache.invalidate()
        rows = self.school.assessment_trend_threshold_ids
        self.assertEqual(
            sorted((r.min_count, r.trend) for r in rows),
            [(1, "emerging"), (2, "developing"), (4, "consistent")],
        )
