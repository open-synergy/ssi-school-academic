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
class TestSchoolReportCardHealthDisplayName(YamlTransactionCase):
    """Cover the display name and name search of health lines."""

    def setUp(self):
        """Create one health line on a draft report card.

        :return: nothing
        """
        super().setUp()
        env = self.env
        enrollment = self._create_enrollment()
        component = env["school_score_component"].create(
            {
                "name": "DNH Daily Test 1",
                "code": "/",
                "category": "daily_test",
                "sequence": 10,
            }
        )
        report_type = env["school_report_card_type"].create(
            {
                "name": "DNH Type",
                "code": "/",
                "term_type": "mid_term",
                "average_weight": 100.0,
                "average_component_ids": [(6, 0, [component.id])],
                "show_health_data": True,
            }
        )
        self.report_card = env["school_report_card"].create(
            {
                "enrollment_id": enrollment.id,
                "type_id": report_type.id,
                "print_date": "2026-12-20",
            }
        )
        self.aspect = env.ref(
            "ssi_school_health_examination.school_health_aspect_teeth"
        )
        self.line = env["school_report_card_health"].create(
            {
                "report_card_id": self.report_card.id,
                "aspect_id": self.aspect.id,
            }
        )

    def _create_enrollment(self):
        """Create an opened enrollment of a new student.

        :return: the opened ``school_enrollment``
        """
        env = self.env
        grade_type = env["school_grade_type"].create(
            {"name": "DNH Grade Type", "code": "/"}
        )
        school = env["school"].create(
            {"name": "DNH School", "code": "/", "grade_type_id": grade_type.id}
        )
        year = env["school_academic_year"].create(
            {
                "name": "DNH Year",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        term = env["school_academic_term"].create(
            {
                "name": "DNH Term",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )
        grade = env["school_grade"].create(
            {"name": "DNH Grade", "code": "/", "type_id": grade_type.id}
        )
        grade_class = env["school_grade_class"].create(
            {
                "name": "DNH Class",
                "code": "/",
                "school_id": school.id,
                "grade_id": grade.id,
            }
        )
        contact = env["res.partner"].create({"name": "DNH Contact"})
        student = env["school_student"].create(
            {
                "name": "DNH Student",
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
        opened = enrollment.with_user(env.ref("base.user_admin")).with_context(
            bypass_policy_check=True
        )
        opened.action_confirm()
        opened.invalidate_cache()
        opened.action_approve_approval()
        opened.invalidate_cache()
        return enrollment

    def _found_ids(self, text):
        """Return the ids found by ``name_search`` for a text.

        :param str text: text typed by the user
        :return: list of ids
        """
        model = self.env["school_report_card_health"]
        return [item[0] for item in model.name_search(text)]

    def test_name_get(self):
        """Name a line after its report card and aspect.

        P1, L-01: ``name_get`` returns a value.
        """
        name = self.line.name_get()[0][1]
        self.assertEqual(name, "/ - %s" % self.aspect.name)
        self.report_card.write({"name": "DNH-REPORT-CARD"})
        name = self.line.name_get()[0][1]
        self.assertEqual(name, "DNH-REPORT-CARD - %s" % self.aspect.name)
        self.assertNotIn("school_report_card_health,", name)

    def test_name_search(self):
        """Find a line by its report card number or aspect name.

        P1, L-01: ``name_search`` returns a value.
        """
        self.report_card.write({"name": "DNH-REPORT-CARD"})
        self.assertIn(self.line.id, self._found_ids("DNH-REPORT-CARD"))
        self.assertIn(self.line.id, self._found_ids(self.aspect.name))
        self.assertIn(self.line.id, self._found_ids(""))
        self.assertNotIn(self.line.id, self._found_ids("zzz-no-match-zzz"))
