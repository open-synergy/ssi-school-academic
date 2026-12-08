# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolSubjectOutcomeObjectiveIndicator(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the indicators (IKTP) of the learning objectives.

    The scenarios exercise the indicators entered inline on an
    objective and deleted with it, and the access of a teacher, who
    manages the indicators of the objectives of an own main teaching
    line only and cannot move an indicator out of that scope.
    """

    def test_objective_indicator(self):
        """Run the indicator scenarios."""
        self.run_yaml_scenario("test_school_subject_outcome_objective_indicator.yaml")
