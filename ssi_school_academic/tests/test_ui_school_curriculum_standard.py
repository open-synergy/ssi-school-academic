# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``, which is where every work instruction
# Pre-Condition below is built.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolCurriculumStandard(HttpSavepointCase):
    """Tour tests for the ``school_curriculum_standard`` instructions."""

    @classmethod
    def setUpClass(cls):
        """Create the records required by the tours.

        Pre-Condition IK: a Subject and a Grade it is applicable to
        exist, and the standards edited or archived by the tours
        already exist, the edited one with a line.
        """
        super().setUpClass()
        cls.grade_type = cls.env["school_grade_type"].create(
            {"name": "TOUR Standard Grade Type", "code": "/", "sequence": 10}
        )
        cls.grade_create = cls.env["school_grade"].create(
            {
                "name": "TOUR Standard Grade Create",
                "code": "/",
                "sequence": 10,
                "type_id": cls.grade_type.id,
            }
        )
        cls.subject_create = cls.env["school_subject"].create(
            {
                "name": "TOUR Standard Subject Create",
                "code": "/",
                "grade_ids": [(6, 0, [cls.grade_create.id])],
            }
        )
        cls.standard_edit = cls.env["school_curriculum_standard"].create(
            {"name": "TOUR Standard Edit", "code": "/"}
        )
        cls.env["school_curriculum_standard_line"].create(
            {
                "standard_id": cls.standard_edit.id,
                "subject_id": cls.subject_create.id,
                "grade_id": cls.grade_create.id,
                "intracurricular_yearly_hours": 108,
            }
        )
        cls.env["school_curriculum_standard"].create(
            {"name": "TOUR Standard Archive", "code": "/"}
        )

    def test_create(self):
        """Run the create tour for ``school_curriculum_standard``.

        IK: docs/school_curriculum_standard/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_curriculum_standard_create",
            login="admin",
        )

    def test_edit(self):
        """Run the edit tour for ``school_curriculum_standard``.

        IK: docs/school_curriculum_standard/02-edit.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_curriculum_standard_edit",
            login="admin",
        )

    def test_archive(self):
        """Run the archive tour for ``school_curriculum_standard``.

        IK: docs/school_curriculum_standard/03-archive.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_curriculum_standard_archive",
            login="admin",
        )
