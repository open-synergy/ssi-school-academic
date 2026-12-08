# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SchoolExtracurricularCriterion(models.Model):
    # pylint: disable=too-few-public-methods
    """Sub-criterion graded for the participants of an activity.

    Detail of ``school_extracurricular``. One line names one
    sub-criterion, e.g. Speaking, that the coach grades separately for
    each participant when the activity uses letter grades.
    """

    _name = "school_extracurricular_criterion"
    _description = "Extracurricular Criterion"
    _order = "extracurricular_id, sequence, id"

    extracurricular_id = fields.Many2one(
        string="# Extracurricular",
        comodel_name="school_extracurricular",
        required=True,
        ondelete="cascade",
        help="Extracurricular activity this sub-criterion belongs to.",
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Order of the sub-criterion on the activity and on the " "report card.",
    )
    name = fields.Char(
        string="Sub-Criterion",
        required=True,
        help="Name of the sub-criterion, e.g. Speaking.",
    )
