# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models

from odoo.addons.ssi_decorator import ssi_decorator


class SchoolEnrollment(models.Model):
    # Adds the report cards and the score sheet lines that follow the
    # enrollment: draft report cards are created when it opens and
    # cancelled when it is cancelled, and the student is added to the
    # draft score sheets of the class when it opens and removed from
    # them when it is cancelled.
    _inherit = "school_enrollment"

    @ssi_decorator.post_open_action()
    def _50_create_report_card(self):
        """Create the draft report cards of the types set to auto-create.

        Post-open hook: does nothing without a homeroom. Every active
        report card type checked as auto-create, matching the school and
        grade of the enrollment (see
        ``_get_report_card_type_criteria``), and without a live
        report card for this enrollment, gets a draft report card with
        one line per subject and no score.

        :return: nothing
        """
        self.ensure_one()
        if not self.homeroom_id:
            return
        report_card_types = self.env["school_report_card_type"].search(
            self._get_report_card_type_criteria()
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

    def _get_report_card_type_criteria(self):
        """Build the domain of the report card types to auto-create.

        Extension point: override to change which types match an
        enrollment. A type with no applicable school, or no applicable
        grade, matches every school, or every grade.

        :return: search domain on ``school_report_card_type``.
        :rtype: list
        """
        self.ensure_one()
        return [
            ("auto_create_on_enrollment_open", "=", True),
            "|",
            ("school_ids", "=", False),
            ("school_ids", "in", self.school_id.ids),
            "|",
            ("grade_ids", "=", False),
            ("grade_ids", "in", self.grade_id.ids),
        ]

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

    @ssi_decorator.post_open_action()
    def _60_add_score_sheet_line(self):
        """Add the enrollment to the draft score sheets of its class.

        Post-open hook: does nothing without a grade class. For every
        draft score sheet of the academic term and grade class of the
        enrollment, a line is added for each active score component
        whose column is not locked and that has no line of this
        enrollment yet. Score sheets that are confirmed, done or
        cancelled are left as they are. The sheets are handled as the
        superuser, because the user who opens an enrollment may not
        write a score sheet.

        :return: nothing
        """
        self.ensure_one()
        if not self.grade_class_id:
            return
        sheets = (
            self.env["school_score_sheet"]
            .sudo()
            .search(
                [
                    ("state", "=", "draft"),
                    ("academic_term_id", "=", self.academic_term_id.id),
                    ("grade_class_id", "=", self.grade_class_id.id),
                ]
            )
        )
        line_model = self.env["school_score_sheet_line"].sudo()
        values = []
        for sheet in sheets:
            locked = sheet.column_ids.filtered("is_locked").mapped("component_id")
            existing = line_model.search(
                [
                    ("sheet_id", "=", sheet.id),
                    ("enrollment_id", "=", self.id),
                ]
            ).mapped("component_id")
            components = self.env["school_score_component"].search(
                sheet._get_component_domain(), order="sequence, id"
            )
            for component in components - locked - existing:
                values.append(sheet._prepare_line_values(self, component))
        if values:
            line_model.create(values)

    @ssi_decorator.post_cancel_action()
    def _60_remove_score_sheet_line(self):
        """Remove the enrollment from the draft score sheets.

        Post-cancel hook: the lines of this enrollment are deleted from
        the draft score sheets, including the lines that hold a score,
        except the lines of a locked column. Score sheets that are
        confirmed, done or cancelled are left as they are. The lines
        are deleted as the superuser, because the user who cancels an
        enrollment may not write a score sheet.

        :return: nothing
        """
        self.ensure_one()
        lines = (
            self.env["school_score_sheet_line"]
            .sudo()
            .search(
                [
                    ("enrollment_id", "=", self.id),
                    ("sheet_id.state", "=", "draft"),
                    ("is_locked", "=", False),
                ]
            )
        )
        lines.unlink()
