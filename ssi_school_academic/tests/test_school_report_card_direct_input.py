# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolReportCardDirectInput(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the direct input subjects of the report card line.

    The scenarios check the predicate table of a subject, that the
    predicate and the text entered on a direct input line survive
    Compute Scores and Refill, the description template with the
    nickname, that no score sheet is made for such a subject, and the
    write access of the subject teacher, the homeroom teacher and the
    All group.
    """

    def test_direct_input(self):
        """Run the direct input scenarios."""
        self.run_yaml_scenario("test_school_report_card_direct_input.yaml")
