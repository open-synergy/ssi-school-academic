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

from .common import SubSubjectReportCardFixture


@tagged("post_install", "-at_install")
class TestSchoolDisplayName(YamlTransactionCase, SubSubjectReportCardFixture):
    """Cover the display name and name search of nameless records."""

    def setUp(self):
        """Create one record of every model that has no name field.

        :return: nothing
        """
        super().setUp()
        env = self.env
        label = "DSN"
        admin = env.ref("base.user_admin")
        self.structure = self._create_school_structure(env, label)
        self.grade = self.structure["grade"]
        self.subject = self.structure["subject"]
        self._create_curriculum_records(env, label)
        self._create_class_records(env, label, admin)
        self._create_report_records(env, label, admin)
        self._create_score_records(env, label, admin)
        self._create_assessment_records(env, label, admin)
        self._create_assignment_records(env, label, admin)

    def _create_curriculum_records(self, env, label):
        """Create the curriculum, standard and minimum score records.

        :param env: the environment that creates the records
        :param str label: prefix of the names
        :return: nothing
        """
        structure = self.structure
        self.curriculum = env["school_curriculum"].create(
            {
                "title": "%s Curriculum" % label,
                "school_id": structure["school"].id,
                "academic_year_id": structure["year"].id,
                "grade_id": self.grade.id,
                "effective_start": "2026-07-01",
                "effective_end": "2027-06-30",
                "effective_weeks": 36,
            }
        )
        self.curriculum_line = env["school_curriculum_line"].create(
            {
                "curriculum_id": self.curriculum.id,
                "subject_id": self.subject.id,
                "grade_id": self.grade.id,
                "intracurricular_yearly_hours": 72,
                "total_class": 1,
            }
        )
        self.curriculum_week = env["school_curriculum_effective_week"].create(
            {
                "curriculum_id": self.curriculum.id,
                "grade_id": self.grade.id,
                "effective_weeks": 30,
            }
        )
        self.standard = env["school_curriculum_standard"].create(
            {"name": "%s Standard" % label, "code": "/", "effective_weeks": 36}
        )
        self.standard_line = env["school_curriculum_standard_line"].create(
            {
                "standard_id": self.standard.id,
                "subject_id": self.subject.id,
                "grade_id": self.grade.id,
                "category_id": env.ref(
                    "ssi_school_academic.school_subject_category_mandatory"
                ).id,
                "intracurricular_yearly_hours": 72,
            }
        )
        self.standard_week = env["school_curriculum_standard_effective_week"].create(
            {
                "standard_id": self.standard.id,
                "grade_id": self.grade.id,
                "effective_weeks": 30,
            }
        )
        self.minimum = env["school_subject_minimum_score"].create(
            {
                "subject_id": self.subject.id,
                "grade_id": self.grade.id,
                "minimum_score": 70.0,
            }
        )

    def _create_class_records(self, env, label, admin):
        """Create the teacher, homeroom and open enrollment.

        :param env: the environment that creates the records
        :param str label: prefix of the names
        :param admin: the user that runs the workflow
        :return: nothing
        """
        structure = self.structure
        self.teacher = self._create_sheet_teacher(env, label)
        self.homeroom = env["school_homeroom"].create(
            {
                "teacher_id": self.teacher.id,
                "academic_year_id": structure["year"].id,
                "academic_term_id": structure["term"].id,
                "school_id": structure["school"].id,
                "grade_id": self.grade.id,
                "grade_class_id": structure["grade_class"].id,
            }
        )
        self.enrollment = self._create_enrollment(env, label, structure, admin)
        self.enrollment.write({"homeroom_id": self.homeroom.id})
        self.student = self.enrollment.student_id
        self.component = env["school_score_component"].create(
            {
                "name": "%s Component" % label,
                "code": "/",
                "category": "daily_test",
                "sequence": 10,
            }
        )

    def _create_report_records(self, env, label, admin):
        """Create the report card type, report card and its lines.

        :param env: the environment that creates the records
        :param str label: prefix of the names
        :param admin: the user that owns the report card
        :return: nothing
        """
        self.weight_component = env["school_score_component"].create(
            {
                "name": "%s Exam" % label,
                "code": "/",
                "category": "daily_test",
                "sequence": 20,
            }
        )
        self.card_type = env["school_report_card_type"].create(
            {
                "name": "%s Type" % label,
                "code": "/",
                "term_type": "mid_term",
                "average_weight": 70.0,
                "average_component_ids": [(6, 0, [self.component.id])],
                "weight_ids": [
                    (0, 0, {"component_id": self.weight_component.id, "weight": 30.0})
                ],
            }
        )
        self.weight = self.card_type.weight_ids
        self.column = env["school_report_card_type_print_column"].create(
            {
                "type_id": self.card_type.id,
                "component_id": self.component.id,
                "print_title": "%s Title" % label,
            }
        )
        self.card = env["school_report_card"].create(
            {
                "enrollment_id": self.enrollment.id,
                "type_id": self.card_type.id,
                "print_date": "2026-12-20",
                "user_id": admin.id,
            }
        )
        self.card_line = env["school_report_card_line"].create(
            {"report_card_id": self.card.id, "subject_id": self.subject.id}
        )
        self.card_line_score = env["school_report_card_line_score"].create(
            {"line_id": self.card_line.id, "component_id": self.component.id}
        )
        self.card_co = env["school_report_card_co_curricular"].create(
            {"report_card_id": self.card.id, "theme": "%s Theme" % label}
        )
        predicate_line = env["school_score_predicate_line"].search(
            [("name", "=", "%s Top" % label)], limit=1
        )
        self.template = env["school_report_card_description_template"].create(
            {
                "subject_id": self.subject.id,
                "predicate_line_id": predicate_line.id,
                "description": "%s Description" % label,
            }
        )

    def _create_score_records(self, env, label, admin):
        """Create a score sheet with a column, a line and a student row.

        :param env: the environment that creates the records
        :param str label: prefix of the names
        :param admin: the user that owns the sheet
        :return: nothing
        """
        structure = self.structure
        self.sheet = env["school_score_sheet"].create(
            {
                "academic_term_id": structure["term"].id,
                "grade_class_id": structure["grade_class"].id,
                "subject_id": self.subject.id,
                "teacher_id": self.teacher.id,
                "date": "2026-08-10",
                "user_id": admin.id,
            }
        )
        self.sheet_column = env["school_score_sheet_component"].create(
            {"sheet_id": self.sheet.id, "component_id": self.component.id}
        )
        self.sheet_line = env["school_score_sheet_line"].create(
            {
                "sheet_id": self.sheet.id,
                "enrollment_id": self.enrollment.id,
                "component_id": self.component.id,
            }
        )
        self.sheet_student = env["school_score_sheet_student"].create(
            {"sheet_id": self.sheet.id, "enrollment_id": self.enrollment.id}
        )

    def _create_assessment_records(self, env, label, admin):
        """Create the co-curricular assessment and the journal.

        :param env: the environment that creates the records
        :param str label: prefix of the names
        :param admin: the user that owns the documents
        :return: nothing
        """
        structure = self.structure
        module = env["school_co_curricular"].create(
            {
                "name": "%s Module" % label,
                "code": "/",
                "theme": "%s Theme" % label,
                "grade_id": self.grade.id,
                "academic_term_id": structure["term"].id,
                "term_type": "mid_term",
            }
        )
        self.assessment = env["school_co_curricular_assessment"].create(
            {
                "homeroom_id": self.homeroom.id,
                "term_type": "mid_term",
                "co_curricular_id": module.id,
                "date": "2026-12-10",
                "user_id": admin.id,
            }
        )
        dimension = env["school_co_curricular_dimension"].create(
            {"name": "%s Dimension" % label, "code": "/"}
        )
        self.assessment_dimension = env[
            "school_co_curricular_assessment_dimension"
        ].create({"assessment_id": self.assessment.id, "dimension_id": dimension.id})
        self.assessment_teacher = env["school_co_curricular_assessment_teacher"].create(
            {"assessment_id": self.assessment.id, "teacher_id": self.teacher.id}
        )
        self.assessment_student = env["school_co_curricular_assessment_student"].create(
            {
                "assessment_id": self.assessment.id,
                "enrollment_id": self.enrollment.id,
            }
        )
        self.assessment_score = env["school_co_curricular_assessment_score"].create(
            {
                "assessment_id": self.assessment.id,
                "enrollment_id": self.enrollment.id,
                "dimension_id": dimension.id,
            }
        )
        self.journal = env["school_assessment_journal"].create(
            {
                "homeroom_id": self.homeroom.id,
                "topic": "%s Topic" % label,
                "date_start": "2026-12-07",
                "date_end": "2026-12-11",
                "user_id": admin.id,
            }
        )
        self.journal_line = env["school_assessment_journal_line"].create(
            {
                "journal_id": self.journal.id,
                "enrollment_id": self.enrollment.id,
                "note_type": "special",
                "note": "%s Note" % label,
                "date": "2026-12-07",
            }
        )

    def _create_assignment_records(self, env, label, admin):
        """Create a teaching assignment and an amendment of it.

        :param env: the environment that creates the records
        :param str label: prefix of the names
        :param admin: the user that owns the amendment
        :return: nothing
        """
        self.assignment = env["school_teaching_assignment"].create(
            {
                "teacher_id": self.teacher.id,
                "academic_term_id": self.structure["term"].id,
            }
        )
        self.assignment_line = env["school_teaching_assignment_line"].create(
            {
                "assignment_id": self.assignment.id,
                "homeroom_id": self.homeroom.id,
                "subject_id": self.subject.id,
                "role": "main",
                "weekly_hours": 4,
            }
        )
        self.amendment = env["school_teaching_assignment_amendment"].create(
            {"assignment_id": self.assignment.id, "user_id": admin.id}
        )
        self.amendment_line = env["school_teaching_assignment_amendment_line"].create(
            {
                "amendment_id": self.amendment.id,
                "type": "add",
                "homeroom_id": self.homeroom.id,
                "subject_id": self.subject.id,
                "role": "main",
                "weekly_hours": 2,
            }
        )

    def _check(self, record, expected, *searches):
        """Assert the display name and the name searches of a record.

        :param record: the record under test
        :param str expected: the expected display name
        :param searches: texts that must find the record
        :return: nothing
        """
        self.assertEqual(record.sudo().name_get()[0][1], expected)
        for text in searches:
            ids = [
                item[0] for item in self.env[record._name].name_search(text, limit=200)
            ]
            self.assertIn(record.id, ids, "%s not found by %s" % (record, text))

    def test_curriculum_models(self):
        """Read ``subject - grade`` and ``curriculum - grade`` names.

        P1 (L-01).

        :return: nothing
        """
        subject, grade = self.subject.name, self.grade.name
        self._check(self.curriculum_line, "%s - %s" % (subject, grade), subject, grade)
        curriculum = self.curriculum.name or "/"
        self._check(self.curriculum_week, "%s - %s" % (curriculum, grade), grade)
        self._check(self.standard_line, "%s - %s" % (subject, grade), subject, grade)
        standard = self.standard.name
        self._check(self.standard_week, "%s - %s" % (standard, grade), standard, grade)

    def test_score_sheet_models(self):
        """Read the names of score sheet rows.

        P1 (L-01).

        :return: nothing
        """
        sheet = self.sheet.name or "/"
        student, component = self.student.name, self.component.name
        self._check(
            self.sheet_line,
            "%s - %s - %s" % (sheet, student, component),
            student,
            component,
        )
        self._check(self.sheet_student, "%s - %s" % (sheet, student), student)
        ids = [
            item[0]
            for item in self.env["school_score_sheet_component"].name_search(component)
        ]
        self.assertIn(self.sheet_column.id, ids)

    def test_report_card_models(self):
        """Read the names of report card rows.

        P1 (L-01).

        :return: nothing
        """
        card = self.card.name or "/"
        subject, component = self.subject.name, self.component.name
        self._check(self.card_line, "%s - %s" % (card, subject), subject)
        self._check(
            self.card_line_score,
            "%s - %s - %s" % (card, subject, component),
            subject,
            component,
        )
        theme = self.card_co.theme
        self._check(self.card_co, "%s - %s" % (card, theme), theme)
        predicate = self.template.predicate_line_id.name
        self._check(self.template, "%s - %s" % (subject, predicate), subject, predicate)

    def test_report_type_models(self):
        """Read the names of report card type rows.

        P1 (L-01).

        :return: nothing
        """
        type_name = self.card_type.name
        self._check(
            self.weight,
            "%s - %s" % (type_name, self.weight_component.name),
            type_name,
            self.weight_component.name,
        )
        self._check(
            self.column,
            "%s - %s" % (type_name, self.column.print_title),
            self.column.print_title,
            self.component.name,
        )
        self.column.write({"print_title": False})
        self._check(self.column, "%s - %s" % (type_name, self.component.name))

    def test_co_curricular_models(self):
        """Read the names of co-curricular assessment rows.

        P1 (L-01).

        :return: nothing
        """
        assessment = self.assessment.name or "/"
        student = self.student.name
        dimension = self.assessment_dimension.dimension_id.name
        self._check(
            self.assessment_dimension,
            "%s - %s" % (assessment, dimension),
            dimension,
        )
        self._check(self.assessment_student, "%s - %s" % (assessment, student), student)
        teacher = self.teacher.name
        self._check(
            self.assessment_teacher,
            "%s - %s (Facilitator)" % (assessment, teacher),
            teacher,
        )
        self._check(
            self.assessment_score,
            "%s - %s - %s" % (assessment, student, dimension),
            student,
            dimension,
        )

    def test_journal_and_minimum_score(self):
        """Read the names of journal lines and minimum scores.

        P1 (L-01).

        :return: nothing
        """
        journal = self.journal.name or "/"
        student = self.student.name
        self._check(self.journal_line, "%s - %s" % (journal, student), student)
        subject, grade = self.subject.name, self.grade.name
        self._check(self.minimum, "%s - %s" % (subject, grade), subject, grade)

    def test_teaching_assignment_models(self):
        """Read the name of an amendment line and search assignment lines.

        P1 (L-01).

        :return: nothing
        """
        operations = dict(
            self.amendment_line._fields["type"]._description_selection(self.env)
        )
        amendment = self.amendment.name or "/"
        subject = self.subject.name
        self._check(
            self.amendment_line,
            "%s - %s - %s" % (amendment, operations["add"], subject),
            subject,
        )
        line_model = self.env["school_teaching_assignment_line"]
        for text in (self.teacher.name, subject):
            ids = [item[0] for item in line_model.name_search(text)]
            self.assertIn(self.assignment_line.id, ids)
