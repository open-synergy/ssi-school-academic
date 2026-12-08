# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SchoolSubjectOutcomeObjectiveGroup(models.Model):
    """Represents a sub-element that groups learning objectives (TP).

    A sub-element is the master data of one subject. It is valid for
    the listed grades, or for every grade when the list is empty, so it
    can be reused over the academic terms. A learning objective is put
    under a sub-element to group the objectives of a learning outcome.
    """

    _name = "school_subject_outcome_objective_group"
    _inherit = ["mixin.master_data"]
    _description = "School Subject Outcome Objective Group"
    _order = "subject_id, code, id"

    subject_id = fields.Many2one(
        string="Subject",
        comodel_name="school_subject",
        required=True,
        ondelete="restrict",
        help="Subject the sub-element belongs to.",
    )
    grade_ids = fields.Many2many(
        string="Grades",
        comodel_name="school_grade",
        relation="school_outcome_objective_group_grade_rel",
        column1="group_id",
        column2="grade_id",
        help="Grades the sub-element is valid for. Leave it empty when "
        "the sub-element is valid for every grade of the subject.",
    )
