# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged

from .common import SubSubjectReportCardFixture


@tagged("post_install", "-at_install")
class TestSchoolReportCardSubSubjectPython(
    SubSubjectReportCardFixture, YamlTransactionCase
):
    """Return value of the averaged component scores."""

    def test_component_scores_average_over_the_sheets(self):
        """Check the mean of the scores of both sub subject sheets.

        Python test: trigger P1 (L-01), the YAML runner drops the
        return value of a called method.
        """
        fixture = self._create_report_card_fixture(self.env, "PY SSA")
        line = fixture["card"].line_ids.filtered(
            lambda r: r.subject_id == fixture["subject"]
        )
        self.assertEqual(line._get_component_scores(), {fixture["component"].id: 85.0})
