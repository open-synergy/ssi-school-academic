# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.osv import expression

from odoo.addons.ssi_school_academic.tools.display_name import (
    join_name_parts,
    name_search_on_fields,
)


class SchoolTeacherWorkloadTerm(models.Model):
    """Represents the workload of one academic term.

    A term line of a teacher workload adds up the hours of its
    realization lines per counting type and derives the face to face
    hours the teacher still has to carry, the lack or the excess of
    hours, and whether the face to face maximum is passed.
    """

    _name = "school_teacher_workload_term"
    _description = "School Teacher Workload Term"
    _order = "workload_id, academic_term_id, id"

    workload_id = fields.Many2one(
        string="Teacher Workload",
        comodel_name="school_teacher_workload",
        required=True,
        ondelete="cascade",
        help="Teacher workload this term belongs to.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        required=True,
        ondelete="restrict",
        help="Academic term of this line.",
    )
    line_ids = fields.One2many(
        string="Realization Lines",
        comodel_name="school_teacher_workload_line",
        inverse_name="term_id",
        help="Hours of the source documents that count in this term.",
    )
    face_to_face_hours = fields.Float(
        string="Face to Face Hours",
        compute="_compute_hours",
        store=True,
        compute_sudo=True,
        help="Sum of the face to face hours per week of the term.",
    )
    structural_hours = fields.Float(
        string="Structural Hours",
        compute="_compute_hours",
        store=True,
        compute_sudo=True,
        help="Sum of the hours of structural positions.",
    )
    other_duty_hours = fields.Float(
        string="Other Duty Hours",
        compute="_compute_hours",
        store=True,
        compute_sudo=True,
        help="Sum of the hours of other duties, before the limit.",
    )
    other_duty_counted_hours = fields.Float(
        string="Counted Other Duty Hours",
        compute="_compute_hours",
        store=True,
        compute_sudo=True,
        help="Other duty hours that reduce the obligation: at most six "
        "hours, and none when there are structural hours.",
    )
    face_to_face_required_hours = fields.Float(
        string="Required Face to Face Hours",
        compute="_compute_hours",
        store=True,
        compute_sudo=True,
        help="Mandatory hours minus the structural and counted other " "duty hours.",
    )
    lack_hours = fields.Float(
        string="Lack Hours",
        compute="_compute_hours",
        store=True,
        compute_sudo=True,
        help="Face to face hours still missing.",
    )
    excess_hours = fields.Float(
        string="Excess Hours",
        compute="_compute_hours",
        store=True,
        compute_sudo=True,
        help="Face to face hours above the required hours.",
    )
    is_over_limit = fields.Boolean(
        string="Over Limit",
        compute="_compute_hours",
        store=True,
        compute_sudo=True,
        help="The face to face hours are above the weekly maximum.",
    )

    @api.model
    def _get_other_duty_max_hours(self):
        """Return the maximum hours of other duties that count.

        :return: hours per week
        :rtype: int
        """
        return 6

    @api.model
    def _get_face_to_face_max_hours(self):
        """Return the maximum face to face hours per week.

        :return: hours per week
        :rtype: int
        """
        return 40

    @api.depends(
        "line_ids.hours",
        "line_ids.count_type",
        "workload_id.mandatory_weekly_hours",
    )
    def _compute_hours(self):
        """Add up the hours per counting type and derive the balance.

        Other duty hours count up to the maximum, and not at all when
        there are structural hours. The required face to face hours are
        the mandatory hours minus the structural and counted other duty
        hours, never below zero.
        """
        other_max = self._get_other_duty_max_hours()
        face_max = self._get_face_to_face_max_hours()
        for record in self:
            totals = {"face_to_face": 0.0, "structural": 0.0, "other_duty": 0.0}
            for line in record.line_ids:
                totals[line.count_type] += line.hours
            counted = 0.0
            if not totals["structural"]:
                counted = min(totals["other_duty"], other_max)
            required = max(
                0.0,
                record.workload_id.mandatory_weekly_hours
                - totals["structural"]
                - counted,
            )
            record.face_to_face_hours = totals["face_to_face"]
            record.structural_hours = totals["structural"]
            record.other_duty_hours = totals["other_duty"]
            record.other_duty_counted_hours = counted
            record.face_to_face_required_hours = required
            record.lack_hours = max(0.0, required - totals["face_to_face"])
            record.excess_hours = max(0.0, totals["face_to_face"] - required)
            record.is_over_limit = totals["face_to_face"] > face_max

    def name_get(self):
        """Return ``workload - academic term`` as the display name.

        :return: list of ``(id, name)`` tuples
        :rtype: list
        """
        return [
            (
                record.id,
                join_name_parts(
                    record.workload_id.display_name,
                    record.academic_term_id.name,
                ),
            )
            for record in self.sudo()
        ]

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search the terms by the workload or the academic term.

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
            ["workload_id.name", "academic_term_id.name"],
            name,
            args,
            operator,
            limit,
            name_get_uid,
        )
