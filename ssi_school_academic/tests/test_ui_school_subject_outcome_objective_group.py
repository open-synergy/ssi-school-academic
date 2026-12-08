# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0, HttpCase does not set up
# cls.env in setUpClass, so fixtures written there would fail with
# AttributeError before the browser even starts.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolSubjectOutcomeObjectiveGroup(HttpSavepointCase):
    """Tour tests for the ``school_subject_outcome_objective_group`` IK."""

    @classmethod
    def setUpClass(cls):
        """Create the subject and the sub-element of the tours.

        Pre-Condition IK: the Subject the sub-element is for already
        exists, and the Sub-Element edited by the edit tour exists.
        """
        super().setUpClass()
        subject = cls.env["school_subject"].create(
            {"name": "TOUR SSOG Subject", "code": "/"}
        )
        cls.env["school_subject_outcome_objective_group"].create(
            {
                "name": "TOUR SSOG Sub Element Edit",
                "code": "/",
                "subject_id": subject.id,
            }
        )

    def test_create(self):
        """Run the create tour for the sub-element.

        IK: docs/school_subject_outcome_objective_group/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_subject_outcome_objective_group_create",
            login="admin",
        )

    def test_edit(self):
        """Run the edit tour for the sub-element.

        IK: docs/school_subject_outcome_objective_group/02-edit.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_subject_outcome_objective_group_edit",
            login="admin",
        )
