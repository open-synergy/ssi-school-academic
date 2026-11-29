# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolCoCurricular(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the ``school_co_curricular`` master data.

    The scenarios create, change and archive a co-curricular module of
    a grade, an academic term and a term type.
    """

    def test_co_curricular(self):
        """Run the co-curricular module scenarios."""
        self.run_yaml_scenario("test_school_co_curricular.yaml")
