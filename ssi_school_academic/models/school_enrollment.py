# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models

from odoo.addons.ssi_decorator import ssi_decorator


class SchoolEnrollment(models.Model):
    # Adds the report cards that follow the enrollment: draft ones are
    # created when it opens and cancelled when it is cancelled.
    _inherit = "school_enrollment"

    @ssi_decorator.post_open_action()
    def _50_create_report_card(self):
        """Create the draft report cards of the types set to auto-create.

        Post-open hook: does nothing without a homeroom. Every active
        report card type checked as auto-create, and without a live
        report card for this enrollment, gets a draft report card with
        one line per subject and no score.

        :return: nothing
        """
        self.ensure_one()
        if not self.homeroom_id:
            return
        report_card_types = self.env["school_report_card_type"].search(
            [("auto_create_on_enrollment_open", "=", True)]
        )
        live_types = (
            self.env["school_report_card"]
            .search(
                [
                    ("enrollment_id", "=", self.id),
                    ("state", "!=", "cancel"),
                ]
            )
            .mapped("type_id")
        )
        for report_card_type in report_card_types - live_types:
            report_card = self.env["school_report_card"].create(
                {
                    "enrollment_id": self.id,
                    "type_id": report_card_type.id,
                }
            )
            report_card._generate_subject_lines()

    @ssi_decorator.post_cancel_action()
    def _50_cancel_draft_report_card(self):
        """Cancel the draft report cards of this enrollment.

        Post-cancel hook: report cards that are confirmed, done or
        already cancelled are left as they are.

        :return: nothing
        """
        self.ensure_one()
        report_cards = self.env["school_report_card"].search(
            [
                ("enrollment_id", "=", self.id),
                ("state", "=", "draft"),
            ]
        )
        report_cards.with_context(bypass_policy_check=True).action_cancel()
