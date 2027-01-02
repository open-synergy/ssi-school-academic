# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.osv import expression

from odoo.addons.ssi_school_academic.tools.display_name import (
    join_name_parts,
    name_search_on_fields,
)


class SchoolTeacherWorkloadLine(models.Model):
    """Represents the hours that one source record adds to a term.

    A realization line copies the hours per week of one source record,
    such as a teaching assignment line or a homeroom, into a term of a
    teacher workload, with the category of the source and the way the
    hours count toward the obligation. Lines are made by computing the
    realization and are not edited by hand.
    """

    _name = "school_teacher_workload_line"
    _description = "School Teacher Workload Line"
    _order = "term_id, category, id"

    term_id = fields.Many2one(
        string="Term",
        comodel_name="school_teacher_workload_term",
        required=True,
        ondelete="cascade",
        help="Term of the teacher workload this line belongs to.",
    )
    workload_id = fields.Many2one(
        string="Teacher Workload",
        comodel_name="school_teacher_workload",
        related="term_id.workload_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Teacher workload this line belongs to.",
    )
    category = fields.Selection(
        string="Category",
        selection=[
            ("intracurricular", "Intracurricular"),
            ("co_curricular", "Co-Curricular Facilitator"),
            ("co_curricular_coordinator", "Co-Curricular Coordinator"),
            ("homeroom", "Homeroom Teacher"),
            ("additional_duty", "Additional Duty"),
        ],
        required=True,
        help="Kind of duty the hours come from.",
    )
    count_type = fields.Selection(
        string="Count Type",
        selection=[
            ("face_to_face", "Face to Face"),
            ("other_duty", "Other Duty"),
            ("structural", "Structural"),
        ],
        required=True,
        help="How the hours count toward the mandatory hours.",
    )
    hours = fields.Float(
        string="Hours",
        help="Lesson hours (JP) per week.",
    )
    description = fields.Char(
        string="Description",
        help="What the hours are for, taken from the source record.",
    )
    source_model = fields.Char(
        string="Source Model",
        help="Technical name of the model of the source record.",
    )
    source_id = fields.Integer(
        string="Source ID",
        help="Database ID of the source record.",
    )

    def name_get(self):
        """Return ``term - category`` as the display name.

        :return: list of ``(id, name)`` tuples
        :rtype: list
        """
        labels = dict(self._fields["category"]._description_selection(self.env))
        return [
            (
                record.id,
                join_name_parts(record.term_id.display_name, labels[record.category]),
            )
            for record in self.sudo()
        ]

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search the lines by workload, term or description.

        :param str name: text typed by the user
        :param list args: extra domain
        :param str operator: comparison operator
        :param int limit: maximum number of results
        :param int name_get_uid: user used to check the access rights
        :return: ids of the matching records
        """
        if not name or operator in expression.NEGATIVE_TERM_OPERATORS:
            return super()._name_search(
                name,
                args=args,
                operator=operator,
                limit=limit,
                name_get_uid=name_get_uid,
            )
        return name_search_on_fields(
            self,
            ["workload_id.name", "term_id.academic_term_id.name", "description"],
            name,
            args,
            operator,
            limit,
            name_get_uid,
        )
