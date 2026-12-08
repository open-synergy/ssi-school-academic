# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolReportCardExtracurricularLetterGrade(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the letter grade and sub-criteria of an extracurricular.

    The scenarios check that the grades written by the coach on a
    participation reach the draft report card, by the write and by
    Compute Scores, that an activity without the option behaves as
    before, that the constraints reject a wrong grade, and that the
    coach can write the grades of a participation of the own offering.
    """

    def test_report_card_extracurricular_letter_grade(self):
        """Run the extracurricular letter grade scenarios."""
        self.run_yaml_scenario(
            "test_school_report_card_extracurricular_letter_grade.yaml"
        )
