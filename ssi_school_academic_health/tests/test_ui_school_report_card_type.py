# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0, HttpCase does not set up
# cls.env in setUpClass, so fixtures written there would fail with
# AttributeError before the browser even starts.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolReportCardTypeHealth(HttpSavepointCase):
    """Tour tests for the ``school_report_card_type`` health delta."""

    @classmethod
    def setUpClass(cls):
        """Create the Report Card Type edited by the tour.

        The type is numeric, so its Display tab is shown, and it leaves
        the health option off.
        """
        super().setUpClass()
        component = cls.env["school_score_component"].create(
            {
                "name": "TOUR ARH Type UH 1",
                "code": "/",
                "category": "daily_test",
                "sequence": 10,
            }
        )
        cls.env["school_report_card_type"].create(
            {
                "name": "TOUR ARH Type Edit",
                "code": "/",
                "term_type": "mid_term",
                "average_weight": 100.0,
                "average_component_ids": [(6, 0, [component.id])],
            }
        )

    def test_edit(self):
        """Run the delta tour for editing the report card type.

        IK: docs/school_report_card_type/02-edit.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_health_school_report_card_type_edit",
            login="admin",
        )
