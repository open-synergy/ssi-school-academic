# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0, HttpCase does not set up
# cls.env in setUpClass, so fixtures written there would fail with
# AttributeError before the browser even starts.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolAssessmentJournal(HttpSavepointCase):
    """Tour tests for the ``school_assessment_journal`` work instructions."""

    @classmethod
    def setUpClass(cls):
        """Create the master data and journals required by the tours.

        One open homeroom with one open enrollment is shared by every
        scenario. Every scenario owns a journal with a unique topic
        (LOAD, CONFIRM, APPROVE, REJECT, CANCEL, RESTART, PRINT, SUGGEST), so the
        list always shows one uniquely named row per scenario.
        """
        super().setUpClass()
        cls.admin = cls.env.ref("base.user_admin")
        grade_type = cls.env["school_grade_type"].create(
            {"name": "TOUR SAJ Grade Type", "code": "/"}
        )
        school = cls.env["school"].create(
            {"name": "TOUR SAJ School", "code": "/", "grade_type_id": grade_type.id}
        )
        year = cls.env["school_academic_year"].create(
            {
                "name": "TOUR SAJ Year",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        cls.term = cls.env["school_academic_term"].create(
            {
                "name": "TOUR SAJ Term",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )
        cls.grade = cls.env["school_grade"].create(
            {"name": "TOUR SAJ Grade", "code": "/", "type_id": grade_type.id}
        )
        cls.grade_class = cls.env["school_grade_class"].create(
            {
                "name": "TOUR SAJ Class",
                "code": "/",
                "school_id": school.id,
                "grade_id": cls.grade.id,
            }
        )
        partner = cls.env["res.partner"].create({"name": "TOUR SAJ Teacher Address"})
        employee = cls.env["hr.employee"].create(
            {
                "name": "TOUR SAJ Teacher Employee",
                "company_id": cls.env.ref("base.main_company").id,
                "address_home_id": partner.id,
            }
        )
        teacher = cls.env["school_teacher"].create(
            {"name": "TOUR SAJ Teacher", "code": "/", "employee_id": employee.id}
        )
        # The number is assigned by hand so the tour can pick this record
        # from the Homeroom m2o dropdown by typing predictable text; the
        # number is kept when the homeroom opens.
        cls.homeroom = cls.env["school_homeroom"].create(
            {
                "name": "TOUR-SAJ-HR-001",
                "academic_year_id": year.id,
                "academic_term_id": cls.term.id,
                "school_id": school.id,
                "grade_id": cls.grade.id,
                "grade_class_id": cls.grade_class.id,
                "teacher_id": teacher.id,
            }
        )
        cls._advance(cls.homeroom)
        enrollment = cls._create_open_enrollment(school, year)
        # ``global_use`` makes the reason selectable on every document;
        # without it the wizard radio does not offer the reason.
        cls.env["base.cancel_reason"].create(
            {
                "name": "TOUR SAJ Cancel Reason",
                "code": "TOURSAJCR",
                "global_use": True,
            }
        )
        cls._create_journal("LOAD")
        cls._create_journal("CONFIRM")
        cls._confirm(cls._create_journal("APPROVE"))
        cls._confirm(cls._create_journal("REJECT"))
        cls._create_journal("CANCEL")
        rejected = cls._create_journal("RESTART")
        cls._confirm(rejected)
        rejected = rejected.with_user(cls.admin).with_context(bypass_policy_check=True)
        rejected.action_reject_approval()
        rejected.invalidate_cache()
        cls._create_journal("PRINT")
        cls._create_suggestion_journal(enrollment)

    @classmethod
    def _create_suggestion_journal(cls, enrollment):
        """Create the journal of the objective suggestion scenario.

        The journal has one line without a note, and the grade and term
        of the journal have a learning objective with the keyword
        TOURKW.

        :param enrollment: the open enrollment of the line
        :return: nothing
        """
        subject = cls.env["school_subject"].create(
            {"name": "TOUR SAJ Subject", "code": "TOURSAJSB"}
        )
        outcome = cls.env["school_subject_outcome"].create(
            {
                "name": "TOUR SAJ Outcome",
                "code": "/",
                "subject_id": subject.id,
                "grade_id": cls.grade.id,
                "academic_term_id": cls.term.id,
            }
        )
        cls.env["school_subject_outcome_objective"].create(
            {
                "outcome_id": outcome.id,
                "code": "TOURSUGTP",
                "description": "TOUR SAJ Objective",
                "keywords": "TOURKW",
            }
        )
        journal = cls._create_journal("SUGGEST")
        cls.env["school_assessment_journal_line"].create(
            {"journal_id": journal.id, "enrollment_id": enrollment.id}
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
        """Create a student and open its enrollment through its workflow.

        :param school: the ``school`` record of the student
        :param year: the ``school_academic_year`` of the enrollment
        :return: the opened ``school_enrollment`` record
        """
        contact = cls.env["res.partner"].create({"name": "TOUR SAJ Contact"})
        student = cls.env["school_student"].create(
            {
                "name": "TOUR SAJ Student",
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
    def _create_journal(cls, suffix):
        """Create a Draft journal without lines for a scenario.

        :param suffix: scenario name appended to the topic
        :return: the new ``school_assessment_journal`` record
        """
        return cls.env["school_assessment_journal"].create(
            {
                "homeroom_id": cls.homeroom.id,
                "topic": "TOUR SAJ %s" % suffix,
                "date_start": "2026-12-07",
                "date_end": "2026-12-11",
                "user_id": cls.admin.id,
            }
        )

    @classmethod
    def _confirm(cls, journal):
        """Move a journal to Waiting for Approval through its action.

        :param journal: the journal to confirm
        :return: nothing
        """
        journal = journal.with_user(cls.admin)
        journal.action_confirm()
        journal.invalidate_cache()

    def test_create(self):
        """Run the create tour for ``school_assessment_journal``.

        IK: docs/school_assessment_journal/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_assessment_journal_create",
            login="admin",
        )

    def test_load_homeroom_students(self):
        """Run the load homeroom students tour for ``school_assessment_journal``.

        IK: docs/school_assessment_journal/02-load-homeroom-students.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_assessment_journal_load_homeroom_students",
            login="admin",
        )

    def test_confirm(self):
        """Run the confirm tour for ``school_assessment_journal``.

        IK: docs/school_assessment_journal/03-confirm.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_assessment_journal_confirm",
            login="admin",
        )

    def test_approve(self):
        """Run the approve tour for ``school_assessment_journal``.

        IK: docs/school_assessment_journal/04-approve.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_assessment_journal_approve",
            login="admin",
        )

    def test_reject(self):
        """Run the reject tour for ``school_assessment_journal``.

        IK: docs/school_assessment_journal/05-reject.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_assessment_journal_reject",
            login="admin",
        )

    def test_cancel(self):
        """Run the cancel tour for ``school_assessment_journal``.

        IK: docs/school_assessment_journal/06-cancel.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_assessment_journal_cancel",
            login="admin",
        )

    def test_restart(self):
        """Run the restart tour for ``school_assessment_journal``.

        IK: docs/school_assessment_journal/07-restart.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_assessment_journal_restart",
            login="admin",
        )

    def test_print_weekly_report(self):
        """Run the print weekly report tour for ``school_assessment_journal``.

        IK: docs/school_assessment_journal/08-print-weekly-report.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_assessment_journal_print_weekly_report",
            login="admin",
        )

    def test_use_objective_suggestions(self):
        """Run the use objective suggestions tour of the journal.

        IK: docs/school_assessment_journal/09-use-objective-suggestions.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_assessment_journal_use_objective_suggestions",
            login="admin",
        )
