# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# Fixtures shared by the report card test and tour of sub subjects.


class SubSubjectReportCardFixture:
    """Build a report card of a subject with two sub subjects."""

    @classmethod
    def _create_report_card_fixture(cls, env, label):
        """Create two locked sheets and a Draft report card.

        The report card gets its lines before the curriculum is
        approved, so no score is on it yet. The two sheets score the
        daily test 90 and 80 and have every column locked, then the
        curriculum with both sub subjects is approved.

        :param env: the environment that creates the records
        :param str label: prefix of the names of the records
        :return: dict with ``card``, ``subject`` and ``component``
        :rtype: dict
        """
        admin = env.ref("base.user_admin")
        structure = cls._create_school_structure(env, label)
        component = env["school_score_component"].create(
            {
                "name": "%s Daily Test" % label,
                "code": "/",
                "category": "daily_test",
                "sequence": 10,
            }
        )
        report_type = env["school_report_card_type"].create(
            {
                "name": "%s Type" % label,
                "code": "/",
                "term_type": "mid_term",
                "average_weight": 100.0,
                "average_component_ids": [(6, 0, [component.id])],
            }
        )
        enrollment = cls._create_enrollment(env, label, structure, admin)
        card = env["school_report_card"].create(
            {
                "enrollment_id": enrollment.id,
                "type_id": report_type.id,
                "print_date": "2026-12-20",
                "user_id": admin.id,
            }
        )
        card.with_user(admin).action_generate_lines()
        card.invalidate_cache()
        teacher = cls._create_sheet_teacher(env, label)
        for sub_subject, score in zip(structure["sub_subjects"], (90.0, 80.0)):
            sheet = env["school_score_sheet"].create(
                {
                    "academic_term_id": structure["term"].id,
                    "grade_class_id": structure["grade_class"].id,
                    "subject_id": structure["subject"].id,
                    "sub_subject_id": sub_subject.id,
                    "teacher_id": teacher.id,
                    "date": "2026-08-10",
                    "user_id": admin.id,
                }
            )
            sheet = sheet.with_user(admin)
            sheet.action_generate_lines()
            sheet.invalidate_cache()
            sheet.line_ids.filtered(lambda r, c=component: r.component_id == c).write(
                {"score": score}
            )
            sheet.column_ids.action_lock_column()
            sheet.invalidate_cache()
        cls._open_curriculum(env, label, structure, admin)
        card.invalidate_cache()
        return {
            "card": card,
            "subject": structure["subject"],
            "component": component,
        }

    @classmethod
    def _create_school_structure(cls, env, label):
        """Create the school, term, class, subject and sub subjects.

        :param env: the environment that creates the records
        :param str label: prefix of the names of the records
        :return: dict of the created records
        :rtype: dict
        """
        grade_type = env["school_grade_type"].create(
            {"name": "%s Grade Type" % label, "code": "/"}
        )
        school = env["school"].create(
            {
                "name": "%s School" % label,
                "code": "/",
                "grade_type_id": grade_type.id,
            }
        )
        year = env["school_academic_year"].create(
            {
                "name": "%s Year" % label,
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        term = env["school_academic_term"].create(
            {
                "name": "%s Term" % label,
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )
        grade = env["school_grade"].create(
            {"name": "%s Grade" % label, "code": "/", "type_id": grade_type.id}
        )
        grade_class = env["school_grade_class"].create(
            {
                "name": "%s Class" % label,
                "code": "/",
                "school_id": school.id,
                "grade_id": grade.id,
            }
        )
        subject = env["school_subject"].create(
            {
                "name": "%s Subject" % label,
                "code": "/",
                "grade_ids": [(6, 0, [grade.id])],
            }
        )
        sub_subjects = [
            env["school_sub_subject"].create(
                {
                    "name": "%s %s" % (label, name),
                    "code": "/",
                    "subject_id": subject.id,
                }
            )
            for name in ("Conversation", "Grammar")
        ]
        env["school_score_predicate"].create(
            {
                "name": "%s Predicate" % label,
                "code": "/",
                "grade_ids": [(6, 0, [grade.id])],
                "line_ids": [
                    (0, 0, {"name": "%s Top" % label, "min_score": 80.0}),
                    (0, 0, {"name": "%s Base" % label, "min_score": 0.0}),
                ],
            }
        )
        return {
            "school": school,
            "year": year,
            "term": term,
            "grade": grade,
            "grade_class": grade_class,
            "subject": subject,
            "sub_subjects": sub_subjects,
        }

    @classmethod
    def _create_enrollment(cls, env, label, structure, admin):
        """Create a student and open its enrollment.

        :param env: the environment that creates the records
        :param str label: prefix of the names of the records
        :param dict structure: result of ``_create_school_structure``
        :param admin: the ``res.users`` that runs the workflow
        :return: the open ``school_enrollment``
        """
        contact = env["res.partner"].create({"name": "%s Contact" % label})
        student = env["school_student"].create(
            {
                "name": "%s Student" % label,
                "code": "/",
                "contact_id": contact.id,
                "school_id": structure["school"].id,
            }
        )
        enrollment = env["school_enrollment"].create(
            {
                "academic_year_id": structure["year"].id,
                "academic_term_id": structure["term"].id,
                "school_id": structure["school"].id,
                "grade_id": structure["grade"].id,
                "grade_class_id": structure["grade_class"].id,
                "student_id": student.id,
                "currency_id": env.company.currency_id.id,
            }
        )
        enrollment = enrollment.with_user(admin).with_context(bypass_policy_check=True)
        enrollment.action_confirm()
        enrollment.invalidate_cache()
        enrollment.action_approve_approval()
        enrollment.invalidate_cache()
        return enrollment

    @classmethod
    def _create_sheet_teacher(cls, env, label):
        """Create the teacher of the score sheets.

        :param env: the environment that creates the records
        :param str label: prefix of the names of the records
        :return: the new ``school_teacher``
        """
        partner = env["res.partner"].create({"name": "%s Home" % label})
        employee = env["hr.employee"].create(
            {
                "name": "%s Employee" % label,
                "company_id": env.ref("base.main_company").id,
                "address_home_id": partner.id,
            }
        )
        return env["school_teacher"].create(
            {
                "name": "%s Teacher" % label,
                "code": "/",
                "employee_id": employee.id,
            }
        )

    @classmethod
    def _open_curriculum(cls, env, label, structure, admin):
        """Approve a curriculum whose subject has both sub subjects.

        :param env: the environment that creates the records
        :param str label: prefix of the names of the records
        :param dict structure: result of ``_create_school_structure``
        :param admin: the ``res.users`` that runs the workflow
        :return: nothing
        """
        curriculum = env["school_curriculum"].create(
            {
                "title": "%s Curriculum" % label,
                "school_id": structure["school"].id,
                "academic_year_id": structure["year"].id,
                "grade_id": structure["grade"].id,
                "effective_start": "2026-07-01",
                "effective_end": "2027-06-30",
                "effective_weeks": 36,
                "user_id": admin.id,
                "line_ids": [
                    (
                        0,
                        0,
                        {
                            "subject_id": structure["subject"].id,
                            "grade_id": structure["grade"].id,
                            "intracurricular_yearly_hours": 180,
                            "total_class": 3,
                        },
                    )
                ],
            }
        )
        for sub_subject, hours in zip(structure["sub_subjects"], (2, 3)):
            env["school_curriculum_line_sub_subject"].create(
                {
                    "line_id": curriculum.line_ids.id,
                    "sub_subject_id": sub_subject.id,
                    "weekly_hours": hours,
                }
            )
        curriculum = curriculum.with_user(admin)
        curriculum.action_confirm()
        curriculum.invalidate_cache()
        curriculum.action_approve_approval()
        curriculum.invalidate_cache()
