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
    co-curricular line accept photos up to the slots of the report card
    type, reject more, and print the photos only while the type has
    slots. The window action of the co-curricular photo button is
    covered by a pure Python method.
    """

    def test_report_card_activity_photo(self):
        """Run the report card activity photo scenarios."""
        self.run_yaml_scenario("test_school_report_card_activity_photo.yaml")

    def test_open_activity_photos_action(self):
        """Assert the photo button opens the line in a dialog.

        Pure Python -- trigger P1 (L-01: the ``call`` action discards
        the window action returned by ``action_open_activity_photos``).
        The scenarios leave a co-curricular line in the shared
        transaction, and the action is called on it.
        """
        self.run_yaml_scenario("test_school_report_card_activity_photo.yaml")
        co_line = self.env["school_report_card_co_curricular"].search(
            [("theme", "=", "SRP Theme")], limit=1
        )
        result = co_line.action_open_activity_photos()
        self.assertEqual(result["res_model"], co_line._name)
        self.assertEqual(result["res_id"], co_line.id)
        self.assertEqual(result["target"], "new")
