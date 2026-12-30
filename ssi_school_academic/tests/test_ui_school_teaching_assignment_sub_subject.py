# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase: in 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``.
from odoo.tests import HttpSavepointCase, tagged

from .common import SubSubjectReportCardFixture


@tagged("post_install", "-at_install")
class TestUiSchoolTeachingAssignmentSubSubject(
    SubSubjectReportCardFixture, HttpSavepointCase
):
    """Tour test of the score sheets of two sub subject teachers."""

    @classmethod
    def setUpClass(cls):
        """Create two open assignments without a live score sheet.

        Pre-Condition IK: the assignments of the teachers of the two
        sub subjects are On Progress and each teacher has a user.
        Opening them already made the score sheets, which are
        cancelled so that the tour can generate them again.
        """
        super().setUpClass()
        env = cls.env
        admin = env.ref("base.user_admin")
        structure = cls._create_school_structure(env, "TOUR SSG")
        homeroom = env["school_homeroom"].create(
            {
                "academic_year_id": structure["year"].id,
                "academic_term_id": structure["term"].id,
                "school_id": structure["school"].id,
                "grade_id": structure["grade"].id,
                "grade_class_id": structure["grade_class"].id,
            }
        )
        assignments = env["school_teaching_assignment"]
        for number, sub_subject in enumerate(structure["sub_subjects"], start=1):
            teacher = cls._create_sheet_teacher(env, "TOUR SSG%s" % number)
            teacher.employee_id.user_id = env["res.users"].create(
                {
                    "name": "TOUR SSG User %s" % number,
                    "login": "tour_ssg_user_%s" % number,
                }
            )
            assignment = env["school_teaching_assignment"].create(
                {
                    "teacher_id": teacher.id,
                    "academic_term_id": structure["term"].id,
                    "user_id": admin.id,
                }
            )
            env["school_teaching_assignment_line"].create(
                {
                    "assignment_id": assignment.id,
                    "homeroom_id": homeroom.id,
                    "subject_id": structure["subject"].id,
                    "sub_subject_id": sub_subject.id,
                    "role": "main",
                    "weekly_hours": 2,
                }
            )
            assignment = assignment.with_user(admin)
            assignment.action_confirm()
            assignment.invalidate_cache()
            assignment.action_approve_approval()
            assignment.invalidate_cache()
            assignments |= assignment
        sheets = (
            env["school_score_sheet"]
            .sudo()
            .search(
                [
                    (
                        "teaching_assignment_line_id",
                        "in",
                        assignments.mapped("line_ids").ids,
                    )
                ]
            )
        )
        sheets.with_context(bypass_policy_check=True).action_cancel()

    def test_generate_sub_subject_score_sheets(self):
        """Run the generate score sheets tour of two sub subjects.

        IK: docs/school_teaching_assignment/14-generate-sub-subject-score-sheets.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_generate_sub_subject_score_sheets",
            login="admin",
        )
