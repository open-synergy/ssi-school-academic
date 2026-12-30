# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0, HttpCase does not set up
# cls.env in setUpClass, so fixtures written there would fail.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolSubjectOutcomeObjectiveSubSubject(HttpSavepointCase):
    """Tour test of the learning objective of a sub subject."""

    @classmethod
    def setUpClass(cls):
        """Create the sub subject teacher and the outcome of the tour.

        Pre-Condition IK: the teacher has a main teaching line of the
        sub subject, in an active assignment, and the academic term is on
        progress. The teacher is in the score sheet user group, so the
        tour runs with the record rule of the teachers.
        """
        super().setUpClass()
        env = cls.env
        grade_type = env["school_grade_type"].create(
            {"name": "TOUR SUBTP Grade Type", "code": "/"}
        )
        school = env["school"].create(
            {"name": "TOUR SUBTP School", "code": "/", "grade_type_id": grade_type.id}
        )
        year = env["school_academic_year"].create(
            {
                "name": "TOUR SUBTP Year",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        term = env["school_academic_term"].create(
            {
                "name": "TOUR SUBTP Term",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
                "state": "open",
            }
        )
        grade = env["school_grade"].create(
            {"name": "TOUR SUBTP Grade", "code": "/", "type_id": grade_type.id}
        )
        grade_class = env["school_grade_class"].create(
            {
                "name": "TOUR SUBTP Class",
                "code": "/",
                "school_id": school.id,
                "grade_id": grade.id,
            }
        )
        subject = env["school_subject"].create(
            {
                "name": "TOUR SUBTP Subject",
                "code": "/",
                "grade_ids": [(6, 0, [grade.id])],
            }
        )
        sub_subject = env["school_sub_subject"].create(
            {
                "name": "TOUR SUBTP Conversation",
                "code": "/",
                "subject_id": subject.id,
            }
        )
        homeroom = env["school_homeroom"].create(
            {
                "academic_year_id": year.id,
                "academic_term_id": term.id,
                "school_id": school.id,
                "grade_id": grade.id,
                "grade_class_id": grade_class.id,
            }
        )
        user = env["res.users"].create(
            {
                "name": "TOUR SUBTP Teacher User",
                "login": "tour_subtp_teacher",
                "password": "tour_subtp_teacher",
                "groups_id": [
                    (
                        6,
                        0,
                        [
                            env.ref("base.group_user").id,
                            env.ref(
                                "ssi_school_academic.school_score_sheet_user_group"
                            ).id,
                        ],
                    )
                ],
            }
        )
        partner = env["res.partner"].create({"name": "TOUR SUBTP Teacher Home"})
        employee = env["hr.employee"].create(
            {
                "name": "TOUR SUBTP Teacher Employee",
                "company_id": env.ref("base.main_company").id,
                "address_home_id": partner.id,
                "user_id": user.id,
            }
        )
        teacher = env["school_teacher"].create(
            {"name": "TOUR SUBTP Teacher", "code": "/", "employee_id": employee.id}
        )
        assignment = env["school_teaching_assignment"].create(
            {"teacher_id": teacher.id, "academic_term_id": term.id}
        )
        env["school_teaching_assignment_line"].create(
            {
                "assignment_id": assignment.id,
                "homeroom_id": homeroom.id,
                "subject_id": subject.id,
                "sub_subject_id": sub_subject.id,
                "role": "main",
                "weekly_hours": 2,
            }
        )
        env["school_subject_outcome"].create(
            {
                "name": "TOUR SUBTP Outcome",
                "code": "/",
                "subject_id": subject.id,
                "grade_id": grade.id,
                "academic_term_id": term.id,
            }
        )

    def test_create_sub_subject_objective(self):
        """Create an objective of a sub subject as its teacher.

        IK: docs/school_subject_outcome_objective/04-create-sub-subject-objective.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_subject_outcome_objective_create_sub_subject_objective",
            login="tour_subtp_teacher",
        )
