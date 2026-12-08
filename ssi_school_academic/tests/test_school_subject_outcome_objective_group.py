# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolSubjectOutcomeObjectiveGroup(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the sub-element that groups the learning objectives.

    The scenarios exercise the sub-element master data, the check that
    the sub-element of an objective fits the subject and the grade of
    its learning outcome, and the read only access of a teacher.
    """

    def test_objective_group(self):
        """Run the sub-element scenarios."""
        self.run_yaml_scenario("test_school_subject_outcome_objective_group.yaml")
