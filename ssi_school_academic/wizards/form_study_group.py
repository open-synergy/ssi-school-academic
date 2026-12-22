# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, fields, models


class FormStudyGroup(models.TransientModel):
    """Forms the draft subject class groups of a grade.

    For every subject of a choice rule the wizard makes as many groups
    as the interested students need, filling them homeroom by homeroom.
    A religion rule forms groups per religion subject, and students
    without a religion are reported. Open groups are never changed.
    """

    _name = "form_study_group"
    _description = "Form Subject Class Groups"

    school_id = fields.Many2one(
        string="School",
        comodel_name="school",
        required=True,
        ondelete="cascade",
        help="School whose students are grouped.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        required=True,
        ondelete="cascade",
        help="Academic term of the groups.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        required=True,
        ondelete="cascade",
        help="Grade of the groups.",
    )
    category_id = fields.Many2one(
        string="Category",
        comodel_name="school_subject_category",
        ondelete="cascade",
        help="Only form groups of this category.",
    )
    subject_id = fields.Many2one(
        string="Subject",
        comodel_name="school_subject",
        ondelete="cascade",
        help="Only form groups of this subject.",
    )
    result_note = fields.Text(
        string="Result",
        readonly=True,
        help="Groups created, students without a group and subjects without "
        "interest.",
    )

    def action_form(self):
        """Form the groups and show the result again.

        :return: an ``ir.actions.act_window`` dict reopening the wizard
        """
        self.env["school_study_group"].check_access_rights("create")
        for record in self.sudo():
            record.write({"result_note": "\n".join(record._form_groups())})
        return {
            "type": "ir.actions.act_window",
            "name": self._description,
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "new",
        }

    def _get_choices(self):
        """Return the subject choices that still need a group.

        :return: choices of open enrollments of the school, term and grade
        :rtype: recordset of ``school_enrollment_subject``
        """
        self.ensure_one()
        domain = [
            ("enrollment_id.state", "=", "open"),
            ("enrollment_id.school_id", "=", self.school_id.id),
            ("enrollment_id.academic_term_id", "=", self.academic_term_id.id),
            ("enrollment_id.grade_id", "=", self.grade_id.id),
            ("excluded", "=", False),
            ("study_group_id", "=", False),
            (
                "category_rule_id.selection_basis",
                "in",
                ["religion", "student", "individual"],
            ),
        ]
        if self.category_id:
            domain.append(("category_rule_id.category_id", "=", self.category_id.id))
        if self.subject_id:
            domain.append(("subject_id", "=", self.subject_id.id))
        return self.env["school_enrollment_subject"].search(domain)

    def _form_groups(self):
        """Create the groups and report what could not be grouped.

        :return: lines of the result note
        :rtype: list
        """
        self.ensure_one()
        choices = self._get_choices()
        notes = []
        count = 0
        for subject in choices.mapped("subject_id").sorted(lambda r: r.name):
            interested = choices.filtered(
                lambda r, subject=subject: r.subject_id == subject
            )
            count += self._form_subject_groups(subject, interested)
        notes.append(_("Groups created: %s") % (count,))
        notes += self._report_without_religion()
        notes += self._report_without_interest(choices)
        return notes

    def _form_subject_groups(self, subject, choices):
        """Create the groups of one subject and put the choices in them.

        :param subject: the ``school_subject``
        :param choices: choices of the subject that need a group
        :return: number of groups created
        :rtype: int
        """
        self.ensure_one()
        group_model = self.env["school_study_group"]
        group = group_model.create(self._prepare_group_values(subject))
        groups = [group]
        capacity = group.capacity
        if capacity:
            for _index in range((len(choices) - 1) // capacity):
                groups.append(group_model.create(self._prepare_group_values(subject)))
        seats = [capacity or len(choices) for _group in groups]
        by_homeroom = {}
        for choice in choices:
            key = choice.enrollment_id.homeroom_id.id
            by_homeroom.setdefault(key, []).append(choice.id)
        for ids in sorted(by_homeroom.values(), key=len, reverse=True):
            self._place_homeroom(ids, groups, seats)
        return len(groups)

    def _place_homeroom(self, ids, groups, seats):
        """Put the choices of one homeroom together when they fit.

        A homeroom is split only when no group has room for all of it.

        :param list ids: choice ids of the homeroom
        :param list groups: groups of the subject
        :param list seats: free seats per group, updated in place
        :return: nothing
        """
        choice_model = self.env["school_enrollment_subject"]
        while ids:
            fitting = [i for i, free in enumerate(seats) if free >= len(ids)]
            index = fitting[0] if fitting else seats.index(max(seats))
            take = ids[: seats[index]]
            if not take:
                return
            choice_model.browse(take).write({"study_group_id": groups[index].id})
            seats[index] -= len(take)
            ids = ids[len(take) :]

    def _prepare_group_values(self, subject):
        """Build the values of a new group.

        :param subject: the ``school_subject`` of the group
        :return: dict of ``school_study_group`` values
        """
        self.ensure_one()
        return {
            "school_id": self.school_id.id,
            "academic_term_id": self.academic_term_id.id,
            "grade_id": self.grade_id.id,
            "subject_id": subject.id,
        }

    def _report_without_religion(self):
        """Report the open enrollments without a religion.

        :return: note lines
        :rtype: list
        """
        self.ensure_one()
        enrollments = self.env["school_enrollment"].search(
            [
                ("state", "=", "open"),
                ("school_id", "=", self.school_id.id),
                ("academic_term_id", "=", self.academic_term_id.id),
                ("grade_id", "=", self.grade_id.id),
                ("student_id.religion_id", "=", False),
            ]
        )
        return [
            _("No religion: %s") % (enrollment.student_id.name,)
            for enrollment in enrollments
            if any(
                rule.selection_basis == "religion"
                for rule in enrollment._get_choice_rules()
            )
        ]

    def _report_without_interest(self, choices):
        """Report the offered subjects nobody chose.

        :param choices: choices that needed a group
        :return: note lines
        :rtype: list
        """
        self.ensure_one()
        group = self.env["school_study_group"].new(
            {
                "school_id": self.school_id.id,
                "academic_term_id": self.academic_term_id.id,
                "grade_id": self.grade_id.id,
            }
        )
        offered = group.allowed_subject_ids
        if self.subject_id:
            offered = offered.filtered(lambda r: r.id == self.subject_id.id)
        chosen = choices.mapped("subject_id")
        return [
            _("No interest: %s") % (subject.name,)
            for subject in offered
            if subject.id not in chosen.ids
        ]
