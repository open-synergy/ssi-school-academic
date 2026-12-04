# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolTeachingAssignmentMutationSheet(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the score sheet lines that follow a student mutation.

    The scenarios finish a mutation of a student to another class and
    check that the line of the student moves to the draft score sheet
    of the destination class, or that the mutation is refused.
    """

    def test_teaching_assignment_mutation_sheet(self):
        """Run the mutation score sheet scenarios."""
        self.run_yaml_scenario("test_school_teaching_assignment_mutation_sheet.yaml")
