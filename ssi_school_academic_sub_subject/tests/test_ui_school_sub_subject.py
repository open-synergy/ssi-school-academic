# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase: in 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolSubSubject(HttpSavepointCase):
    """Tour tests for the ``school_sub_subject`` work instructions."""

    @classmethod
    def setUpClass(cls):
        """Create the records required by the tours.

        Pre-Condition IK: the parent Subject exists, and the Sub Subject
        edited or archived by the tours already exists.
        """
        super().setUpClass()
        subject = cls.env["school_subject"].create(
            {"name": "TOUR Sub Subject Parent", "code": "/"}
        )
        for name in ("TOUR Sub Subject Edit", "TOUR Sub Subject Archive"):
            cls.env["school_sub_subject"].create(
                {"name": name, "code": "/", "subject_id": subject.id}
            )

    def test_create(self):
        """Run the create tour for ``school_sub_subject``.

        IK: docs/school_sub_subject/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_sub_subject_school_sub_subject_create",
            login="admin",
        )

    def test_edit(self):
        """Run the edit tour for ``school_sub_subject``.

        IK: docs/school_sub_subject/02-edit.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_sub_subject_school_sub_subject_edit",
            login="admin",
        )

    def test_archive(self):
        """Run the archive tour for ``school_sub_subject``.

        IK: docs/school_sub_subject/03-archive.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_sub_subject_school_sub_subject_archive",
            login="admin",
        )
