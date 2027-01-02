# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0, HttpCase does not set up
# cls.env in setUpClass.
from odoo.tests import HttpSavepointCase, tagged

from .tour_common import TeacherWorkloadTourFixture


@tagged("post_install", "-at_install")
class TestUiSchoolTeacherWorkload(TeacherWorkloadTourFixture, HttpSavepointCase):
    """Tour tests for the ``school_teacher_workload`` instructions."""

    @classmethod
    def _create_workload(cls, label, hours=0):
        """Create a draft workload of its own school and teacher.

        :param str label: prefix of the names of the records
        :param int hours: teaching hours of an assignment, zero for none
        :return: the new ``school_teacher_workload``
        """
        structure = cls._create_structure(label)
        teacher = cls._create_teacher(label)
        if hours:
            cls._create_assignment(structure, teacher, hours)
        return cls.env["school_teacher_workload"].create(
            {
                "teacher_id": teacher.id,
                "school_id": structure["school"].id,
                "academic_year_id": structure["year"].id,
                "mandatory_weekly_hours": 24,
                "user_id": cls.env.ref("base.user_admin").id,
            }
        )

    @classmethod
    def setUpClass(cls):
        """Create the records each tour needs, in the needed state.

        ``base.user_admin`` is in the validator and data ownership
        groups of the model, so it runs every tour.
        """
        super().setUpClass()
        cls._create_cancel_reason()
        # 01-create: only the master data exists.
        cls._create_structure("Create")
        cls._create_teacher("Create")
        cls._create_workload("Recompute", hours=18)
        cls._create_workload("Confirm")
        approve = cls._create_workload("Approve")
        cls._run_transition(approve, "action_confirm")
        reject = cls._create_workload("Reject")
        cls._run_transition(reject, "action_confirm")
        done = cls._create_workload("Done")
        cls._run_transition(done, "action_confirm")
        cls._run_transition(done, "action_approve_approval")
        cls._create_workload("Cancel")

    def test_create(self):
        """Run the create tour of the teacher workload.

        IK: docs/school_teacher_workload/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_teacher_workload_school_teacher_workload_create",
            login="admin",
        )

    def test_recompute(self):
        """Run the recompute tour of the teacher workload.

        IK: docs/school_teacher_workload/02-recompute-realization.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_teacher_workload_school_teacher_workload_recompute",
            login="admin",
        )

    def test_confirm(self):
        """Run the confirm tour of the teacher workload.

        IK: docs/school_teacher_workload/03-confirm.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_teacher_workload_school_teacher_workload_confirm",
            login="admin",
        )

    def test_approve(self):
        """Run the approve tour of the teacher workload.

        IK: docs/school_teacher_workload/04-approve.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_teacher_workload_school_teacher_workload_approve",
            login="admin",
        )

    def test_reject(self):
        """Run the reject tour of the teacher workload.

        IK: docs/school_teacher_workload/05-reject.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_teacher_workload_school_teacher_workload_reject",
            login="admin",
        )

    def test_done(self):
        """Run the done tour of the teacher workload.

        IK: docs/school_teacher_workload/06-done.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_teacher_workload_school_teacher_workload_done",
            login="admin",
        )

    def test_cancel(self):
        """Run the cancel tour of the teacher workload.

        IK: docs/school_teacher_workload/07-cancel.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_teacher_workload_school_teacher_workload_cancel",
            login="admin",
        )

    def test_homeroom_create(self):
        """Check the added homeroom field on the create form.

        IK: docs/school_homeroom/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_teacher_workload_school_homeroom_create",
            login="admin",
        )
