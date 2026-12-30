# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolReportCardSubSubject(YamlTransactionCase):
    """Scenarios of report cards of subjects with sub subjects."""

    def test_report_card_sub_subject(self):
        """Run the averaging and locked sheet scenarios of the report card."""
        self.run_yaml_scenario("test_school_report_card_sub_subject.yaml")
