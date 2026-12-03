# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolReportCardExtracurricularAuto(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the extracurricular line added when a predicate is filled.

    The scenarios check that the line of a participation is added to a
    draft report card without Compute Scores, that a line typed by hand
    is kept and nothing is doubled after a second write or Compute
    Scores, and that a done report card, another term and the draft or
    cancelled participations are not read.
    """

    def test_report_card_extracurricular_auto(self):
        """Run the report card extracurricular auto scenarios."""
        self.run_yaml_scenario("test_school_report_card_extracurricular_auto.yaml")
