# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolCoCurricularDimension(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the ``school_co_curricular_dimension`` master data.

    The scenarios check the eight dimensions the module ships, with
    their code, name and sequence, and that a school adds and archives
    its own dimension.
    """

    def test_dimension(self):
        """Run the dimension scenarios."""
        self.run_yaml_scenario("test_school_co_curricular_dimension.yaml")
