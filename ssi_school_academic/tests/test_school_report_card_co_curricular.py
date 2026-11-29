# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolReportCardCoCurricular(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the co-curricular tab filled when the scores are computed.

    The scenarios check the sentence written from the predicates of
    an assessment that is done, the fallback line, that only an
    assessment of the same term type is read, and that a tab that is
    already filled is not overwritten.
    """

    def test_report_card_co_curricular(self):
        """Run the report card co-curricular scenarios."""
        self.run_yaml_scenario("test_school_report_card_co_curricular.yaml")
