# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolSubjectCategory(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the ``school_subject_category`` master data.

    The scenarios check the five categories the module ships, with
    their code, name and sequence, that a school adds, changes and
    archives its own category, and that a user without the group only
    reads.
    """

    def test_category(self):
        """Run the category scenarios."""
        self.run_yaml_scenario("test_school_subject_category.yaml")
