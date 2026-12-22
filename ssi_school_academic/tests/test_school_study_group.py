# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolStudyGroup(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover subject choices and subject class groups.

    The scenarios exercise the choices made when an enrollment opens, the
    enrollment phase, the exclusion and grade lock of a choice, the score
    sheet lines that follow the choices, and the subject class groups with
    their assignment lines and score sheets.
    """

    def test_school_study_group(self):
        """Run the subject choice and subject class group scenarios."""
        self.run_yaml_scenario("test_school_study_group.yaml")
