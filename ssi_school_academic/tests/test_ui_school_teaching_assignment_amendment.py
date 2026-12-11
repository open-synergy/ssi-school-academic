# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0, HttpCase does not set up
# cls.env in setUpClass, so fixtures written there would fail with
# AttributeError before the browser even starts.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolTeachingAssignmentAmendment(HttpSavepointCase):
    """Tour tests for ``school_teaching_assignment_amendment``."""

    @classmethod
    def _create_assignment(cls, label, with_amendment=True):
        """Create an open assignment with a main line, and an amendment.

        Every scenario gets its own school structure, term and teacher,
        so that the one assignment per teacher and term rule never links
        two tours, and the row of the list is found by the teacher name.
        The assignment gets a literal ``name`` before it opens, so the
        many2one dropdown of the create tour can match it.

        :param label: short scenario name, e.g. ``"Confirm"``
        :param with_amendment: also create a draft amendment that ends
            the main line of the assignment
        :return: tuple of the assignment and the amendment (or empty)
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
        term = env["school_academic_term"].create(
            {
                "name": "TOUR %s Term" % label,
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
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
        homeroom = env["school_homeroom"].create(
            {
                "academic_year_id": year.id,
                "academic_term_id": term.id,
                "school_id": school.id,
                "grade_id": grade.id,
                "grade_class_id": grade_class.id,
            }
        )
        partner = env["res.partner"].create({"name": "TOUR %s Home" % label})
        employee = env["hr.employee"].create(
            {
                "name": "TOUR %s Employee" % label,
                "company_id": env.ref("base.main_company").id,
                "address_home_id": partner.id,
            }
        )
        teacher = env["school_teacher"].create(
            {
                "name": "TOUR %s Teacher" % label,
                "code": "/",
                "employee_id": employee.id,
            }
        )
        assignment = env["school_teaching_assignment"].create(
            {
                "name": "TOUR TAA %s Assignment" % label,
                "teacher_id": teacher.id,
                "academic_term_id": term.id,
                "user_id": cls.admin.id,
            }
        )
        line = env["school_teaching_assignment_line"].create(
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
        amendment = env["school_teaching_assignment_amendment"]
        if with_amendment:
            amendment = amendment.create(
                {
                    "assignment_id": assignment.id,
                    "user_id": cls.admin.id,
                    "line_ids": [
                        (
                            0,
                            0,
                            {
                                "type": "end",
                                "assignment_line_id": line.id,
                            },
                        )
                    ],
                }
            )
        return assignment, amendment

    @classmethod
    def _run_transition(cls, record, method, **kwargs):
        """Advance a fixture record through one workflow method.

        The policy fields guarding each button are computed from
        ``policy.template`` against the state written by the previous
        transition, so the cache is dropped before every call.

        :param record: the record to advance
        :param method: name of the workflow method, e.g.
            ``"action_confirm"``
        :param kwargs: keyword arguments of the workflow method
        """
        record.invalidate_cache()
        getattr(record.with_user(cls.admin), method)(**kwargs)
        record.invalidate_cache()

    @classmethod
    def setUpClass(cls):
        """Create one open assignment and one amendment per tour.

        ``base.user_admin`` belongs to the validator group of both the
        assignment and the amendment, so it can run every tour below and
        sees every fixture. Each fixture gets an explicit ``user_id``.
        """
        super().setUpClass()
        cls.admin = cls.env.ref("base.user_admin")

        # Pre-Condition 01-create.md: an assignment that is On
        # Progress, with its homeroom and subject; no amendment yet.
        cls._create_assignment("Create", with_amendment=False)

        # Pre-Conditions 02-edit.md, 03-delete.md, 14 and 15: Draft.
        cls._create_assignment("Edit")
        cls._create_assignment("Delete")
        cls._create_assignment("Reload")

        # Pre-Condition 04-confirm.md: Draft.
        cls._create_assignment("Confirm")

        # Pre-Conditions 05-approve.md, 06-reject.md and 14: Waiting for
        # Approval, with ``admin`` among the active approvers.
        _a, approve = cls._create_assignment("Approve")
        cls._run_transition(approve, "action_confirm")
        _a, reject = cls._create_assignment("Reject")
        cls._run_transition(reject, "action_confirm")
        _a, restart_approval = cls._create_assignment("RestartApproval")
        cls._run_transition(restart_approval, "action_confirm")
        # Simulate a stalled approval process: no approval template
        # assigned. State stays ``confirm``; this is exactly the
        # precondition documented in 14-restart-approval.md.
        restart_approval.write({"approval_template_id": False})

        # Pre-Condition 10-cancel.md: a global reason exists, so the
        # wizard lists it whatever the demo data holds.
        cls.cancel_reason = (
            cls.env["base.cancel_reason"]
            .with_user(cls.admin)
            .create(
                {
                    "name": "Tour TAA Cancel Reason",
                    "code": "TOURTAACR",
                    "global_use": True,
                }
            )
        )
        cls._create_assignment("Cancel")

        # Pre-Condition 12-restart.md: Rejected.
        _a, restart = cls._create_assignment("Restart")
        cls._run_transition(restart, "action_confirm")
        cls._run_transition(restart, "action_reject_approval")

    def test_create(self):
        """Run the create tour for the amendment.

        IK: docs/school_teaching_assignment_amendment/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_amendment_create",
            login="admin",
        )

    def test_edit(self):
        """Run the edit tour for the amendment.

        IK: docs/school_teaching_assignment_amendment/02-edit.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_amendment_edit",
            login="admin",
        )

    def test_delete(self):
        """Run the delete tour for the amendment.

        IK: docs/school_teaching_assignment_amendment/03-delete.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_amendment_delete",
            login="admin",
        )

    def test_confirm(self):
        """Run the confirm tour for the amendment.

        IK: docs/school_teaching_assignment_amendment/04-confirm.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_amendment_confirm",
            login="admin",
        )

    def test_approve(self):
        """Run the approve tour for the amendment.

        IK: docs/school_teaching_assignment_amendment/05-approve.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_amendment_approve",
            login="admin",
        )

    def test_reject(self):
        """Run the reject tour for the amendment.

        IK: docs/school_teaching_assignment_amendment/06-reject.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_amendment_reject",
            login="admin",
        )

    def test_cancel(self):
        """Run the cancel tour for the amendment.

        IK: docs/school_teaching_assignment_amendment/10-cancel.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_amendment_cancel",
            login="admin",
        )

    def test_restart(self):
        """Run the restart tour for the amendment.

        IK: docs/school_teaching_assignment_amendment/12-restart.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_amendment_restart",
            login="admin",
        )

    def test_restart_approval(self):
        """Run the restart approval tour for the amendment.

        IK: docs/school_teaching_assignment_amendment/14-restart-approval.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_amendment_restart_approval",
            login="admin",
        )

    def test_reload_template_policy(self):
        """Run the reload template policy tour for the amendment.

        IK: docs/school_teaching_assignment_amendment/15-reload-template-policy.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_teaching_assignment_amendment_reload_template_policy",
            login="admin",
        )
