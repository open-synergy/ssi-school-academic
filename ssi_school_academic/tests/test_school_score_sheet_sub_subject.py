# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolScoreSheetSubSubject(YamlTransactionCase):
    """Scenarios of main teachers and score sheets per sub subject."""

    def test_score_sheet_sub_subject(self):
        """Run the main teacher, score sheet and assistant scenarios."""
        self.run_yaml_scenario("test_school_score_sheet_sub_subject.yaml")
