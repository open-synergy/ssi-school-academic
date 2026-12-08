# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolCurriculumStandard(models.Model):
    """Represents a national curriculum standard of yearly hours.

    A standard is master data. It lists, per subject and per grade, the
    intracurricular and co-curricular yearly hours (JP) a regulation
    prescribes. A curriculum can refer to one standard, copy its missing
    lines from it and compare its own yearly hours with it. A standard
    can span several education levels, since the level is read from the
    grade of each line. A new regulation is made as a new standard and
    the old one is archived.
    """

    _name = "school_curriculum_standard"
    _inherit = ["mixin.master_data"]
    _description = "School Curriculum Standard"

    effective_weeks = fields.Integer(
        string="Effective Weeks",
        required=True,
        default=36,
        help="Number of effective weeks the standard assumes in one "
        "academic year. It turns the yearly hours of the lines into "
        "weekly hours. It must be at least 1.",
    )
    regulation = fields.Char(
        string="Regulation",
        help="Reference of the regulation the standard is based on.",
    )
    line_ids = fields.One2many(
        string="Lines",
        comodel_name="school_curriculum_standard_line",
        inverse_name="standard_id",
        copy=True,
        help="Yearly hours per subject and grade prescribed by the " "standard.",
    )

    @api.constrains("effective_weeks")
    def _check_effective_weeks(self):
        """Check that the effective weeks are at least 1.

        :raises ValidationError: when the effective weeks is less
            than 1.
        """
        for record in self:
            if record.effective_weeks < 1:
                error_message = (
                    _(
                        """
Document: School Curriculum Standard
Context: Save curriculum standard
Database ID: %s
Problem: Effective weeks must be at least 1.
Solution: Enter a value of 1 or more
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)
