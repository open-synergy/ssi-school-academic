# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolTeachingAssignmentEnrollmentSheet(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the score sheet lines that follow the enrollments.

    The scenarios open and cancel an enrollment and check that the
    draft score sheet of the class gains or loses the line of the
    student.
    """

    def test_teaching_assignment_enrollment_sheet(self):
        """Run the enrollment score sheet scenarios."""
        self.run_yaml_scenario("test_school_teaching_assignment_enrollment_sheet.yaml")
