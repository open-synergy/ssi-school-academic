# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
"""Fixtures shared by the teacher workload tours."""


class TeacherWorkloadTourFixture:
    """Build the records the teacher workload tours work on."""

    @classmethod
    def _create_structure(cls, label, terms=2):
        """Create a school, year, terms, grade, class and subject.

        :param str label: prefix of the names of the records
        :param int terms: number of academic terms of the year
        :return: dict of the created records
        :rtype: dict
        """
        env = cls.env
        grade_type = env["school_grade_type"].create(
            {"name": "TOUR %s Grade Type" % label, "code": "/"}
        )
        school = env["school"].create(
            {
                "name": "TOUR %s School" % label,
                "code": "/",
                "grade_type_id": grade_type.id,
                "teacher_mandatory_weekly_hours": 24,
            }
        )
        year = env["school_academic_year"].create(
            {
                "name": "TOUR %s Year" % label,
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        dates = [("2026-07-01", "2026-12-31"), ("2027-01-01", "2027-06-30")]
        term_records = env["school_academic_term"]
        for number, (start, end) in enumerate(dates[:terms], 1):
            term_records |= env["school_academic_term"].create(
                {
                    "name": "TOUR %s Term %d" % (label, number),
                    "code": "/",
                    "date_start": start,
                    "date_end": end,
                    "year_id": year.id,
                }
            )
        grade = env["school_grade"].create(
            {"name": "TOUR %s Grade" % label, "code": "/", "type_id": grade_type.id}
        )
        grade_class = env["school_grade_class"].create(
            {
                "name": "TOUR %s Class" % label,
                "code": "/",
                "school_id": school.id,
                "grade_id": grade.id,
            }
        )
        subject = env["school_subject"].create(
            {
                "name": "TOUR %s Subject" % label,
                "code": "/",
                "grade_ids": [(6, 0, [grade.id])],
            }
        )
        return {
            "school": school,
            "year": year,
            "terms": term_records,
            "grade": grade,
            "grade_class": grade_class,
            "subject": subject,
        }

    @classmethod
    def _create_teacher(cls, label):
        """Create a teacher with an employee.

        :param str label: prefix of the names of the records
        :return: the new ``school_teacher``
        """
        employee = cls.env["hr.employee"].create({"name": "TOUR %s Employee" % label})
        return cls.env["school_teacher"].create(
            {
                "name": "TOUR %s Teacher" % label,
                "code": "/",
                "employee_id": employee.id,
            }
        )

    @classmethod
    def _create_assignment(cls, structure, teacher, hours):
        """Give the teacher hours in a homeroom of the first term.

        :param dict structure: result of ``_create_structure``
        :param teacher: ``school_teacher`` record
        :param int hours: weekly hours of the teaching line
        :return: the new teaching assignment
        """
        term = structure["terms"][0]
        homeroom = cls.env["school_homeroom"].create(
            {
                "academic_year_id": structure["year"].id,
                "academic_term_id": term.id,
                "school_id": structure["school"].id,
                "grade_id": structure["grade"].id,
                "grade_class_id": structure["grade_class"].id,
            }
        )
        return cls.env["school_teaching_assignment"].create(
            {
                "teacher_id": teacher.id,
                "academic_term_id": term.id,
                "line_ids": [
                    (
                        0,
                        0,
                        {
                            "homeroom_id": homeroom.id,
                            "subject_id": structure["subject"].id,
                            "role": "main",
                            "weekly_hours": hours,
                        },
                    )
                ],
            }
        )

    @classmethod
    def _create_cancel_reason(cls):
        """Create the cancellation reason the wizard offers.

        :return: the new ``base.cancel_reason``
        """
        return cls.env["base.cancel_reason"].create(
            {
                "name": "Tour TW Cancel Reason",
                "code": "TOURTWCR",
                "global_use": True,
            }
        )

    @classmethod
    def _run_transition(cls, record, method):
        """Advance a fixture record through one workflow method.

        :param record: workload or workload batch
        :param str method: name of the workflow method
        """
        record.invalidate_cache()
        getattr(record.with_user(cls.env.ref("base.user_admin")), method)()
        record.invalidate_cache()
