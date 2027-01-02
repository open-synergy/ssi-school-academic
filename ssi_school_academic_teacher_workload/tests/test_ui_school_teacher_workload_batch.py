# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged

from .tour_common import TeacherWorkloadTourFixture


@tagged("post_install", "-at_install")
class TestUiSchoolTeacherWorkloadBatch(TeacherWorkloadTourFixture, HttpSavepointCase):
    """Tour tests for the ``school_teacher_workload_batch`` instructions."""

    @classmethod
    def _create_batch(cls, label, hours=24, terms=2, generate=True):
        """Create a batch of its own school with one teacher.

        :param str label: prefix of the names of the records
        :param int hours: teaching hours of the teacher
        :param int terms: number of academic terms of the year
        :param bool generate: create the teacher workloads too
        :return: the new ``school_teacher_workload_batch``
        """
        structure = cls._create_structure(label, terms=terms)
        teacher = cls._create_teacher(label)
        cls._create_assignment(structure, teacher, hours)
        batch = cls.env["school_teacher_workload_batch"].create(
            {
                "school_id": structure["school"].id,
                "academic_year_id": structure["year"].id,
                "user_id": cls.env.ref("base.user_admin").id,
            }
        )
        if generate:
            cls._run_transition(batch, "action_create_teacher_workloads")
        return batch

    @classmethod
    def setUpClass(cls):
        """Create one batch per tour, in the needed state.

        ``base.user_admin`` is in the validator and data ownership
        groups of the model, so it runs every tour.
        """
        super().setUpClass()
        cls._create_cancel_reason()
        # 01-create: only the master data exists.
        cls._create_structure("BatchCreate")
        cls._create_batch("BatchGenerate", generate=False)
        cls._create_batch("BatchRecompute", terms=1)
        cls._create_batch("BatchConfirm")
        approve = cls._create_batch("BatchApprove")
        cls._run_transition(approve, "action_confirm")
        done = cls._create_batch("BatchDone")
        cls._run_transition(done, "action_confirm")
        cls._run_transition(done, "action_approve_approval")
        cls._create_batch("BatchCancel")
        restart = cls._create_batch("BatchRestart")
        cls._run_transition(restart, "action_cancel")

    def test_create(self):
        """Run the create tour of the teacher workload batch.

        IK: docs/school_teacher_workload_batch/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_teacher_workload_school_teacher_workload_batch_create",
            login="admin",
        )

    def test_generate(self):
        """Run the generate tour of the teacher workload batch.

        IK: docs/school_teacher_workload_batch/02-create-teacher-workloads.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_teacher_workload_school_teacher_workload_batch_generate",
            login="admin",
        )

    def test_recompute(self):
        """Run the recompute tour of the teacher workload batch.

        IK: docs/school_teacher_workload_batch/03-recompute-realization.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_teacher_workload_school_teacher_workload_batch_recompute",
            login="admin",
        )

    def test_confirm(self):
        """Run the confirm tour of the teacher workload batch.

        IK: docs/school_teacher_workload_batch/04-confirm.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_teacher_workload_school_teacher_workload_batch_confirm",
            login="admin",
        )

    def test_approve(self):
        """Run the approve tour of the teacher workload batch.

        IK: docs/school_teacher_workload_batch/05-approve.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_teacher_workload_school_teacher_workload_batch_approve",
            login="admin",
        )

    def test_done(self):
        """Run the done tour of the teacher workload batch.

        IK: docs/school_teacher_workload_batch/06-done.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_teacher_workload_school_teacher_workload_batch_done",
            login="admin",
        )

    def test_cancel(self):
        """Run the cancel tour of the teacher workload batch.

        IK: docs/school_teacher_workload_batch/07-cancel.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_teacher_workload_school_teacher_workload_batch_cancel",
            login="admin",
        )

    def test_restart(self):
        """Run the restart tour of the teacher workload batch.

        IK: docs/school_teacher_workload_batch/08-restart.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_teacher_workload_school_teacher_workload_batch_restart",
            login="admin",
        )
