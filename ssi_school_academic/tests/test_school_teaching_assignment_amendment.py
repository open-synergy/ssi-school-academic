# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolTeachingAssignmentAmendment(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the amendment of an open teaching assignment.

    The scenarios add, change and end lines, the move of the score
    sheets to the replacement teacher, the refusals and the effect of
    an ended line on the totals, the wizards and the sheet choices.
    """

    def test_teaching_assignment_amendment(self):
        """Run the teaching assignment amendment scenarios."""
        self.run_yaml_scenario("test_school_teaching_assignment_amendment.yaml")
