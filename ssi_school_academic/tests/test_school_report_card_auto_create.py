# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolReportCardAutoCreate(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the draft report card created when an enrollment opens.

    The scenarios check the report card with a line per subject and no
    score, that an enrollment without a homeroom gets none, that a live
    report card is not doubled, that an unchecked type creates nothing,
    that the cancel of the enrollment cancels the draft report card and
    keeps the done one, the open of several enrollments at once, and
    the school and grade filters of the report card type.
    """

    def test_report_card_auto_create(self):
        """Run the report card auto create scenarios."""
        self.run_yaml_scenario("test_school_report_card_auto_create.yaml")
