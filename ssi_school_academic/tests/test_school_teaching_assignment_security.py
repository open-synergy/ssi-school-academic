# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolTeachingAssignmentSecurity(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the workflow and data ownership groups of the assignment.

    The scenarios check the group chains, that a viewer only reads, that
    a user submits but only a validator approves, that the legacy group
    keeps the user and all data access, and that the company groups limit
    the assignments a user reaches.
    """

    def test_teaching_assignment_security(self):
        """Run the teaching assignment security scenarios."""
        self.run_yaml_scenario("test_school_teaching_assignment_security.yaml")
