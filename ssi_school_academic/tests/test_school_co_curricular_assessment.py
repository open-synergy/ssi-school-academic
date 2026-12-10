# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolCoCurricularAssessment(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the ``school_co_curricular_assessment`` transaction.

    The scenarios generate the lines, reject a second assessment of
    the same homeroom, term type and module, run the confirm and
    approve workflow and lock the lines, and check that a homeroom
    teacher reaches only the assessments of the own homeroom. They also
    check that the person in charge adds the activity photos of a
    student row, up to the photo slots, and that the rows are locked
    outside draft.
    """

    def test_assessment(self):
        """Run the assessment scenarios."""
        self.run_yaml_scenario("test_school_co_curricular_assessment.yaml")
