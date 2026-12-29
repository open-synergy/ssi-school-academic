# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase: in 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``.
from odoo.tests import HttpSavepointCase, tagged

from .common import SubSubjectReportCardFixture


@tagged("post_install", "-at_install")
class TestUiSchoolReportCardSubSubject(SubSubjectReportCardFixture, HttpSavepointCase):
    """Tour test of the report card of a subject with sub subjects."""

    @classmethod
    def setUpClass(cls):
        """Create a Draft report card over two locked sheets.

        Pre-Condition IK: the report card has lines, the curriculum
        holds both sub subjects and every sub subject sheet is locked.
        """
        super().setUpClass()
        cls._create_report_card_fixture(cls.env, "TOUR SSA")

    def test_compute_sub_subject_scores(self):
        """Run the compute scores tour of a subject with sub subjects.

        IK: docs/school_report_card/10-compute-sub-subject-scores.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_sub_subject_school_report_card_compute_scores",
            login="admin",
        )
