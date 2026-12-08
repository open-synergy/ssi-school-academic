# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0, HttpCase does not set up
# cls.env in setUpClass, so fixtures written there would fail with
# AttributeError before the browser even starts.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolExtracurricularLetterGrade(HttpSavepointCase):
    """Tour tests for the letter grade delta of the extracurricular."""

    @classmethod
    def setUpClass(cls):
        """Create the letter grade table, two activities and a participant.

        One activity leaves Letter Grade off, and the edit tour turns it
        on. The other one has it on, with an open participation of a
        student, and the assess tour grades that participation. The
        participation is written in its open state directly: its own
        workflow belongs to ``ssi_school_extracurricular`` and is not what
        these tours check.
        """
        super().setUpClass()
        cls.admin = cls.env.ref("base.user_admin")
        grade_type = cls.env["school_grade_type"].create(
            {"name": "TOURELG-GRADE-TYPE", "code": "/"}
        )
        school = cls.env["school"].create(
            {"name": "TOURELG-SCHOOL", "code": "/", "grade_type_id": grade_type.id}
        )
        year = cls.env["school_academic_year"].create(
            {
                "name": "TOURELG-YEAR",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        term = cls.env["school_academic_term"].create(
            {
                "name": "TOURELG-TERM",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )
        grade = cls.env["school_grade"].create(
            {"name": "TOURELG-GRADE", "code": "/", "type_id": grade_type.id}
        )
        grade_class = cls.env["school_grade_class"].create(
            {
                "name": "TOURELG-CLASS",
                "code": "/",
                "school_id": school.id,
                "grade_id": grade.id,
            }
        )
        contact = cls.env["res.partner"].create({"name": "TOURELG-STUDENT"})
        student = cls.env["school_student"].create(
            {
                "name": "TOURELG-STUDENT",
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
        cls.table = cls.env["school_score_predicate"].create(
            {
                "name": "TOURELG-TABLE",
                "code": "/",
                "usage": "special",
                "line_ids": [
                    (
                        0,
                        0,
                        {
                            "name": "TOURELG-ALPHA",
                            "description": "Excellent",
                            "min_score": 90.0,
                        },
                    ),
                    (
                        0,
                        0,
                        {
                            "name": "TOURELG-BETA",
                            "description": "Good",
                            "min_score": 75.0,
                        },
                    ),
                ],
            }
        )
        category = cls.env["school_extracurricular_category"].create(
            {"name": "TOURELG-CATEGORY", "code": "TOURELG-CAT"}
        )
        cls.extracurricular_edit = cls.env["school_extracurricular"].create(
            {
                "name": "TOURELG-EDIT-CLUB",
                "code": "TOURELG-EDIT",
                "category_id": category.id,
                "school_id": school.id,
            }
        )
        cls.extracurricular_assess = cls.env["school_extracurricular"].create(
            {
                "name": "TOURELG-ASSESS-CLUB",
                "code": "TOURELG-ASSESS",
                "category_id": category.id,
                "school_id": school.id,
                "use_letter_grade": True,
                "predicate_id": cls.table.id,
                "criterion_ids": [(0, 0, {"name": "TOURELG-FLUENCY", "sequence": 10})],
            }
        )
        employee = cls.env["hr.employee"].create({"name": "TOURELG-COACH-EMPLOYEE"})
        teacher = cls.env["school_teacher"].create(
            {"name": "TOURELG-COACH", "code": "/", "employee_id": employee.id}
        )
        product = cls.env["product.product"].create({"name": "TOURELG-FEE"})
        offering = cls.env["school_extracurricular_offering"].create(
            {
                "extracurricular_id": cls.extracurricular_assess.id,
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
            }
        )

    def test_edit(self):
        """Run the delta tour for editing an extracurricular.

        IK: docs/school_extracurricular/02-edit.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_extracurricular_school_extracurricular_edit",
            login="admin",
        )

    def test_assess_participants(self):
        """Run the delta tour for assessing the participants of an offering.

        IK: docs/school_extracurricular_offering/15-assess-participants.md
        """
        tour_name = (
            "ssi_school_academic_extracurricular_"
            "school_extracurricular_offering_assess_participants"
        )
        self.start_tour("/web", tour_name, login="admin")
