# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0, HttpCase does not set up
# cls.env in setUpClass, so fixtures written there would fail with
# AttributeError before the browser even starts.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolSubjectOutcomeObjective(HttpSavepointCase):
    """Tour tests for the ``school_subject_outcome_objective`` IK."""

    @classmethod
    def setUpClass(cls):
        """Create the teacher, the main line and the outcome of the tours.

        Pre-Condition IK: the teacher has a main teaching line, in an
        active assignment, for the subject, the grade and the academic
        term of the learning outcome, and the term is on progress. The
        teacher user is in the score sheet user group, so the tours run
        with the record rule of the teachers. Two objectives exist for
        the edit and the delete tour, and a sub-element of the subject
        and the grade exists for the create tour.
        """
        super().setUpClass()
        env = cls.env
        grade_type = env["school_grade_type"].create(
            {"name": "TOUR SSOO Grade Type", "code": "/"}
        )
        school = env["school"].create(
            {"name": "TOUR SSOO School", "code": "/", "grade_type_id": grade_type.id}
        )
        year = env["school_academic_year"].create(
            {
                "name": "TOUR SSOO Year",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        term = env["school_academic_term"].create(
            {
                "name": "TOUR SSOO Term",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
                "state": "open",
            }
        )
        grade = env["school_grade"].create(
            {"name": "TOUR SSOO Grade", "code": "/", "type_id": grade_type.id}
        )
        grade_class = env["school_grade_class"].create(
            {
                "name": "TOUR SSOO Class",
                "code": "/",
                "school_id": school.id,
                "grade_id": grade.id,
            }
        )
        subject = env["school_subject"].create(
            {
                "name": "TOUR SSOO Subject",
                "code": "/",
                "grade_ids": [(6, 0, [grade.id])],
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
                "name": "TOUR SSOO Teacher User",
                "login": "tour_ssoo_teacher",
                "password": "tour_ssoo_teacher",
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
        partner = env["res.partner"].create({"name": "TOUR SSOO Teacher Home"})
        employee = env["hr.employee"].create(
            {
                "name": "TOUR SSOO Teacher Employee",
                "company_id": env.ref("base.main_company").id,
                "address_home_id": partner.id,
                "user_id": user.id,
            }
        )
        teacher = env["school_teacher"].create(
            {"name": "TOUR SSOO Teacher", "code": "/", "employee_id": employee.id}
        )
        assignment = env["school_teaching_assignment"].create(
            {
                "teacher_id": teacher.id,
                "academic_term_id": term.id,
            }
        )
        env["school_teaching_assignment_line"].create(
            {
                "assignment_id": assignment.id,
                "homeroom_id": homeroom.id,
                "subject_id": subject.id,
                "role": "main",
                "weekly_hours": 2,
            }
        )
        env["school_subject_outcome_objective_group"].create(
            {
                "name": "TOUR SSOO Sub Element",
                "code": "/",
                "subject_id": subject.id,
                "grade_ids": [(6, 0, [grade.id])],
            }
        )
        outcome = env["school_subject_outcome"].create(
            {
                "name": "TOUR SSOO Outcome",
                "code": "/",
                "subject_id": subject.id,
                "grade_id": grade.id,
                "academic_term_id": term.id,
            }
        )
        for code in ("TOUR SSOO TP EDIT", "TOUR SSOO TP DEL"):
            env["school_subject_outcome_objective"].create(
                {
                    "outcome_id": outcome.id,
                    "code": code,
                    "description": "TOUR SSOO original description",
                }
            )

    def test_create(self):
        """Run the create tour for ``school_subject_outcome_objective``.

        IK: docs/school_subject_outcome_objective/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_subject_outcome_objective_create",
            login="tour_ssoo_teacher",
        )

    def test_edit(self):
        """Run the edit tour for ``school_subject_outcome_objective``.

        IK: docs/school_subject_outcome_objective/02-edit.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_subject_outcome_objective_edit",
            login="tour_ssoo_teacher",
        )

    def test_delete(self):
        """Run the delete tour for ``school_subject_outcome_objective``.

        IK: docs/school_subject_outcome_objective/03-delete.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_subject_outcome_objective_delete",
            login="tour_ssoo_teacher",
        )
