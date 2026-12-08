# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolReportCardActivityPhoto(YamlTransactionCase):
    """Cover the activity photos of the report card lines.

    The scenarios check that a subject line and a co-curricular line
    accept photos up to the slots of the report card type, reject more,
    and print the photos only while the type has slots. The window
    action of the photo button is covered by a pure Python method.
    """

    def test_report_card_activity_photo(self):
        """Run the report card activity photo scenarios."""
        self.run_yaml_scenario("test_school_report_card_activity_photo.yaml")

    def test_open_activity_photos_action(self):
        """Assert the photo button opens the line in a dialog.

        Pure Python -- trigger P1 (L-01: the ``call`` action discards
        the window action returned by ``action_open_activity_photos``).
        The scenarios leave a subject line and a co-curricular line in
        the shared transaction, and the action is called on them.
        """
        self.run_yaml_scenario("test_school_report_card_activity_photo.yaml")
        line = self.env["school_report_card_line"].search(
            [("subject_id.name", "=", "SRC Subject")], limit=1
        )
        co_line = self.env["school_report_card_co_curricular"].search(
            [("theme", "=", "SRP Theme")], limit=1
        )
        for record in (line, co_line):
            result = record.action_open_activity_photos()
            self.assertEqual(result["res_model"], record._name)
            self.assertEqual(result["res_id"], record.id)
            self.assertEqual(result["target"], "new")
