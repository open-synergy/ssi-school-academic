# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolReportCardActivityPhoto(YamlTransactionCase):
    """Cover the activity photos of the report card lines.

    The scenarios check that a subject line gets copies of the photos
    of the student row of the score sheet, that a subject line and a
    co-curricular line reject photos above the slots of the report
    card type, and print the photos only while the type has slots. The
    copy of the photos of a co-curricular assessment is covered by the
    scenarios of the assessment.
    """

    def test_report_card_activity_photo(self):
        """Run the report card activity photo scenarios."""
        self.run_yaml_scenario("test_school_report_card_activity_photo.yaml")
