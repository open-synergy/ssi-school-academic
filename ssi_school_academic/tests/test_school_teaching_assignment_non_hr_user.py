# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolTeachingAssignmentNonHrUser(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the assignment of a user without the employee access.

    The scenarios check that a user of the teaching assignment who holds
    neither the Human Resource group nor the school teacher group can
    save an assignment with a main line, and that the validator opens it.
    """

    def test_teaching_assignment_non_hr_user(self):
        """Run the non HR user teaching assignment scenarios."""
        self.run_yaml_scenario("test_school_teaching_assignment_non_hr_user.yaml")
