# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolTeachingAssignmentWorkflow(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the workflow of the teaching assignment document.

    The scenarios take an assignment through confirm, approve, finish,
    reject, restart, terminate and cancel, and check the score sheets
    made when it opens and cancelled when it is terminated.
    """

    def test_teaching_assignment_workflow(self):
        """Run the teaching assignment workflow scenarios."""
        self.run_yaml_scenario("test_school_teaching_assignment_workflow.yaml")
