# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolReportCardCoCurricular(models.Model):
    """Represents one co-curricular theme printed on a report card.

    A line holds a theme and its description, both written by hand by
    the homeroom teacher.
    """

    _name = "school_report_card_co_curricular"
    _description = "School Report Card Co-Curricular"
    _order = "report_card_id, id"

    report_card_id = fields.Many2one(
        string="# Report Card",
        comodel_name="school_report_card",
        required=True,
        ondelete="cascade",
        help="Report card this co-curricular line belongs to.",
    )
    theme = fields.Char(
        string="Theme",
        required=True,
        help="Theme of the co-curricular activity.",
    )
    description = fields.Text(
        string="Description",
        help="Description of what the student did in the theme.",
    )
    assessment_id = fields.Many2one(
        string="Co-Curricular Assessment",
        comodel_name="school_co_curricular_assessment",
        ondelete="set null",
        readonly=True,
        help="Assessment this line was written from. Empty for a line "
        "written by hand.",
    )
    photo_attachment_ids = fields.Many2many(
        string="Activity Photos",
        comodel_name="ir.attachment",
        relation="rel_school_report_card_co_curricular_2_attachment",
        column1="co_curricular_id",
        column2="attachment_id",
        help="Activity photos of this line. The caption of a photo is "
        "the description of its attachment. The number of photos is "
        "limited by the activity photo slots of the report card type.",
    )
    printable_photo_attachment_ids = fields.Many2many(
        string="Printable Activity Photos",
        comodel_name="ir.attachment",
        compute="_compute_printable_photo_attachment_ids",
        readonly=True,
        help="Activity photos that may be printed: all the photos of "
        "the line when the report card type has activity photo slots, "
        "none otherwise.",
    )

    @api.depends(
        "photo_attachment_ids",
        "report_card_id.photo_slot_count",
    )
    def _compute_printable_photo_attachment_ids(self):
        """Compute the activity photos that may be printed.

        Extension point: other modules filter the result further, for
        example by consent. The photos are printable only when the
        report card type has photo slots.
        """
        for record in self:
            result = self.env["ir.attachment"]
            if record.report_card_id.photo_slot_count > 0:
                result = record.photo_attachment_ids
            record.printable_photo_attachment_ids = result

    @api.constrains("photo_attachment_ids")
    def _check_photo_slot_count(self):
        """Reject more photos than the slots of the report card type.

        :raises ValidationError: when
            ``_check_photo_slot_count_condition`` returns False.
        """
        for record in self.sudo():
            if not record._check_photo_slot_count_condition():
                error_message = (
                    _(
                        """
Context: Save activity photos
Database ID: %s
Problem: The photos exceed the activity photo slots of the report card type.
Solution: Remove photos, or raise the activity photo slots of the type
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_photo_slot_count_condition(self):
        """Tell whether the photos fit in the slots of the type.

        Extension point: override to change the limit without touching
        the error message.

        :return: True when the number of photos is not above the
            activity photo slots of the report card type; never raises.
        """
        self.ensure_one()
        slots = self.report_card_id.photo_slot_count
        return len(self.photo_attachment_ids) <= slots

    def action_open_activity_photos(self):
        """Open the activity photos of this line in a dialog.

        :return: an ``ir.actions.act_window`` dict opening the form of
            this line, with its activity photos, in a dialog.
        """
        for record in self.sudo():
            result = record._open_activity_photos()
        return result

    def _open_activity_photos(self):
        """Build the window action of the activity photos form.

        :return: an ``ir.actions.act_window`` dict with ``target`` set
            to ``new`` that opens this line on the photos form view.
        """
        self.ensure_one()
        view = self.env.ref(
            "ssi_school_academic.school_report_card_co_curricular_photo_view_form"
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("Activity Photos"),
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "views": [(view.id, "form")],
            "target": "new",
        }
