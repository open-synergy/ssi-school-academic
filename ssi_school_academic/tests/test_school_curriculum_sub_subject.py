# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolCurriculumSubSubjectRows(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the sub subjects of curriculum lines."""

    def test_school_curriculum_sub_subject(self):
        """Run the curriculum sub subject scenarios."""
        self.run_yaml_scenario("test_school_curriculum_sub_subject.yaml")
