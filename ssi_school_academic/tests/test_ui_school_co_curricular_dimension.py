# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0, HttpCase does not set up
# cls.env in setUpClass, so fixtures written there would fail with
# AttributeError before the browser even starts.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolCoCurricularDimension(HttpSavepointCase):
    """Tour tests for the ``school_co_curricular_dimension`` work instructions."""

    @classmethod
    def setUpClass(cls):
        """Create the records required by the tours.

        Pre-Condition IK: the dimensions edited or archived by the tours
        already exist.
        """
        super().setUpClass()
        cls.env["school_co_curricular_dimension"].create(
            {"name": "TOUR SCD Edit", "code": "/"}
        )
        cls.env["school_co_curricular_dimension"].create(
            {"name": "TOUR SCD Archive", "code": "/"}
        )

    def test_create(self):
        """Run the create tour for ``school_co_curricular_dimension``.

        IK: docs/school_co_curricular_dimension/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_co_curricular_dimension_create",
            login="admin",
        )

    def test_edit(self):
        """Run the edit tour for ``school_co_curricular_dimension``.

        IK: docs/school_co_curricular_dimension/02-edit.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_co_curricular_dimension_edit",
            login="admin",
        )

    def test_archive(self):
        """Run the archive tour for ``school_co_curricular_dimension``.

        IK: docs/school_co_curricular_dimension/03-archive.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_co_curricular_dimension_archive",
            login="admin",
        )
