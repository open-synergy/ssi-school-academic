# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0, HttpCase does not set up
# cls.env in setUpClass, so fixtures written there would fail with
# AttributeError before the browser even starts.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolTeachingAssignment(HttpSavepointCase):
    """Tour tests for the ``school_teaching_assignment`` work instructions."""

    @classmethod
    def _create_structure(cls, label):
        """Create the school, grade, class and subject of a scenario.

        :param label: short text used in the names of the records
        :return: dict of the created records
        """
        env = cls.env
        grade_type = env["school_grade_type"].create(
            {"name": "TOUR %s Grade Type" % label, "code": "/"}
        )
        school = env["school"].create(
            {
                "name": "TOUR %s School" % label,
                "code": "/",
                "grade_type_id": grade_type.id,
            }
        )
        year = env["school_academic_year"].create(
            {
                "name": "TOUR %s Year" % label,
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        grade = env["school_grade"].create(
            {"name": "TOUR %s Grade" % label, "code": "/", "type_id": grade_type.id}
        )
        grade_class = env["school_grade_class"].create(
            {
                "name": "TOUR %s Class" % label,
                "code": "/",
                "school_id": school.id,
                "grade_id": grade.id,
            }
        )
        subject = env["school_subject"].create(
            {
                "name": "TOUR %s Subject" % label,
                "code": "/",
                "grade_ids": [(6, 0, [grade.id])],
            }
        )
        return {
            "school": school,
            "year": year,
            "grade": grade,
            "grade_class": grade_class,
            "subject": subject,
        }

    @classmethod
    def _create_term(cls, year, name, date_start, date_end):
        """Create an academic term of a year.

        :param year: the ``school_academic_year`` of the term
        :param name: name of the term
        :param date_start: first day of the term, as text
        :param date_end: last day of the term, as text
        :return: the new ``school_academic_term``
        """
        return cls.env["school_academic_term"].create(
            {
                "name": name,
                "code": "/",
                "date_start": date_start,
                "date_end": date_end,
                "year_id": year.id,
            }
        )

    @classmethod
    def _create_homeroom(cls, structure, term):
        """Create a homeroom of the class of a scenario in a term.

        :param structure: dict returned by ``_create_structure``
        :param term: the ``school_academic_term`` of the homeroom
        :return: the new ``school_homeroom``
        """
        return cls.env["school_homeroom"].create(
            {
                "academic_year_id": structure["year"].id,
                "academic_term_id": term.id,
                "school_id": structure["school"].id,
                "grade_id": structure["grade"].id,
                "grade_class_id": structure["grade_class"].id,
            }
        )

    @classmethod
    def _create_teacher(cls, label, with_user=True):
        """Create a teacher, with an employee and optionally a user.

        :param label: short text used in the names of the records
        :param with_user: link the employee to a new user
        :return: the new ``school_teacher``
        """
        env = cls.env
        partner = env["res.partner"].create({"name": "TOUR %s Home" % label})
        values = {
            "name": "TOUR %s Employee" % label,
            "company_id": env.ref("base.main_company").id,
            "address_home_id": partner.id,
        }
        if with_user:
            user = env["res.users"].create(
                {"name": "TOUR %s User" % label, "login": "tour_%s_user" % label}
            )
            values["user_id"] = user.id
        employee = env["hr.employee"].create(values)
        return env["school_teacher"].create(
            {
                "name": "TOUR %s Teacher" % label,
                "code": "/",
                "employee_id": employee.id,
            }
        )

    @classmethod
    def _create_assignment(cls, label, with_user=False):
        """Create one draft assignment with a main line for a single tour.

        Every assignment gets its own structure, term and teacher, so
        that the one assignment per teacher and term rule never links
        two tours. The row of the list is found by the teacher name.

        :param label: short scenario name, e.g. ``"Confirm"``
        :param with_user: give the teacher a user, so that opening the
            assignment makes a draft score sheet
        :return: the new ``school_teaching_assignment``, in draft
        """
        structure = cls._create_structure(label)
        term = cls._create_term(
            structure["year"], "TOUR %s Term" % label, "2026-07-01", "2026-12-31"
        )
        homeroom = cls._create_homeroom(structure, term)
        teacher = cls._create_teacher(label, with_user=with_user)
        header = cls.env["school_teaching_assignment"].create(
            {
                "teacher_id": teacher.id,
                "academic_term_id": term.id,
                "user_id": cls.admin.id,
            }
        )
        cls.env["school_teaching_assignment_line"].create(
            {
                "assignment_id": header.id,
                "homeroom_id": homeroom.id,
                "subject_id": structure["subject"].id,
                "role": "main",
                "weekly_hours": 2,
            }
        )
        return header

    @classmethod
    def _run_transition(cls, assignment, method):
        """Advance a fixture assignment through one workflow method.

        The policy fields guarding each button are computed from
        ``policy.template`` against the state written by the previous
        transition, so the cache is dropped before every call.

        :param assignment: the ``school_teaching_assignment`` to advance
        :param method: name of the workflow method, e.g.
            ``"action_confirm"``
        """
        assignment.invalidate_cache()
        getattr(assignment.with_user(cls.admin), method)()
        assignment.invalidate_cache()

    @classmethod
    def setUpClass(cls):
        """Create the master data and one assignment per tour.

        ``base.user_admin`` belongs to the validator group of
        ``school_teaching_assignment``, so it can run every tour below
        and sees every fixture. Each assignment gets an explicit
        ``user_id`` and its own teacher, term and homeroom.
        """
        super().setUpClass()
        cls.admin = cls.env.ref("base.user_admin")

        # Pre-Condition 01-create.md: the teacher, the term, the
        # homeroom and the subject the tour picks already exist.
        create = cls._create_structure("TA")
        term = cls._create_term(
            create["year"], "TOUR TA Term", "2026-07-01", "2026-12-31"
        )
        cls._create_homeroom(create, term)
        cls._create_teacher("TA", with_user=False)

        # Pre-Condition 03-generate-score-sheets.md: On Progress, with a
        # main line of a teacher who has a user. Opening made the draft
        # score sheet, which is cancelled so the wizard makes one again.
        generate = cls._create_assignment("TG", with_user=True)
        cls._run_transition(generate, "action_confirm")
        cls._run_transition(generate, "action_approve_approval")
        sheets = (
            cls.env["school_score_sheet"]
            .sudo()
            .search([("teaching_assignment_line_id", "in", generate.line_ids.ids)])
        )
        sheets.with_context(bypass_policy_check=True).action_cancel()

        # Pre-Condition 04-copy-from-previous-term.md: two terms, an
        # assignment in the first one that is On Progress, and the
        # homeroom of the same class in both terms.
        copy = cls._create_structure("TC")
        term_a = cls._create_term(
            copy["year"], "TOUR TC Term A", "2026-07-01", "2026-12-31"
        )
        term_b = cls._create_term(
            copy["year"], "TOUR TC Term B", "2027-01-01", "2027-06-30"
        )
        homeroom_a = cls._create_homeroom(copy, term_a)
        cls._create_homeroom(copy, term_b)
        teacher_copy = cls._create_teacher("TC", with_user=False)
        header_copy = cls.env["school_teaching_assignment"].create(
            {
                "teacher_id": teacher_copy.id,
                "academic_term_id": term_a.id,
                "user_id": cls.admin.id,
            }
        )
        cls.env["school_teaching_assignment_line"].create(
            {
                "assignment_id": header_copy.id,
                "homeroom_id": homeroom_a.id,
                "subject_id": copy["subject"].id,
                "role": "main",
                "weekly_hours": 2,
            }
        )
        # Only On Progress and Done assignments are offered by the wizard.
        cls._run_transition(header_copy, "action_confirm")
        cls._run_transition(header_copy, "action_approve_approval")

        # Pre-Condition 05-delete.md: Draft, no score sheet.
        cls._create_assignment("TD")

        # Pre-Condition 06-confirm.md: Draft.
        cls._create_assignment("Confirm")

        # Pre-Condition 07-approve.md and 08-reject.md: Waiting for
        # Approval, with ``admin`` among the active approvers.
        approve = cls._create_assignment("Approve")
        cls._run_transition(approve, "action_confirm")
        reject = cls._create_assignment("Reject")
        cls._run_transition(reject, "action_confirm")

        # Pre-Condition 09-finish.md and 10-terminate.md: On Progress,
        # reached by approving a confirmed assignment.
        finish = cls._create_assignment("Finish")
        cls._run_transition(finish, "action_confirm")
        cls._run_transition(finish, "action_approve_approval")
        terminate = cls._create_assignment("Terminate")
        cls._run_transition(terminate, "action_confirm")
        cls._run_transition(terminate, "action_approve_approval")

        # Pre-Condition 11-cancel.md: a reason exists and is global, so
        # the wizard lists it whatever the demo data holds; the
        # assignment is Draft, one of the states the policy allows.
        cls.cancel_reason = (
            cls.env["base.cancel_reason"]
            .with_user(cls.admin)
            .create(
                {
                    "name": "Tour TA Cancel Reason",
                    "code": "TOURTACR",
                    "global_use": True,
                }
            )
        )
        cls._create_assignment("Cancel")

        # Pre-Condition 10-terminate.md: the same for the termination
        # reason the wizard offers.
        cls.terminate_reason = (
            cls.env["base.terminate_reason"]
            .with_user(cls.admin)
            .create(
                {
                    "name": "Tour TA Terminate Reason",
                    "code": "TOURTATR",
                    "global_use": True,
                }
            )
        )

        # Pre-Condition 12-restart.md: Rejected.
        restart = cls._create_assignment("Restart")
        cls._run_transition(restart, "action_confirm")
        cls._run_transition(restart, "action_reject_approval")

    def test_create(self):
        """Run the create tour for ``school_teaching_assignment``.

        IK: docs/school_teaching_assignment/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_create",
            login="admin",
        )

    def test_generate_score_sheets(self):
        """Run the generate score sheets tour for the assignment.

        IK: docs/school_teaching_assignment/03-generate-score-sheets.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_generate_score_sheets",
            login="admin",
        )

    def test_copy_from_previous_term(self):
        """Run the copy from the previous term tour for the assignments.

        IK: docs/school_teaching_assignment/04-copy-from-previous-term.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_copy_from_previous_term",
            login="admin",
        )

    def test_delete(self):
        """Run the delete tour for ``school_teaching_assignment``.

        IK: docs/school_teaching_assignment/05-delete.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_delete",
            login="admin",
        )

    def test_confirm(self):
        """Run the confirm tour for ``school_teaching_assignment``.

        IK: docs/school_teaching_assignment/06-confirm.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_confirm",
            login="admin",
        )

    def test_approve(self):
        """Run the approve tour for ``school_teaching_assignment``.

        IK: docs/school_teaching_assignment/07-approve.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_approve",
            login="admin",
        )

    def test_reject(self):
        """Run the reject tour for ``school_teaching_assignment``.

        IK: docs/school_teaching_assignment/08-reject.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_reject",
            login="admin",
        )

    def test_finish(self):
        """Run the finish tour for ``school_teaching_assignment``.

        IK: docs/school_teaching_assignment/09-finish.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_finish",
            login="admin",
        )

    def test_terminate(self):
        """Run the terminate tour for ``school_teaching_assignment``.

        IK: docs/school_teaching_assignment/10-terminate.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_terminate",
            login="admin",
        )

    def test_cancel(self):
        """Run the cancel tour for ``school_teaching_assignment``.

        IK: docs/school_teaching_assignment/11-cancel.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_cancel",
            login="admin",
        )

    def test_restart(self):
        """Run the restart tour for ``school_teaching_assignment``.

        IK: docs/school_teaching_assignment/12-restart.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_restart",
            login="admin",
        )
