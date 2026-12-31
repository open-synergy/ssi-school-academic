# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolRecordGuards(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover display names, archive, scope, delete and print guards."""

    def test_record_guards(self):
        """Run the record guard scenarios."""
        self.run_yaml_scenario("test_school_record_guards.yaml")
