# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0, HttpCase does not set up
# cls.env in setUpClass, so fixtures written there would fail with
# AttributeError before the browser even starts.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolScoreSheetStudent(HttpSavepointCase):
    """Tour tests for the student row of the ``school_score_sheet``."""

    @classmethod
    def setUpClass(cls):
        """Create the master data and the two score sheets of the tours.

        The DIRECT sheet belongs to a direct input subject, so its
        student row offers the predicate and the description. The PHOTO
        sheet belongs to a scored subject, and a report card type that
        applies to the grade has two activity photo slots, so its
        student row offers the photos.
        """
        super().setUpClass()
        cls.admin = cls.env.ref("base.user_admin")
        grade_type = cls.env["school_grade_type"].create(
            {"name": "TOUR SSD Grade Type", "code": "/"}
        )
        school = cls.env["school"].create(
            {"name": "TOUR SSD School", "code": "/", "grade_type_id": grade_type.id}
        )
        year = cls.env["school_academic_year"].create(
            {
                "name": "TOUR SSD Year",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        cls.term = cls.env["school_academic_term"].create(
            {
                "name": "TOUR SSD Term",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )
        cls.grade = cls.env["school_grade"].create(
            {"name": "TOUR SSD Grade", "code": "/", "type_id": grade_type.id}
        )
        cls.grade_class = cls.env["school_grade_class"].create(
            {
                "name": "TOUR SSD Class",
                "code": "/",
                "school_id": school.id,
                "grade_id": cls.grade.id,
            }
        )
        partner = cls.env["res.partner"].create({"name": "TOUR SSD Teacher Address"})
        employee = cls.env["hr.employee"].create(
            {
                "name": "TOUR SSD Teacher Employee",
                "company_id": cls.env.ref("base.main_company").id,
                "address_home_id": partner.id,
            }
        )
        cls.teacher = cls.env["school_teacher"].create(
            {"name": "TOUR SSD Teacher", "code": "/", "employee_id": employee.id}
        )
        cls.env["school_score_component"].create(
            {
                "name": "TOUR SSD Daily Test",
                "code": "/",
                "category": "daily_test",
                "sequence": 10,
            }
        )
        cls.env["school_report_card_type"].create(
            {
                "name": "TOUR SSD Type",
                "code": "/",
                "term_type": "mid_term",
                "assessment_mode": "narrative",
                "average_weight": 0.0,
                "photo_slot_count": 2,
                "grade_ids": [(6, 0, [cls.grade.id])],
            }
        )
        cls._create_open_enrollment(school, year)
        cls._create_sheet("DIRECT", direct_input=True)
        cls._create_sheet("PHOTO")

    @classmethod
    def _create_open_enrollment(cls, school, year):
        """Create a student and open its enrollment through its workflow.

        :param school: the ``school`` record of the student
        :param year: the ``school_academic_year`` of the enrollment
        :return: the opened ``school_enrollment`` record
        """
        contact = cls.env["res.partner"].create({"name": "TOUR SSD Contact"})
        student = cls.env["school_student"].create(
            {
                "name": "TOUR SSD Student",
                "code": "/",
                "contact_id": contact.id,
                "school_id": school.id,
            }
        )
        enrollment = cls.env["school_enrollment"].create(
            {
                "academic_year_id": year.id,
                "academic_term_id": cls.term.id,
                "school_id": school.id,
                "grade_id": cls.grade.id,
                "grade_class_id": cls.grade_class.id,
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
        return enrollment

    @classmethod
    def _create_sheet(cls, suffix, direct_input=False):
        """Create a Draft sheet with one student row.

        :param suffix: scenario name appended to the Subject name
        :param bool direct_input: tick Direct Input on the Subject and
            give it a predicate table and a description template
        :return: the new ``school_score_sheet`` record
        """
        values = {
            "name": "TOUR SSD Subject %s" % suffix,
            "code": "/",
            "grade_ids": [(6, 0, [cls.grade.id])],
        }
        if direct_input:
            table = cls.env["school_score_predicate"].create(
                {
                    "name": "TOUR SSD Table",
                    "code": "/",
                    "usage": "special",
                    "line_ids": [(0, 0, {"name": "TOUR SSD Top", "min_score": 0.0})],
                }
            )
            values.update({"direct_input": True, "predicate_id": table.id})
        subject = cls.env["school_subject"].create(values)
        sheet = cls.env["school_score_sheet"].create(
            {
                "academic_term_id": cls.term.id,
                "grade_class_id": cls.grade_class.id,
                "subject_id": subject.id,
                "teacher_id": cls.teacher.id,
                "date": "2026-08-10",
                "user_id": cls.admin.id,
            }
        )
        sheet.with_user(cls.admin).action_generate_lines()
        sheet.invalidate_cache()
        return sheet

    def test_enter_direct_input(self):
        """Run the enter direct input tour for ``school_score_sheet``.

        IK: docs/school_score_sheet/12-enter-direct-input.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_score_sheet_enter_direct_input",
            login="admin",
        )

    def test_fill_activity_photos(self):
        """Run the fill activity photos tour for ``school_score_sheet``.

        IK: docs/school_score_sheet/13-fill-activity-photos.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_score_sheet_fill_activity_photos",
            login="admin",
        )
