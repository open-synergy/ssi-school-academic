# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolCurriculumStandard(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the school curriculum standard and its use by a curriculum.

    The scenarios exercise the model and the constraints of the
    standard, the status of the curriculum lines against the current
    standard, the summary per grade, a curriculum without a standard,
    the fill of the missing lines from the standard, and the effective
    weeks per grade with their copy to the curriculum.
    """

    def test_school_curriculum_standard(self):
        """Run the school curriculum standard scenarios."""
        self.run_yaml_scenario("test_school_curriculum_standard.yaml")

    def test_school_curriculum_rules(self):
        """Run the limit type, block, weekly minutes and rule scenarios."""
        self.run_yaml_scenario("test_school_curriculum_rules.yaml")
