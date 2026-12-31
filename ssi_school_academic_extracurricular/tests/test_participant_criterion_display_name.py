# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
"""Deviation from the odoo-yaml-test standard (P1, L-01).

``name_get`` and ``name_search`` return values that ``action: call``
drops (L-01), so they are tested in Python.

CI runs on Python 3.6 -- no walrus operator.
"""
from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestParticipantCriterionDisplayName(YamlTransactionCase):
    """Cover the display name and name search of criterion grades."""

    def setUp(self):
        """Create one graded sub-criterion of an open participation.

        The participation is written in its open state directly: its
        workflow belongs to ``ssi_school_extracurricular`` and is not
        what these tests check.

        :return: nothing
        """
        super().setUp()
        env = self.env
        grade_type = env["school_grade_type"].create(
            {"name": "DNC Grade Type", "code": "/"}
        )
        school = env["school"].create(
            {"name": "DNC School", "code": "/", "grade_type_id": grade_type.id}
        )
        year = env["school_academic_year"].create(
            {
                "name": "DNC Year",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        term = env["school_academic_term"].create(
            {
                "name": "DNC Term",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )
        grade = env["school_grade"].create(
            {"name": "DNC Grade", "code": "/", "type_id": grade_type.id}
        )
        grade_class = env["school_grade_class"].create(
            {
                "name": "DNC Class",
                "code": "/",
                "school_id": school.id,
                "grade_id": grade.id,
            }
        )
        contact = env["res.partner"].create({"name": "DNC Contact"})
        student = env["school_student"].create(
            {
                "name": "DNC Student",
                "code": "/",
                "contact_id": contact.id,
                "school_id": school.id,
            }
        )
        enrollment = env["school_enrollment"].create(
            {
                "academic_year_id": year.id,
                "academic_term_id": term.id,
                "school_id": school.id,
                "grade_id": grade.id,
                "grade_class_id": grade_class.id,
                "student_id": student.id,
                "currency_id": env.company.currency_id.id,
            }
        )
        enrollment = enrollment.with_user(env.ref("base.user_admin")).with_context(
            bypass_policy_check=True
        )
        enrollment.action_confirm()
        enrollment.invalidate_cache()
        enrollment.action_approve_approval()
        enrollment.invalidate_cache()
        self.grade_record = self._create_criterion_grade(
            school, year, term, student, enrollment
        )

    def _create_criterion_grade(self, school, year, term, student, enrollment):
        """Create a participation with one graded sub-criterion.

        :param school: the ``school`` record
        :param year: the ``school_academic_year`` of the offering
        :param term: the ``school_academic_term`` of the offering
        :param student: the ``school_student`` joining the activity
        :param enrollment: the opened ``school_enrollment``
        :return: the ``school_extracurricular_participant_criterion``
        """
        env = self.env
        table = env["school_score_predicate"].create(
            {
                "name": "DNC Table",
                "code": "/",
                "usage": "special",
                "line_ids": [
                    (0, 0, {"name": "A", "description": "A", "min_score": 90.0}),
                ],
            }
        )
        category = env["school_extracurricular_category"].create(
            {"name": "DNC Category", "code": "DNC-CAT"}
        )
        extracurricular = env["school_extracurricular"].create(
            {
                "name": "DNC Speaking Club",
                "code": "DNC-EXT",
                "category_id": category.id,
                "school_id": school.id,
                "use_letter_grade": True,
                "predicate_id": table.id,
                "criterion_ids": [(0, 0, {"name": "DNC Fluency", "sequence": 10})],
            }
        )
        employee = env["hr.employee"].create({"name": "DNC Coach Employee"})
        teacher = env["school_teacher"].create(
            {"name": "DNC Coach", "code": "/", "employee_id": employee.id}
        )
        product = env["product.product"].create({"name": "DNC Fee"})
        offering = env["school_extracurricular_offering"].create(
            {
                "extracurricular_id": extracurricular.id,
                "academic_year_id": year.id,
                "academic_term_id": term.id,
                "teacher_id": teacher.id,
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "product_id": product.id,
                "price_unit": 0.0,
            }
        )
        participant = env["school_extracurricular_participant"].create(
            {
                "name": "DNC-PARTICIPANT",
                "offering_id": offering.id,
                "student_id": student.id,
                "enrollment_id": enrollment.id,
                "billing_mode": "free",
                "product_id": product.id,
                "uom_quantity": 1.0,
                "price_unit": 0.0,
                "state": "open",
            }
        )
        return env["school_extracurricular_participant_criterion"].create(
            {
                "participant_id": participant.id,
                "criterion_id": extracurricular.criterion_ids[0].id,
                "predicate_line_id": table.line_ids[0].id,
            }
        )

    def _found_ids(self, text):
        """Return the ids found by ``name_search`` for a text.

        :param str text: text typed by the user
        :return: list of ids
        """
        model = self.env["school_extracurricular_participant_criterion"]
        return [item[0] for item in model.name_search(text)]

    def test_name_get(self):
        """Name a grade after its participation and sub-criterion.

        P1, L-01: ``name_get`` returns a value.
        """
        name = self.grade_record.name_get()[0][1]
        self.assertEqual(name, "DNC-PARTICIPANT - DNC Fluency")
        self.assertNotIn("school_extracurricular_participant_criterion,", name)

    def test_name_search(self):
        """Find a grade by its participation or sub-criterion.

        P1, L-01: ``name_search`` returns a value.
        """
        self.assertIn(self.grade_record.id, self._found_ids("DNC-PARTICIPANT"))
        self.assertIn(self.grade_record.id, self._found_ids("DNC Fluency"))
        self.assertIn(self.grade_record.id, self._found_ids(""))
        self.assertNotIn(self.grade_record.id, self._found_ids("zzz-no-match-zzz"))
