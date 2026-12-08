# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0, HttpCase does not set up
# cls.env in setUpClass, so fixtures written there would fail with
# AttributeError before the browser even starts.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolReportCardExtracurricular(HttpSavepointCase):
    """Tour tests for the ``school_report_card`` extracurricular delta."""

    @classmethod
    def setUpClass(cls):
        """Create a draft report card of a student with a coached activity.

        The student has one open participation with a predicate and a
        coach note in the term of the report card, and a second open
        participation of an activity that uses letter grades, graded with
        a letter grade. The participations are
        written in its open state directly: its own workflow belongs to
        ``ssi_school_extracurricular`` and is not what this tour checks.
        The report card has no line, because the extracurricular tab is
        filled by Compute Scores whatever the subject lines are.
        """
        super().setUpClass()
        cls.admin = cls.env.ref("base.user_admin")
        grade_type = cls.env["school_grade_type"].create(
            {"name": "TOUR ACE Grade Type", "code": "/"}
        )
        school = cls.env["school"].create(
            {"name": "TOUR ACE School", "code": "/", "grade_type_id": grade_type.id}
        )
        year = cls.env["school_academic_year"].create(
            {
                "name": "TOUR ACE Year",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        term = cls.env["school_academic_term"].create(
            {
                "name": "TOUR ACE Term",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )
        grade = cls.env["school_grade"].create(
            {"name": "TOUR ACE Grade", "code": "/", "type_id": grade_type.id}
        )
        grade_class = cls.env["school_grade_class"].create(
            {
                "name": "TOUR ACE Class",
                "code": "/",
                "school_id": school.id,
                "grade_id": grade.id,
            }
        )
        contact = cls.env["res.partner"].create({"name": "TOUR ACE Contact"})
        student = cls.env["school_student"].create(
            {
                "name": "TOUR ACE Student",
                "code": "/",
                "contact_id": contact.id,
                "school_id": school.id,
            }
        )
        enrollment = cls.env["school_enrollment"].create(
            {
                "academic_year_id": year.id,
                "academic_term_id": term.id,
                "school_id": school.id,
                "grade_id": grade.id,
                "grade_class_id": grade_class.id,
                "student_id": student.id,
                "currency_id": cls.env.company.currency_id.id,
            }
        )
        enrollment = enrollment.with_user(cls.admin).with_context(
            bypass_policy_check=True
        )
        enrollment.action_confirm()
        enrollment.invalidate_cache()
        enrollment.action_approve_approval()
        enrollment.invalidate_cache()
        component = cls.env["school_score_component"].create(
            {
                "name": "TOUR ACE Daily Test 1",
                "code": "/",
                "category": "daily_test",
                "sequence": 10,
            }
        )
        report_type = cls.env["school_report_card_type"].create(
            {
                "name": "TOUR ACE Type",
                "code": "/",
                "term_type": "mid_term",
                "average_weight": 100.0,
                "average_component_ids": [(6, 0, [component.id])],
            }
        )
        cls.env["school_report_card"].create(
            {
                "enrollment_id": enrollment.id,
                "type_id": report_type.id,
                "print_date": "2026-12-20",
                "user_id": cls.admin.id,
            }
        )
        cls._create_participation(school, year, term, student, enrollment)
        cls._create_letter_grade_participation(school, year, term, student, enrollment)

    @classmethod
    def _create_participation(cls, school, year, term, student, enrollment):
        """Create an open, assessed participation of the student.

        :param school: the ``school`` record
        :param year: the ``school_academic_year`` of the offering
        :param term: the ``school_academic_term`` of the offering
        :param student: the ``school_student`` joining the activity
        :param enrollment: the opened ``school_enrollment`` of the student
        :return: nothing
        """
        category = cls.env["school_extracurricular_category"].create(
            {"name": "TOUR ACE Category", "code": "TOURACE-CAT"}
        )
        extracurricular = cls.env["school_extracurricular"].create(
            {
                "name": "TOUR ACE Club",
                "code": "TOURACE-EXT",
                "category_id": category.id,
                "school_id": school.id,
            }
        )
        employee = cls.env["hr.employee"].create({"name": "TOUR ACE Coach Employee"})
        teacher = cls.env["school_teacher"].create(
            {"name": "TOUR ACE Coach", "code": "/", "employee_id": employee.id}
        )
        product = cls.env["product.product"].create({"name": "TOUR ACE Fee"})
        offering = cls.env["school_extracurricular_offering"].create(
            {
                "extracurricular_id": extracurricular.id,
                "academic_year_id": year.id,
                "academic_term_id": term.id,
                "teacher_id": teacher.id,
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "product_id": product.id,
                "price_unit": 0.0,
            }
        )
        cls.env["school_extracurricular_participant"].create(
            {
                "offering_id": offering.id,
                "student_id": student.id,
                "enrollment_id": enrollment.id,
                "billing_mode": "free",
                "product_id": product.id,
                "uom_quantity": 1.0,
                "price_unit": 0.0,
                "state": "open",
                "predicate": "very_good",
                "note": "Keen",
            }
        )

    @classmethod
    def _create_letter_grade_participation(
        cls, school, year, term, student, enrollment
    ):
        """Create an open participation graded with a letter grade.

        The activity turned Letter Grade on and the coach picked a line of
        its letter grade table, plus one grade for a sub-criterion.

        :param school: the ``school`` record
        :param year: the ``school_academic_year`` of the offering
        :param term: the ``school_academic_term`` of the offering
        :param student: the ``school_student`` joining the activity
        :param enrollment: the opened ``school_enrollment`` of the student
        :return: nothing
        """
        table = cls.env["school_score_predicate"].create(
            {
                "name": "TOUR ACE Letter Table",
                "code": "/",
                "usage": "special",
                "line_ids": [
                    (
                        0,
                        0,
                        {
                            "name": "TOUR ACE Alpha",
                            "description": "Excellent",
                            "min_score": 90.0,
                        },
                    ),
                ],
            }
        )
        alpha = table.line_ids[0]
        category = cls.env["school_extracurricular_category"].search(
            [("code", "=", "TOURACE-CAT")], limit=1
        )
        extracurricular = cls.env["school_extracurricular"].create(
            {
                "name": "TOUR ACE Speaking",
                "code": "TOURACE-SPK",
                "category_id": category.id,
                "school_id": school.id,
                "use_letter_grade": True,
                "predicate_id": table.id,
                "criterion_ids": [(0, 0, {"name": "TOUR ACE Fluency", "sequence": 10})],
            }
        )
        employee = cls.env["hr.employee"].create(
            {"name": "TOUR ACE Speaking Coach Employee"}
        )
        teacher = cls.env["school_teacher"].create(
            {"name": "TOUR ACE Speaking Coach", "code": "/", "employee_id": employee.id}
        )
        product = cls.env["product.product"].create({"name": "TOUR ACE Speaking Fee"})
        offering = cls.env["school_extracurricular_offering"].create(
            {
                "extracurricular_id": extracurricular.id,
                "academic_year_id": year.id,
                "academic_term_id": term.id,
                "teacher_id": teacher.id,
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "product_id": product.id,
                "price_unit": 0.0,
            }
        )
        cls.env["school_extracurricular_participant"].create(
            {
                "offering_id": offering.id,
                "student_id": student.id,
                "enrollment_id": enrollment.id,
                "billing_mode": "free",
                "product_id": product.id,
                "uom_quantity": 1.0,
                "price_unit": 0.0,
                "state": "open",
                "predicate_line_id": alpha.id,
                "criterion_line_ids": [
                    (
                        0,
                        0,
                        {
                            "criterion_id": extracurricular.criterion_ids[0].id,
                            "predicate_line_id": alpha.id,
                        },
                    )
                ],
            }
        )

    def test_compute_scores(self):
        """Run the delta tour for Compute Scores of the report card.

        IK: docs/school_report_card/03-compute-scores.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_extracurricular_school_report_card_compute_scores",
            login="admin",
        )
