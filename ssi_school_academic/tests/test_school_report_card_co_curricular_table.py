# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolReportCardCoCurricularTable(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the co-curricular line added when an assessment is done.

    The scenarios check that the line of the assessment is added to a
    draft report card without the compute, that a line written by hand
    is kept and nothing is doubled after the compute or a second run of
    the hook, and that a done report card and a report card of another
    term type are not changed.
    """

    def test_report_card_co_curricular_table(self):
        """Run the report card co curricular auto scenarios."""
        self.run_yaml_scenario("test_school_report_card_co_curricular_table.yaml")
