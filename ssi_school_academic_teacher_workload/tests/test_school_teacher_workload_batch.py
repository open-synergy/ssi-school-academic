# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolTeacherWorkloadBatch(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the teacher workload batch and its cascade.

    The scenarios create the documents of a school, recompute them and
    run the workflow transitions that move them with the batch.
    """

    def test_workload_batch(self):
        """Run the teacher workload batch scenarios."""
        self.run_yaml_scenario("test_school_teacher_workload_batch.yaml")
