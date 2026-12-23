# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class SchoolEnrollmentSubject(models.Model):
    """Represents the subject a student takes under a category rule.

    One row per enrollment and subject of a choice category. The rows are
    filled when the enrollment opens and can be changed by hand. A row of
    a school based rule is never deleted, it is excluded with a note
    instead. When the rule has a last grade for changes, the rows of an
    enrollment in a higher grade are locked. A row can also name the
    subject class group the student belongs to.
    """

    _name = "school_enrollment_subject"
    _description = "School Enrollment Subject"
    _order = "enrollment_id, category_rule_id, subject_id, id"
    _rec_name = "subject_id"

    # Fields that are part of the choice; the lock of a grade applies to
    # them. The study group is not part of the choice.
    _choice_fields = [
        "enrollment_id",
        "category_rule_id",
        "subject_id",
        "source",
        "excluded",
        "note",
    ]

    enrollment_id = fields.Many2one(
        string="Enrollment",
        comodel_name="school_enrollment",
        required=True,
        ondelete="cascade",
        help="Enrollment of the student.",
    )
    student_id = fields.Many2one(
        string="Student",
        comodel_name="school_student",
        related="enrollment_id.student_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Student of the enrollment.",
    )
    category_rule_id = fields.Many2one(
        string="Category Rule",
        comodel_name="school_curriculum_category_rule",
        required=True,
        ondelete="restrict",
        help="Curriculum rule the subject is taken under.",
    )
    subject_id = fields.Many2one(
        string="Subject",
        comodel_name="school_subject",
        required=True,
        ondelete="restrict",
        domain="[('id', 'in', allowed_subject_ids)]",
        help="Subject the student takes.",
    )
    allowed_subject_ids = fields.Many2many(
        string="Allowed Subjects",
        comodel_name="school_subject",
        compute="_compute_allowed_subject_ids",
        compute_sudo=True,
        help="Subjects of the curriculum lines of the category rule.",
    )
    source = fields.Selection(
        string="Source",
        selection=[
            ("religion", "Religion"),
            ("student", "Student"),
            ("school", "School"),
            ("individual", "Individual"),
        ],
        help="Who decided the subject.",
    )
    excluded = fields.Boolean(
        string="Excluded",
        help="The student does not take the subject. It is not counted and "
        "gets no report card or score sheet line. Only for school based "
        "rules that select no minimum.",
    )
    note = fields.Text(
        string="Note",
        groups="ssi_school_academic.school_special_needs_assessment_group",
        help="Note or reference of the assessment behind the choice.",
    )
    study_group_id = fields.Many2one(
        string="Subject Class Group",
        comodel_name="school_study_group",
        ondelete="restrict",
        help="Group in which the student takes the subject.",
    )

    @api.depends(
        "category_rule_id.curriculum_id.line_ids.subject_id",
        "category_rule_id.curriculum_id.line_ids.category_id",
        "category_rule_id.curriculum_id.line_ids.grade_id",
    )
    def _compute_allowed_subject_ids(self):
        """Take the subjects of the lines of the rule."""
        for record in self:
            result = self.env["school_subject"]
            if record.category_rule_id:
                result = record.category_rule_id._get_lines().mapped("subject_id")
            record.allowed_subject_ids = result

    @api.onchange("category_rule_id")
    def onchange_source(self):
        """Take the selection basis of the rule."""
        self.source = self.category_rule_id.selection_basis

    def _check_change_allowed(self, enrollment, rule):
        """Raise when the grade of the enrollment locks the choice.

        The choice is locked when the grade of the enrollment is higher
        than the last grade the rule allows changes in, within the same
        grade type. The automatic copy of the previous term passes.

        :param enrollment: the ``school_enrollment`` of the choice.
        :param rule: the ``school_curriculum_category_rule`` of it.
        :raises UserError: when the choice is locked.
        """
        if self.env.context.get("subject_choice_copy"):
            return
        limit = rule.sudo().change_until_grade_id
        grade = enrollment.sudo().grade_id
        if limit and grade.type_id == limit.type_id and grade.sequence > limit.sequence:
            error_message = (
                _(
                    """
Document: School Enrollment Subject
Context: Change subject choice
Database ID: %s
Problem: The choice cannot be changed after grade %s.
Solution: Keep the choice made in the earlier grade
"""
                )
                % (enrollment.id, limit.display_name)
            )
            raise UserError(error_message)

    def _get_sync_subjects(self):
        """Return the enrollments and subjects that need a sheet sync.

        :return: pairs of enrollment and subjects of open enrollments
        :rtype: dict
        """
        result = {}
        for record in self.filtered(lambda r: r.enrollment_id.state == "open"):
            enrollment = record.enrollment_id
            result[enrollment] = (
                result.get(enrollment, self.env["school_subject"]) | record.subject_id
            )
        return result

    def _sync_score_sheets(self, pairs):
        """Bring the draft score sheets in line with the choices.

        :param dict pairs: enrollment to subjects, see
            ``_get_sync_subjects``.
        :return: nothing
        """
        for enrollment, subjects in pairs.items():
            enrollment._sync_subject_score_sheet_line(subjects)

    @api.model_create_multi
    def create(self, vals_list):
        """Create choices, honouring the grade lock and the sheets.

        :param list vals_list: values of the choices to create.
        :return: the new choices.
        :rtype: recordset of ``school_enrollment_subject``
        """
        for vals in vals_list:
            rule = self.env["school_curriculum_category_rule"].browse(
                vals.get("category_rule_id")
            )
            enrollment = self.env["school_enrollment"].browse(vals.get("enrollment_id"))
            self._check_change_allowed(enrollment, rule)
            vals.setdefault("source", rule.sudo().selection_basis)
        records = super().create(vals_list)
        records._sync_score_sheets(records._get_sync_subjects())
        return records

    def write(self, vals):
        """Write choices, honouring the grade lock and the sheets.

        :param dict vals: values to write.
        :return: True
        :rtype: bool
        """
        if any(name in vals for name in self._choice_fields):
            for record in self:
                record._check_change_allowed(
                    record.enrollment_id, record.category_rule_id
                )
        before = self._get_sync_subjects()
        result = super().write(vals)
        after = self._get_sync_subjects()
        for enrollment, subjects in after.items():
            before[enrollment] = before.get(enrollment, subjects) | subjects
        self._sync_score_sheets(before)
        return result

    def unlink(self):
        """Delete choices, except those of school based rules.

        :return: True
        :rtype: bool
        :raises UserError: when a choice of a school based rule is
            deleted or the grade locks it.
        """
        for record in self:
            record._check_change_allowed(record.enrollment_id, record.category_rule_id)
            if record.category_rule_id.sudo().selection_basis == "school":
                error_message = (
                    _(
                        """
Document: School Enrollment Subject
Context: Delete subject choice
Database ID: %s
Problem: A school based choice cannot be deleted.
Solution: Exclude it with a note instead
"""
                    )
                    % (record.id,)
                )
                raise UserError(error_message)
        pairs = self._get_sync_subjects()
        result = super().unlink()
        self._sync_score_sheets(pairs)
        return result

    @api.constrains("enrollment_id", "subject_id")
    def _check_unique_subject(self):
        """Check that a subject is chosen once per enrollment.

        :raises ValidationError: when the subject is already chosen.
        """
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("enrollment_id", "=", record.enrollment_id.id),
                ("subject_id", "=", record.subject_id.id),
            ]
            if self.search_count(domain):
                record._raise_choice_error(
                    _("The subject is already chosen for this enrollment."),
                    _("Remove the duplicate row"),
                )

    @api.constrains("excluded", "note", "category_rule_id")
    def _check_excluded(self):
        """Check when a choice may be excluded.

        Only a school based rule without a minimum can be excluded, and
        only by a member of the special needs assessment data group, who
        has to write a note.

        :raises ValidationError: when the exclusion is not allowed.
        """
        group = "ssi_school_academic.school_special_needs_assessment_group"
        for record in self.filtered("excluded"):
            rule = record.category_rule_id.sudo()
            if rule.selection_basis != "school" or rule.min_select != 0:
                record._raise_choice_error(
                    _(
                        "Only a choice of a school based rule without a minimum "
                        "can be excluded."
                    ),
                    _("Leave the choice included"),
                )
            if not self.env.user.has_group(group):
                record._raise_choice_error(
                    _("You are not allowed to exclude a subject."),
                    _("Ask a member of the special needs assessment data group"),
                )
            if not record.note:
                record._raise_choice_error(
                    _("An excluded choice needs a note."),
                    _("Write the reason in the note"),
                )

    @api.constrains("study_group_id", "subject_id", "enrollment_id")
    def _check_study_group_member(self):
        """Check that the member fits its subject class group.

        :raises ValidationError: when the enrollment is not open or not
            of the school, term and grade of the group, or the subject
            differs from the subject of the group.
        """
        for record in self.filtered("study_group_id"):
            group = record.study_group_id
            enrollment = record.enrollment_id
            if (
                enrollment.state != "open"
                or enrollment.school_id != group.school_id
                or enrollment.academic_term_id != group.academic_term_id
                or enrollment.grade_id != group.grade_id
                or record.subject_id != group.subject_id
            ):
                record._raise_choice_error(
                    _(
                        "A member needs an open enrollment of the school, term "
                        "and grade of the group, and the subject of the group."
                    ),
                    _("Choose a matching student"),
                )

    def _raise_choice_error(self, problem, solution):
        """Raise the error of an invalid subject choice.

        :param str problem: translated sentence saying what is wrong.
        :param str solution: translated sentence saying how to fix it.
        :raises ValidationError: always.
        """
        self.ensure_one()
        error_message = (
            _(
                """
Document: School Enrollment Subject
Context: Save subject choice
Database ID: %s
Problem: %s
Solution: %s
"""
            )
            % (self.id, problem, solution)
        )
        raise ValidationError(error_message)
