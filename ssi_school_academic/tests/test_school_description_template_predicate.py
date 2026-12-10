# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolDescriptionTemplatePredicate(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the predicate table check of the description templates.

    The scenarios check the allowed description predicates of a
    subject, that a template of another predicate table is rejected,
    and that changing the predicate table or the grades of a subject
    that still has templates of the previous table is rejected.
    """

    def test_description_template_predicate(self):
        """Run the description template predicate scenarios."""
        self.run_yaml_scenario("test_school_description_template_predicate.yaml")
