# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
"""Deviation from the odoo-yaml-test standard (P8, L-01, L-19).

The Weekly Report is rendered and its HTML is read back as text, which
YAML cannot express because ``action: call`` drops the return value of
a method (L-01) and the rendered report cannot be read as a record
(L-19).

CI runs on Python 3.6 -- no walrus operator.
"""
from datetime import date

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged
from odoo.tools import format_date

REPORT = "ssi_school_academic.report_school_assessment_journal_weekly_pdf"


@tagged("post_install", "-at_install")
class TestSchoolAssessmentJournalReport(YamlTransactionCase):
    """Cover the Weekly Report of ``school_assessment_journal``.

    The scenario renders the report of a journal and reads back its
    HTML.
    """

    def setUp(self):
        """Create a draft journal with one line.

        :return: nothing
        """
        super().setUp()
        env = self.env
        count = env["school"].search_count([])
        grade_type = env["school_grade_type"].create(
            {"name": "SAJR Grade Type", "code": "SAJRGT%d" % count}
        )
        school = env["school"].create(
            {
                "name": "SAJR School",
                "code": "SAJRSC%d" % count,
                "grade_type_id": grade_type.id,
            }
        )
        year = env["school_academic_year"].create(
            {
                "name": "SAJR Academic Year",
                "code": "SAJRAY%d" % count,
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        term = env["school_academic_term"].create(
            {
                "name": "SAJR Term",
                "code": "SAJRTM%d" % count,
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )
        grade = env["school_grade"].create(
            {
                "name": "SAJR Grade",
                "code": "SAJRGR%d" % count,
                "type_id": grade_type.id,
            }
        )
        grade_class = env["school_grade_class"].create(
            {
                "name": "SAJR Class",
                "code": "SAJRCL%d" % count,
                "school_id": school.id,
                "grade_id": grade.id,
            }
        )
        employee = env["hr.employee"].create({"name": "SAJR Teacher Employee"})
        teacher = env["school_teacher"].create(
            {
                "name": "SAJR Teacher",
                "code": "SAJRTC%d" % count,
                "employee_id": employee.id,
            }
        )
        homeroom = env["school_homeroom"].create(
            {
                "teacher_id": teacher.id,
                "academic_year_id": year.id,
                "academic_term_id": term.id,
                "school_id": school.id,
                "grade_id": grade.id,
                "grade_class_id": grade_class.id,
            }
        )
        contact = env["res.partner"].create({"name": "SAJR Contact"})
        student = env["school_student"].create(
            {
                "name": "SAJR Student",
                "code": "SAJRST%d" % count,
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
                "homeroom_id": homeroom.id,
                "student_id": student.id,
                "currency_id": env.company.currency_id.id,
            }
        )
        self.school = school
        self.enrollment = enrollment
        self.journal = env["school_assessment_journal"].create(
            {
                "homeroom_id": homeroom.id,
                "topic": "SAJR Topic",
                "date_start": "2026-12-07",
                "date_end": "2026-12-11",
                "next_week_plan": "SAJR plan for next week",
                "user_id": env.ref("base.user_admin").id,
                "line_ids": [
                    (
                        0,
                        0,
                        {
                            "enrollment_id": enrollment.id,
                            "note_type": "special",
                            "note": "SAJR anecdote",
                            "photo_caption": "SAJR caption",
                        },
                    )
                ],
            }
        )

    def test_weekly_report_html(self):
        """Render the Weekly Report and read back its HTML (P8, L-01).

        The HTML carries the topic, the next week plan and the student
        of the line.
        """
        report = self.env["ir.actions.report"]._get_report_from_name(REPORT)
        html = report._render_qweb_html(self.journal.ids)[0].decode("utf-8")
        self.assertIn("Weekly Report", html)
        self.assertIn("SAJR Topic", html)
        self.assertIn("SAJR plan for next week", html)
        self.assertIn("SAJR Student", html)
        self.assertIn("SAJR anecdote", html)
        self.assertIn("SAJR caption", html)

    def _render_journal_html(self):
        """Render the Weekly Report of the journal as HTML text.

        :return: the rendered HTML
        :rtype: str
        """
        report = self.env["ir.actions.report"]._get_report_from_name(REPORT)
        return report._render_qweb_html(self.journal.ids)[0].decode("utf-8")

    def test_weekly_report_kpil_html(self):
        """Render the KPIL style of the Weekly Report (P8, L-01, L-19).

        With the option of the school enabled, the HTML holds the
        student name and its dated notes, oldest first, and neither the
        achievement columns nor the photo captions.
        """
        self.school.write({"kpil_assessment_ok": True})
        self.journal.write(
            {
                "line_ids": [
                    (
                        0,
                        0,
                        {
                            "enrollment_id": self.enrollment.id,
                            "date": "2026-12-09",
                            "note": "SAJR second anecdote",
                        },
                    ),
                    (
                        0,
                        0,
                        {
                            "enrollment_id": self.enrollment.id,
                            "date": "2026-12-08",
                            "note": "SAJR first anecdote",
                        },
                    ),
                    (
                        0,
                        0,
                        {
                            "enrollment_id": self.enrollment.id,
                            "date": "2026-12-10",
                            "photo_caption": "SAJR caption without note",
                        },
                    ),
                ]
            }
        )
        self.journal.line_ids.filtered(lambda r: r.note == "SAJR anecdote").write(
            {"date": "2026-12-07"}
        )
        html = self._render_journal_html()
        self.assertIn("SAJR plan for next week", html)
        self.assertIn("SAJR Topic", html)
        self.assertIn("SAJR Student", html)
        first_date = format_date(self.env, date(2026, 12, 8))
        second_date = format_date(self.env, date(2026, 12, 9))
        self.assertIn(first_date, html)
        self.assertIn(second_date, html)
        self.assertNotIn(format_date(self.env, date(2026, 12, 10)), html)
        self.assertLess(
            html.index("SAJR first anecdote"), html.index("SAJR second anecdote")
        )
        self.assertLess(html.index(first_date), html.index(second_date))
        self.assertNotIn("Achievement Level", html)
        self.assertNotIn("Photo Caption", html)
        self.assertNotIn("SAJR caption", html)

    def test_weekly_report_table_without_kpil(self):
        """Keep the table of the Weekly Report (P8, L-01, L-19).

        With the option of the school disabled, the HTML still holds
        the Achievement Level column and the photo caption.
        """
        self.assertFalse(self.school.kpil_assessment_ok)
        html = self._render_journal_html()
        self.assertIn("Achievement Level", html)
        self.assertIn("Photo Caption", html)
        self.assertIn("SAJR caption", html)

    def test_weekly_report_pdf_body(self):
        """Prepare the HTML of two journals for the PDF engine (P8, L-19).

        The HTML carries a ``<main>`` element, so ``_prepare_html``
        returns one body per journal and each body holds the topic of
        its journal. In the test the PDF itself is not rendered
        (L-19), so the HTML that feeds the engine is checked.
        """
        second = self.journal.copy({"topic": "SAJR Second Topic"})
        journals = self.journal + second
        report = self.env["ir.actions.report"]._get_report_from_name(REPORT)
        html = report._render_qweb_html(journals.ids)[0].decode("utf-8")
        self.assertIn("<main", html)
        bodies = report._prepare_html(html)[0]
        self.assertEqual(len(bodies), 2)
        self.assertIn("SAJR Topic", bodies[0].decode("utf-8"))
        self.assertIn("SAJR Second Topic", bodies[1].decode("utf-8"))
