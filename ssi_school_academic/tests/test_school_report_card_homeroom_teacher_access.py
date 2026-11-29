# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolReportCardHomeroomTeacherAccess(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the data ownership group Homeroom Teacher of the report card.

    The scenarios check that a homeroom teacher creates, computes and
    confirms the report cards of the own homeroom only, finds no report
    card of another homeroom, and that the Company group implies the
    group and keeps its reach.
    """

    def test_homeroom_teacher_access(self):
        """Run the homeroom teacher access scenarios."""
        self.run_yaml_scenario(
            "test_data_school_report_card_homeroom_teacher_access.yaml"
        )
