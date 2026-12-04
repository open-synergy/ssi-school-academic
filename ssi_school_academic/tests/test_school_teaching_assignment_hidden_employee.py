# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolTeachingAssignmentHiddenEmployee(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the assignment of a user who cannot read the employee.

    A record rule hides the employee of the teacher from the users of
    the teaching assignment. The scenarios check that such a user can
    save an assignment with a main line, and that the validator opens it.
    """

    def test_teaching_assignment_hidden_employee(self):
        """Run the hidden employee teaching assignment scenarios."""
        self.run_yaml_scenario("test_school_teaching_assignment_hidden_employee.yaml")
