# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0, HttpCase does not set up
# cls.env in setUpClass, so fixtures written there would fail with
# AttributeError before the browser even starts.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolSubjectCategory(HttpSavepointCase):
    """Tour tests for the ``school_subject_category`` work instructions."""

    @classmethod
    def setUpClass(cls):
        """Create the records required by the tours.

        Pre-Condition IK: the categories edited or archived by the tours
        already exist.
        """
        super().setUpClass()
        cls.env["school_subject_category"].create(
            {"name": "TOUR SSC Edit", "code": "/"}
        )
        cls.env["school_subject_category"].create(
            {"name": "TOUR SSC Archive", "code": "/"}
        )

    def test_create(self):
        """Run the create tour for ``school_subject_category``.

        IK: docs/school_subject_category/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_subject_category_create",
            login="admin",
        )

    def test_edit(self):
        """Run the edit tour for ``school_subject_category``.

        IK: docs/school_subject_category/02-edit.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_subject_category_edit",
            login="admin",
        )

    def test_archive(self):
        """Run the archive tour for ``school_subject_category``.

        IK: docs/school_subject_category/03-archive.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_subject_category_archive",
            login="admin",
        )
