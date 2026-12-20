# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0, HttpCase does not set up
# cls.env in setUpClass, so fixtures written there would fail with
# AttributeError before the browser even starts.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolReportCardHealth(HttpSavepointCase):
    """Tour tests for the ``school_report_card`` health delta."""

    @classmethod
    def setUpClass(cls):
        """Create a draft report card of a student with a done examination.

        The report card type ticks Show Health Data and the report card
        has no line, because the health section is filled by Compute
        Scores whatever the subject lines are. The examination scores a
        choice aspect and a numeric aspect, carries a note, and is made
        done through its own workflow.
        """
        super().setUpClass()
        cls.admin = cls.env.ref("base.user_admin")
        enrollment = cls._create_enrollment()
        component = cls.env["school_score_component"].create(
            {
                "name": "TOUR ARH Daily Test 1",
                "code": "/",
                "category": "daily_test",
                "sequence": 10,
            }
        )
        report_type = cls.env["school_report_card_type"].create(
            {
                "name": "TOUR ARH Type",
                "code": "/",
                "term_type": "mid_term",
                "average_weight": 100.0,
                "average_component_ids": [(6, 0, [component.id])],
                "show_health_data": True,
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
        cls._create_examination(enrollment.student_id)

    @classmethod
    def _create_enrollment(cls):
        """Create an opened enrollment of a new student.

        :return: the opened ``school_enrollment``
        """
        grade_type = cls.env["school_grade_type"].create(
            {"name": "TOUR ARH Grade Type", "code": "/"}
        )
        school = cls.env["school"].create(
            {"name": "TOUR ARH School", "code": "/", "grade_type_id": grade_type.id}
        )
        year = cls.env["school_academic_year"].create(
            {
                "name": "TOUR ARH Year",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        term = cls.env["school_academic_term"].create(
            {
                "name": "TOUR ARH Term",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )
        grade = cls.env["school_grade"].create(
            {"name": "TOUR ARH Grade", "code": "/", "type_id": grade_type.id}
        )
        grade_class = cls.env["school_grade_class"].create(
            {
                "name": "TOUR ARH Class",
                "code": "/",
                "school_id": school.id,
                "grade_id": grade.id,
            }
        )
        contact = cls.env["res.partner"].create({"name": "TOUR ARH Contact"})
        student = cls.env["school_student"].create(
            {
                "name": "TOUR ARH Student",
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
        opened = enrollment.with_user(cls.admin).with_context(bypass_policy_check=True)
        opened.action_confirm()
        opened.invalidate_cache()
        opened.action_approve_approval()
        opened.invalidate_cache()
        return enrollment

    @classmethod
    def _create_examination(cls, student):
        """Create a done health examination of the student.

        :param student: the ``school_student`` who is examined
        :return: nothing
        """
        teeth = cls.env.ref("ssi_school_health_examination.school_health_aspect_teeth")
        good = cls.env.ref(
            "ssi_school_health_examination.school_health_aspect_teeth_good"
        )
        weight = cls.env.ref(
            "ssi_school_health_examination.school_health_aspect_weight"
        )
        examination = cls.env["school_health_examination"].create(
            {
                "date": "2026-06-01",
                "student_id": student.id,
                "note": "TOUR ARH note",
                "score_ids": [
                    (0, 0, {"aspect_id": teeth.id, "value_id": good.id}),
                    (0, 0, {"aspect_id": weight.id, "value_numeric": 18.5}),
                ],
            }
        )
        examination = examination.with_user(cls.admin).with_context(
            bypass_policy_check=True
        )
        examination.action_confirm()
        examination.invalidate_cache()
        examination.action_approve_approval()
        examination.invalidate_cache()

    def test_compute_scores(self):
        """Run the delta tour for Compute Scores of the report card.

        IK: docs/school_report_card/03-compute-scores.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_health_school_report_card_compute_scores",
            login="admin",
        )
