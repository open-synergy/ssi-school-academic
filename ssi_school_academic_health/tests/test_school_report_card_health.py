# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolReportCardHealth(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the health section filled by Compute Scores.

    The scenarios exercise a type without the option, a choice aspect, a
    numeric aspect and the note, the student without an examination, the
    latest done examination of the term, computing again over edits by
    hand, and the access of a homeroom teacher without a health group and
    of a user outside the report card rules.
    """

    def test_report_card_health(self):
        """Run the report card health scenarios."""
        self.run_yaml_scenario("test_school_report_card_health.yaml")
