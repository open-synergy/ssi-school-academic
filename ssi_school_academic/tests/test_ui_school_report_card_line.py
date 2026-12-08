# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0, HttpCase does not set up
# cls.env in setUpClass, so fixtures written there would fail with
# AttributeError before the browser even starts.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolReportCardLine(HttpSavepointCase):
    """Tour tests for the ``school_report_card_line`` work instructions."""

    @classmethod
    def _run_transition(cls, record, method):
        """Advance a fixture document through one workflow method.

        The policy fields guarding each button are computed against the
        state written by the previous transition, so the cache is
        dropped before every call.

        :param record: the document to advance
        :param method: name of the workflow method, e.g.
            ``"action_confirm"``
        """
        record.invalidate_cache()
        getattr(record.with_user(cls.admin), method)()
        record.invalidate_cache()

    @classmethod
    def setUpClass(cls):
        """Create the draft report card line the teacher enters.

        Pre-Condition IK: a draft Report Card has a line of a direct
        input Subject, and an open Teaching Assignment lists the user as
        the main teacher of that Subject in the homeroom of the student.
        ``base.user_admin`` is the user of the teacher and is added to
        the Subject Teacher group, which the menu requires.
        """
        super().setUpClass()
        env = cls.env
        cls.admin = env.ref("base.user_admin")
        cls.admin.write(
            {
                "groups_id": [
                    (
                        4,
                        env.ref(
                            "ssi_school_academic.school_report_card_subject_teacher_group"
                        ).id,
                    )
                ]
            }
        )
        grade_type = env["school_grade_type"].create(
            {"name": "TOUR Entry Grade Type", "code": "/"}
        )
        school = env["school"].create(
            {"name": "TOUR Entry School", "code": "/", "grade_type_id": grade_type.id}
        )
        year = env["school_academic_year"].create(
            {
                "name": "TOUR Entry Year",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        term = env["school_academic_term"].create(
            {
                "name": "TOUR Entry Term",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )
        grade = env["school_grade"].create(
            {"name": "TOUR Entry Grade", "code": "/", "type_id": grade_type.id}
        )
        grade_class = env["school_grade_class"].create(
            {
                "name": "TOUR Entry Class",
                "code": "/",
                "school_id": school.id,
                "grade_id": grade.id,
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
        table = env["school_score_predicate"].create(
            {
                "name": "TOUR Entry Special Table",
                "code": "/",
                "usage": "special",
                "line_ids": [
                    (0, 0, {"name": "TOUR Entry Top", "min_score": 80.0}),
                    (0, 0, {"name": "TOUR Entry Base", "min_score": 0.0}),
                ],
            }
        )
        subject = env["school_subject"].create(
            {
                "name": "TOUR Entry Subject",
                "code": "/",
                "direct_input": True,
                "predicate_id": table.id,
                "grade_ids": [(6, 0, [grade.id])],
                "description_template_ids": [
                    (
                        0,
                        0,
                        {
                            "predicate_line_id": table.line_ids[0].id,
                            "description": "{nickname} is very good.",
                        },
                    )
                ],
            }
        )
        contact = env["res.partner"].create(
            {"name": "TOUR Entry Contact", "nickname": "TOUR Dodo"}
        )
        student = env["school_student"].create(
            {
                "name": "TOUR Entry Student",
                "code": "/",
                "contact_id": contact.id,
                "school_id": school.id,
            }
        )
        enrollment = env["school_enrollment"].create(
            {
                "academic_year_id": year.id,
                "academic_term_id": term.id,
                "school_id": school.id,
                "grade_id": grade.id,
                "grade_class_id": grade_class.id,
                "homeroom_id": homeroom.id,
                "student_id": student.id,
                "currency_id": env.company.currency_id.id,
            }
        )
        enrollment = enrollment.with_context(bypass_policy_check=True)
        cls._run_transition(enrollment, "action_confirm")
        cls._run_transition(enrollment, "action_approve_approval")
        component = env["school_score_component"].create(
            {
                "name": "TOUR Entry Daily Test",
                "code": "/",
                "category": "daily_test",
                "sequence": 10,
            }
        )
        report_type = env["school_report_card_type"].create(
            {
                "name": "TOUR Entry Type",
                "code": "/",
                "term_type": "mid_term",
                "average_weight": 100.0,
                "average_component_ids": [(6, 0, [component.id])],
            }
        )
        card = env["school_report_card"].create(
            {
                "enrollment_id": enrollment.id,
                "type_id": report_type.id,
                "print_date": "2026-12-20",
                "user_id": cls.admin.id,
            }
        )
        env["school_report_card_line"].create(
            {"report_card_id": card.id, "subject_id": subject.id}
        )
        # The HR demo data already links ``hr.employee_admin`` to the
        # admin user, and one user can have one employee per company.
        env["hr.employee"].search([("user_id", "=", cls.admin.id)]).write(
            {"user_id": False}
        )
        partner = env["res.partner"].create({"name": "TOUR Entry Teacher Home"})
        employee = env["hr.employee"].create(
            {
                "name": "TOUR Entry Teacher Employee",
                "company_id": env.ref("base.main_company").id,
                "address_home_id": partner.id,
                "user_id": cls.admin.id,
            }
        )
        teacher = env["school_teacher"].create(
            {"name": "TOUR Entry Teacher", "code": "/", "employee_id": employee.id}
        )
        assignment = env["school_teaching_assignment"].create(
            {
                "teacher_id": teacher.id,
                "academic_term_id": term.id,
                "user_id": cls.admin.id,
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
        cls._run_transition(assignment, "action_confirm")
        cls._run_transition(assignment, "action_approve_approval")

    def test_enter_direct_input(self):
        """Run the direct input entry tour for ``school_report_card_line``.

        IK: docs/school_report_card_line/01-enter-direct-input.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_report_card_line_enter_direct_input",
            login="admin",
        )
