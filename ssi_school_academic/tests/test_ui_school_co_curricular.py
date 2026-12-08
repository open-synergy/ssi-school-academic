# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0, HttpCase does not set up
# cls.env in setUpClass, so fixtures written there would fail with
# AttributeError before the browser even starts.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolCoCurricular(HttpSavepointCase):
    """Tour tests for the ``school_co_curricular`` work instructions."""

    @classmethod
    def setUpClass(cls):
        """Create the records required by the tours.

        Pre-Condition IK: the grade and the academic term exist, and the
        modules edited or archived by the tours already exist.
        """
        super().setUpClass()
        grade_type = cls.env["school_grade_type"].create(
            {"name": "TOUR SCM Grade Type", "code": "/"}
        )
        year = cls.env["school_academic_year"].create(
            {
                "name": "TOUR SCM Year",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        cls.grade = cls.env["school_grade"].create(
            {"name": "TOUR SCM Grade", "code": "/", "type_id": grade_type.id}
        )
        cls.term = cls.env["school_academic_term"].create(
            {
                "name": "TOUR SCM Term",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
            }
        )
        cls.env["school_score_predicate"].create(
            {
                "name": "TOUR SCM Predicate",
                "code": "/",
                "usage": "special",
                "line_ids": [
                    (0, 0, {"name": "BSB", "min_score": 90.0}),
                    (0, 0, {"name": "MB", "min_score": 0.0}),
                ],
            }
        )
        for name in ("Edit", "Archive", "Table"):
            cls.env["school_co_curricular"].create(
                {
                    "name": "TOUR SCM %s" % name,
                    "code": "/",
                    "theme": "TOUR SCM Theme %s" % name,
                    "grade_id": cls.grade.id,
                    "academic_term_id": cls.term.id,
                    "term_type": "final",
                }
            )

    def test_create(self):
        """Run the create tour for ``school_co_curricular``.

        IK: docs/school_co_curricular/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_co_curricular_create",
            login="admin",
        )

    def test_edit(self):
        """Run the edit tour for ``school_co_curricular``.

        IK: docs/school_co_curricular/02-edit.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_co_curricular_edit",
            login="admin",
        )

    def test_archive(self):
        """Run the archive tour for ``school_co_curricular``.

        IK: docs/school_co_curricular/03-archive.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_co_curricular_archive",
            login="admin",
        )

    def test_set_predicate_table(self):
        """Run the set predicate table tour for ``school_co_curricular``.

        IK: docs/school_co_curricular/04-set-predicate-table.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_co_curricular_set_predicate_table",
            login="admin",
        )
