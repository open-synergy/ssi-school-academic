# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolCurriculumSubSubjectPython(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover what YAML cannot assert: return values of methods.

    P1 (L-01): ``action: call`` drops the returned value, so ``copy``,
    ``name_get`` and ``action_open_sub_subject`` are checked here.
    """

    def setUp(self):
        """Create a draft curriculum with one line split in one row."""
        super().setUp()
        env = self.env
        grade_type = env["school_grade_type"].create(
            {"name": "SSSP Grade Type", "code": "SSSPGT"}
        )
        school = env["school"].create(
            {"name": "SSSP School", "code": "SSSPSC", "grade_type_id": grade_type.id}
        )
        year = env["school_academic_year"].create(
            {
                "name": "SSSP Year",
                "code": "SSSPAY",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        self.next_year = env["school_academic_year"].create(
            {
                "name": "SSSP Next Year",
                "code": "SSSPNY",
                "date_start": "2027-07-01",
                "date_end": "2028-06-30",
            }
        )
        grade = env["school_grade"].create(
            {"name": "SSSP Grade", "code": "SSSPGR", "type_id": grade_type.id}
        )
        subject = env["school_subject"].create(
            {
                "name": "SSSP English",
                "code": "SSSPEN",
                "grade_ids": [(6, 0, [grade.id])],
            }
        )
        self.sub = env["school_sub_subject"].create(
            {"name": "SSSP Conversation", "code": "SSSPCO", "subject_id": subject.id}
        )
        self.curriculum = env["school_curriculum"].create(
            {
                "title": "SSSP Curriculum",
                "grade_id": grade.id,
                "school_id": school.id,
                "academic_year_id": year.id,
                "effective_start": "2026-07-01",
                "effective_end": "2027-06-30",
                "user_id": env.ref("base.user_admin").id,
                "line_ids": [
                    (
                        0,
                        0,
                        {
                            "subject_id": subject.id,
                            "grade_id": grade.id,
                            "intracurricular_yearly_hours": 180,
                            "total_class": 3,
                            "sub_subject_ids": [
                                (
                                    0,
                                    0,
                                    {"sub_subject_id": self.sub.id, "weekly_hours": 5},
                                )
                            ],
                        },
                    )
                ],
            }
        )
        self.line = self.curriculum.line_ids

    def test_copy_keeps_rows(self):
        """Copy the curriculum and find the rows on the copy (K3).

        P1 (L-01): the copy is the value returned by ``copy``. It goes to
        another academic year, because a school has only one curriculum
        per academic year and grade.
        """
        duplicate = self.curriculum.copy({"academic_year_id": self.next_year.id})
        rows = duplicate.line_ids.sub_subject_ids
        self.assertEqual(rows.sub_subject_id, self.sub)
        self.assertEqual(rows.mapped("weekly_hours"), [5])

    def test_name_get(self):
        """Show the sub subject name as the name of a row.

        P1 (L-01): ``name_get`` returns its result.
        """
        row = self.line.sub_subject_ids
        self.assertEqual(row.name_get(), [(row.id, "SSSP Conversation")])

    def test_action_open_sub_subject(self):
        """Return a dialog window on the line.

        P1 (L-01): the action dictionary is the returned value.
        """
        action = self.line.action_open_sub_subject()
        self.assertEqual(action["type"], "ir.actions.act_window")
        self.assertEqual(action["target"], "new")
        self.assertEqual(action["res_model"], "school_curriculum_line")
        self.assertEqual(action["res_id"], self.line.id)
