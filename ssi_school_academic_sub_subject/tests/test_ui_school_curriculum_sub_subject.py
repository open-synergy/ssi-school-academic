# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase: in 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolCurriculumSubSubject(HttpSavepointCase):
    """Tour test of the sub subjects of a curriculum line."""

    @classmethod
    def setUpClass(cls):
        """Create a Draft curriculum with one line and a sub subject.

        Pre-Condition IK: a Draft curriculum already has a saved line and
        a Sub Subject of the subject of that line exists. The curriculum
        gets an explicit ``user_id`` so that the internal user record
        rule cannot hide it from the tour session.
        """
        super().setUpClass()
        admin = cls.env.ref("base.user_admin")
        grade_type = cls.env["school_grade_type"].create(
            {"name": "TOUR Sub Subject Grade Type", "code": "/"}
        )
        school = cls.env["school"].create(
            {
                "name": "TOUR Sub Subject School",
                "code": "/",
                "grade_type_id": grade_type.id,
            }
        )
        year = cls.env["school_academic_year"].create(
            {
                "name": "TOUR Sub Subject Year",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        grade = cls.env["school_grade"].create(
            {"name": "TOUR Sub Subject Grade", "code": "/", "type_id": grade_type.id}
        )
        subject = cls.env["school_subject"].create(
            {
                "name": "TOUR Sub Subject Line Subject",
                "code": "/",
                "grade_ids": [(6, 0, [grade.id])],
            }
        )
        cls.env["school_sub_subject"].create(
            {
                "name": "TOUR Sub Subject Conversation",
                "code": "/",
                "subject_id": subject.id,
            }
        )
        cls.env["school_curriculum"].with_user(admin).create(
            {
                "title": "TOUR Sub Subject Curriculum",
                "grade_id": grade.id,
                "school_id": school.id,
                "academic_year_id": year.id,
                "effective_start": "2026-07-01",
                "effective_end": "2027-06-30",
                "user_id": admin.id,
                "line_ids": [
                    (
                        0,
                        0,
                        {
                            "subject_id": subject.id,
                            "grade_id": grade.id,
                            "intracurricular_yearly_hours": 144,
                            "total_class": 3,
                        },
                    )
                ],
            }
        )

    def test_fill_sub_subjects(self):
        """Run the tour that fills the sub subjects of a line.

        IK: docs/school_curriculum/16-fill-sub-subjects.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_sub_subject_school_curriculum_fill_sub_subjects",
            login="admin",
        )
