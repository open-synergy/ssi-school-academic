# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0, HttpCase does not set up
# cls.env in setUpClass, so fixtures written there would fail with
# AttributeError before the browser even starts.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolCoCurricularAssessment(HttpSavepointCase):
    """Tour tests for the ``school_co_curricular_assessment`` work instructions."""

    @classmethod
    def setUpClass(cls):
        """Create the master data and assessments required by the tours.

        One open homeroom with one open enrollment is shared by every
        scenario. The unique key of a live assessment is its homeroom,
        term type and co-curricular module, so every scenario owns a
        dedicated module (suffixed CREATE, GENERATE, CONFIRM, APPROVE,
        REJECT, CANCEL, ENTER, TBLSCORES, PHOTO, TEACHERS). No suffix is a prefix of
        another, so the list always shows one uniquely named row per
        scenario.
        """
        super().setUpClass()
        cls.admin = cls.env.ref("base.user_admin")
        grade_type = cls.env["school_grade_type"].create(
            {"name": "TOUR SCA Grade Type", "code": "/"}
        )
        school = cls.env["school"].create(
            {"name": "TOUR SCA School", "code": "/", "grade_type_id": grade_type.id}
        )
        year = cls.env["school_academic_year"].create(
            {
                "name": "TOUR SCA Year",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        cls.term = cls.env["school_academic_term"].create(
            {
                "name": "TOUR SCA Term",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )
        cls.grade = cls.env["school_grade"].create(
            {"name": "TOUR SCA Grade", "code": "/", "type_id": grade_type.id}
        )
        cls.grade_class = cls.env["school_grade_class"].create(
            {
                "name": "TOUR SCA Class",
                "code": "/",
                "school_id": school.id,
                "grade_id": cls.grade.id,
            }
        )
        # The number is assigned by hand so the tour can pick this record
        # from the Homeroom m2o dropdown by typing predictable text; the
        # number is kept when the homeroom opens.
        cls.homeroom = cls.env["school_homeroom"].create(
            {
                "name": "TOUR-SCA-HR-001",
                "academic_year_id": year.id,
                "academic_term_id": cls.term.id,
                "school_id": school.id,
                "grade_id": cls.grade.id,
                "grade_class_id": cls.grade_class.id,
            }
        )
        cls._advance(cls.homeroom)
        cls._create_open_enrollment(school, year)
        # ``global_use`` makes the reason selectable on every document;
        # without it the wizard radio does not offer the reason.
        cls.env["base.cancel_reason"].create(
            {
                "name": "TOUR SCA Cancel Reason",
                "code": "TOURSCACR",
                "global_use": True,
            }
        )

        # ── Create tour: only the module exists ──
        cls._create_module("CREATE")

        # ── Generate Lines tour: a Draft assessment without lines ──
        cls._create_assessment("GENERATE")

        # ── Confirm tour: a Draft assessment ──
        cls._create_assessment("CONFIRM")

        # ── Approve tour: an assessment Waiting for Approval ──
        cls._confirm(cls._create_assessment("APPROVE"))

        # ── Reject tour: an assessment Waiting for Approval ──
        cls._confirm(cls._create_assessment("REJECT"))

        # ── Cancel tour: a Draft assessment ──
        cls._create_assessment("CANCEL")

        # ── Enter Predicates tour: a Draft assessment with its lines ──
        # The matrix only shows a cell where a score line exists, so
        # the lines are generated here, not by the tour.
        cls._create_assessment("ENTER").action_generate_lines()

        # ── Enter Table Predicates tour: a module with a predicate table ──
        # Only the table lines exist; the tour picks one of them.
        table = cls.env["school_score_predicate"].create(
            {
                "name": "TOUR SCA Predicate",
                "code": "/",
                "usage": "special",
                "line_ids": [
                    (0, 0, {"name": "BSB", "min_score": 90.0}),
                    (0, 0, {"name": "MB", "min_score": 0.0}),
                ],
            }
        )
        assessment = cls._create_assessment("TBLSCORES")
        assessment.co_curricular_id.predicate_id = table
        assessment.action_generate_lines()

        # ── Fill Activity Photos tour: a Draft assessment with its rows ──
        # The Activity Photos tab only shows when a report card type of the
        # term type and the grade has photo slots, and the student rows are
        # made by Generate Lines, so both are made here, not by the tour.
        cls.env["school_report_card_type"].create(
            {
                "name": "TOUR SCA Photo Type",
                "code": "/",
                "term_type": "mid_term",
                "assessment_mode": "narrative",
                "average_weight": 0.0,
                "photo_slot_count": 2,
                "grade_ids": [(6, 0, [cls.grade.id])],
            }
        )
        cls._create_assessment("PHOTO").action_generate_lines()

        # ── Assign Teachers tour: a Draft assessment and two teachers ──
        cls._create_teacher("TOUR SCA Facilitator")
        cls._create_teacher("TOUR SCA Coordinator")
        cls._create_assessment("TEACHERS")

    @classmethod
    def _create_teacher(cls, name):
        """Create a teacher with its employee and home address.

        :param str name: name of the teacher
        :return: the new ``school_teacher`` record
        """
        address = cls.env["res.partner"].create({"name": "%s Address" % name})
        employee = cls.env["hr.employee"].create(
            {"name": name, "address_home_id": address.id}
        )
        return cls.env["school_teacher"].create(
            {"name": name, "code": "/", "employee_id": employee.id}
        )

    @classmethod
    def _advance(cls, record):
        """Confirm and approve a record through its workflow actions.

        :param record: the record to open or finish
        :return: nothing
        """
        record = record.with_user(cls.admin).with_context(bypass_policy_check=True)
        record.action_confirm()
        record.invalidate_cache()
        record.action_approve_approval()
        record.invalidate_cache()

    @classmethod
    def _create_open_enrollment(cls, school, year):
        """Create a student and open its enrollment in the homeroom.

        :param school: the ``school`` record of the student
        :param year: the ``school_academic_year`` of the enrollment
        :return: the opened ``school_enrollment`` record
        """
        contact = cls.env["res.partner"].create({"name": "TOUR SCA Contact"})
        student = cls.env["school_student"].create(
            {
                "name": "TOUR SCA Student",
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
                "homeroom_id": cls.homeroom.id,
                "student_id": student.id,
                "currency_id": cls.env.company.currency_id.id,
            }
        )
        cls._advance(enrollment)
        return enrollment

    @classmethod
    def _create_module(cls, suffix):
        """Create the dedicated co-curricular module of a scenario.

        :param suffix: scenario name appended to the module name
        :return: the new ``school_co_curricular`` record
        """
        return cls.env["school_co_curricular"].create(
            {
                "name": "TOUR SCA Module %s" % suffix,
                "code": "/",
                "theme": "TOUR SCA Theme",
                "grade_id": cls.grade.id,
                "academic_term_id": cls.term.id,
                "term_type": "mid_term",
            }
        )

    @classmethod
    def _create_assessment(cls, suffix):
        """Create a Draft assessment for the module of a scenario.

        :param suffix: scenario name appended to the module name
        :return: the new ``school_co_curricular_assessment`` record
        """
        module = cls._create_module(suffix)
        return cls.env["school_co_curricular_assessment"].create(
            {
                "homeroom_id": cls.homeroom.id,
                "term_type": "mid_term",
                "co_curricular_id": module.id,
                "date": "2026-12-10",
                "user_id": cls.admin.id,
            }
        )

    @classmethod
    def _confirm(cls, assessment):
        """Move an assessment to Waiting for Approval through its action.

        :param assessment: the assessment to confirm
        :return: nothing
        """
        assessment = assessment.with_user(cls.admin)
        assessment.action_confirm()
        assessment.invalidate_cache()

    def test_create(self):
        """Run the create tour for ``school_co_curricular_assessment``.

        IK: docs/school_co_curricular_assessment/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_co_curricular_assessment_create",
            login="admin",
        )

    def test_generate_lines(self):
        """Run the generate lines tour for ``school_co_curricular_assessment``.

        IK: docs/school_co_curricular_assessment/02-generate-lines.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_co_curricular_assessment_generate_lines",
            login="admin",
        )

    def test_confirm(self):
        """Run the confirm tour for ``school_co_curricular_assessment``.

        IK: docs/school_co_curricular_assessment/03-confirm.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_co_curricular_assessment_confirm",
            login="admin",
        )

    def test_approve(self):
        """Run the approve tour for ``school_co_curricular_assessment``.

        IK: docs/school_co_curricular_assessment/04-approve.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_co_curricular_assessment_approve",
            login="admin",
        )

    def test_reject(self):
        """Run the reject tour for ``school_co_curricular_assessment``.

        IK: docs/school_co_curricular_assessment/05-reject.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_co_curricular_assessment_reject",
            login="admin",
        )

    def test_cancel(self):
        """Run the cancel tour for ``school_co_curricular_assessment``.

        IK: docs/school_co_curricular_assessment/06-cancel.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_co_curricular_assessment_cancel",
            login="admin",
        )

    def test_enter_predicates(self):
        """Run the enter predicates tour for the assessment.

        IK: docs/school_co_curricular_assessment/07-enter-predicates.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_co_curricular_assessment_enter_predicates",
            login="admin",
        )

    def test_enter_table_predicates(self):
        """Run the enter table predicates tour for the assessment.

        IK: docs/school_co_curricular_assessment/08-enter-table-predicates.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_co_curricular_assessment_enter_table_predicates",
            login="admin",
        )

    def test_fill_activity_photos(self):
        """Run the fill activity photos tour for the assessment.

        IK: docs/school_co_curricular_assessment/09-fill-activity-photos.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_co_curricular_assessment_fill_activity_photos",
            login="admin",
        )

    def test_assign_teachers(self):
        """Run the assign teachers tour for the assessment.

        IK: docs/school_co_curricular_assessment/10-assign-teachers.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_co_curricular_assessment_assign_teachers",
            login="admin",
        )
