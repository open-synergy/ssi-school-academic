# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolReportCardExtracurricular(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the extracurricular tab filled by Compute Scores.

    The scenarios exercise the sentence made from every predicate, the
    coach note, the done and open participations, the participations
    that are not read, and that computing again neither duplicates a
    line nor touches a line typed by hand.
    """

    def test_report_card_extracurricular(self):
        """Run the report card extracurricular scenarios."""
        self.run_yaml_scenario("test_school_report_card_extracurricular.yaml")
