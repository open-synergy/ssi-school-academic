# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolTeachingAssignmentAmendmentOperatingUnit(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Test the operating unit glue of the teaching assignment amendment.

    Covers the operating units that the amendment reads from its teaching
    assignment, and the record rule that limits the amendments to the
    operating units of the user.
    """

    def test_school_teaching_assignment_amendment_operating_unit(self):
        """Run the amendment operating unit scenarios.

        Checks what a user of one unit finds and reads, and that the
        units of the amendment follow the units of its assignment.
        """
        self.run_yaml_scenario(
            "test_school_teaching_assignment_amendment_operating_unit.yaml"
        )
