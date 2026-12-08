# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolSubject(HttpSavepointCase):
    """Tour tests for the ``school_subject`` work instructions."""

    @classmethod
    def setUpClass(cls):
        """Create the records required by the tours.

        Pre-Condition IK: at least one Grade exists, and the Subject
        edited or archived by the tours already exists with a minimum
        score line.
        """
        super().setUpClass()
        cls.grade_type = cls.env["school_grade_type"].create(
            {
                "name": "TOUR Subject Grade Type",
                "code": "/",
                "sequence": 10,
            }
        )
        cls.grade_create = cls.env["school_grade"].create(
            {
                "name": "TOUR Subject Grade Create",
                "code": "/",
                "sequence": 10,
                "type_id": cls.grade_type.id,
            }
        )
        cls.grade_edit = cls.env["school_grade"].create(
            {
                "name": "TOUR Subject Grade Edit",
                "code": "/",
                "sequence": 20,
                "type_id": cls.grade_type.id,
            }
        )
        cls.subject_edit = cls.env["school_subject"].create(
            {
                "name": "TOUR Subject Edit",
                "code": "/",
                "grade_ids": [(6, 0, [cls.grade_edit.id])],
            }
        )
        # Pre-Condition 04-set-direct-input.md: the Subject and a Special
        # predicate table with one predicate already exist.
        cls.env["school_score_predicate"].create(
            {
                "name": "TOUR Direct Special Table",
                "code": "/",
                "usage": "special",
                "line_ids": [(0, 0, {"name": "TOUR DI Top", "min_score": 80.0})],
            }
        )
        cls.env["school_subject"].create(
            {
                "name": "TOUR Subject Direct Input",
                "code": "/",
                "grade_ids": [(6, 0, [cls.grade_edit.id])],
            }
        )
        cls.env["school_subject_minimum_score"].create(
            {
                "subject_id": cls.subject_edit.id,
                "grade_id": cls.grade_edit.id,
                "minimum_score": 70.0,
            }
        )
        cls.env["school_subject"].create(
            {
                "name": "TOUR Subject Archive",
                "code": "/",
            }
        )

    def test_create(self):
        """Run the create tour for ``school_subject``.

        IK: docs/school_subject/01-create.md
        """
        self.start_tour(
            "/web", "ssi_school_academic_school_subject_create", login="admin"
        )

    def test_edit(self):
        """Run the edit tour for ``school_subject``.

        IK: docs/school_subject/02-edit.md
        """
        self.start_tour(
            "/web", "ssi_school_academic_school_subject_edit", login="admin"
        )

    def test_archive(self):
        """Run the archive tour for ``school_subject``.

        IK: docs/school_subject/03-archive.md
        """
        self.start_tour(
            "/web", "ssi_school_academic_school_subject_archive", login="admin"
        )

    def test_set_direct_input(self):
        """Run the direct input tour for ``school_subject``.

        IK: docs/school_subject/04-set-direct-input.md
        """
        self.start_tour(
            "/web", "ssi_school_academic_school_subject_set_direct_input", login="admin"
        )
