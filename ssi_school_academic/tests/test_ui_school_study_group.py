# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``, which is where every work instruction
# Pre-Condition below is built.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolStudyGroup(HttpSavepointCase):
    """Tour tests for the subject class group and choice instructions."""

    @classmethod
    def setUpClass(cls):
        """Create the records required by the tours.

        Every scenario owns its school, grade and subject so that the
        records of one tour never show up in another one.
        """
        super().setUpClass()
        cls.admin = cls.env.ref("base.user_admin")
        cls.env["base.cancel_reason"].create(
            {
                "name": "TOUR SG Cancel Reason",
                "code": "TOURSGCR",
                "global_use": True,
            }
        )

        # 01-create: an open curriculum offers the subject.
        cls._create_structure("Create", "student")

        # 02-open, 04-cancel: a draft group.
        for label in ("Open", "Cancel"):
            cls._create_group(cls._create_structure(label, "student"))

        # 03-finish: a group that is on progress.
        finish = cls._create_group(cls._create_structure("Finish", "student"))
        cls._open_group(finish)

        # 05-form-groups: a student with a choice and no group.
        structure = cls._create_structure("Form", "student")
        cls._create_choice(cls._create_enrollment(structure), structure)

        # 06-copy: a group with a member in the source term and the same
        # student with a choice in the target term. Opening the target
        # enrollment copies that choice from the previous term.
        structure = cls._create_structure("Copy", "student")
        group = cls._create_group(structure)
        enrollment = cls._create_enrollment(structure)
        cls._create_choice(enrollment, structure).write({"study_group_id": group.id})
        cls._open_group(group)
        next_term = cls._create_term(
            structure["year"], "TOUR SG Copy Next Term", "2027-01-01", "2027-06-30"
        )
        cls._create_enrollment(structure, term=next_term)

        # 07-add-members: a draft group and a choice without a group.
        structure = cls._create_structure("Member", "student")
        cls._create_group(structure)
        cls._create_choice(cls._create_enrollment(structure), structure)

        # 01-fill-subject-choice: a draft enrollment under a school rule.
        structure = cls._create_structure("Fill", "school")
        cls._create_enrollment(structure, open_it=False)

    @classmethod
    def _create_term(cls, year, name, date_start, date_end):
        """Create an academic term that takes enrollments.

        :param year: the ``school_academic_year`` of the term
        :param name: name of the term
        :param date_start: first day of the term, as text
        :param date_end: last day of the term, as text
        :return: the new ``school_academic_term``
        """
        return cls.env["school_academic_term"].create(
            {
                "name": name,
                "code": "/",
                "date_start": date_start,
                "date_end": date_end,
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )

    @classmethod
    def _create_structure(cls, label, basis):
        """Create the school, grade, subject and open curriculum.

        :param label: short scenario name used in the record names
        :param basis: selection basis of the choice rule
        :return: dict of the created records
        """
        env = cls.env
        grade_type = env["school_grade_type"].create(
            {"name": "TOUR SG %s Grade Type" % label, "code": "/"}
        )
        school = env["school"].create(
            {
                "name": "TOUR SG %s School" % label,
                "code": "/",
                "grade_type_id": grade_type.id,
            }
        )
        year = env["school_academic_year"].create(
            {
                "name": "TOUR SG %s Year" % label,
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        term = cls._create_term(
            year, "TOUR SG %s Term" % label, "2026-07-01", "2026-12-31"
        )
        grade = env["school_grade"].create(
            {"name": "TOUR SG %s Grade" % label, "code": "/", "type_id": grade_type.id}
        )
        grade_class = env["school_grade_class"].create(
            {
                "name": "TOUR SG %s Class" % label,
                "code": "/",
                "school_id": school.id,
                "grade_id": grade.id,
            }
        )
        subject = env["school_subject"].create(
            {
                "name": "TOUR SG %s Subject" % label,
                "code": "/",
                "grade_ids": [(6, 0, [grade.id])],
            }
        )
        category = env["school_subject_category"].create(
            {"name": "TOUR SG %s Category" % label, "code": "/"}
        )
        curriculum = (
            env["school_curriculum"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "TOUR SG %s Curriculum" % label,
                    "school_id": school.id,
                    "academic_year_id": year.id,
                    "grade_id": grade.id,
                    "effective_start": "2026-07-01",
                    "effective_end": "2027-06-30",
                    "user_id": cls.admin.id,
                    "line_ids": [
                        (
                            0,
                            0,
                            {
                                "subject_id": subject.id,
                                "grade_id": grade.id,
                                "category_id": category.id,
                                "intracurricular_yearly_hours": 72,
                                "total_class": 1,
                            },
                        )
                    ],
                    "category_rule_ids": [
                        (
                            0,
                            0,
                            {
                                "grade_id": grade.id,
                                "category_id": category.id,
                                "rule_type": "choice",
                                "selection_basis": basis,
                                "min_select": 0,
                                "max_select": 1,
                                "group_capacity": 30,
                            },
                        )
                    ],
                }
            )
        )
        curriculum = curriculum.with_context(bypass_policy_check=True)
        curriculum.action_confirm()
        curriculum.invalidate_cache()
        curriculum.action_approve_approval()
        curriculum.invalidate_cache()
        return {
            "label": label,
            "school": school,
            "year": year,
            "term": term,
            "grade": grade,
            "grade_class": grade_class,
            "subject": subject,
            "rule": curriculum.category_rule_ids,
        }

    @classmethod
    def _create_enrollment(cls, structure, term=None, open_it=True):
        """Create the student of a scenario and enroll it.

        :param structure: dict returned by ``_create_structure``
        :param term: the term, the first term of the scenario if empty
        :param open_it: approve the enrollment so that it opens
        :return: the ``school_enrollment``
        """
        env = cls.env
        name = "TOUR SG %s Student" % structure["label"]
        student = env["school_student"].search([("name", "=", name)], limit=1)
        if not student:
            contact = env["res.partner"].create({"name": name + " Contact"})
            student = env["school_student"].create(
                {
                    "name": name,
                    "code": "/",
                    "contact_id": contact.id,
                    "school_id": structure["school"].id,
                }
            )
        enrollment = env["school_enrollment"].create(
            {
                "academic_year_id": structure["year"].id,
                "academic_term_id": (term or structure["term"]).id,
                "school_id": structure["school"].id,
                "grade_id": structure["grade"].id,
                "grade_class_id": structure["grade_class"].id,
                "student_id": student.id,
                "currency_id": env.company.currency_id.id,
            }
        )
        if not open_it:
            return enrollment
        enrollment = enrollment.with_user(cls.admin).with_context(
            bypass_policy_check=True
        )
        enrollment.action_confirm()
        enrollment.invalidate_cache()
        enrollment.action_approve_approval()
        enrollment.invalidate_cache()
        return enrollment

    @classmethod
    def _create_choice(cls, enrollment, structure):
        """Give an enrollment the subject of the scenario.

        :param enrollment: the ``school_enrollment``
        :param structure: dict returned by ``_create_structure``
        :return: the ``school_enrollment_subject``
        """
        return cls.env["school_enrollment_subject"].create(
            {
                "enrollment_id": enrollment.id,
                "category_rule_id": structure["rule"].id,
                "subject_id": structure["subject"].id,
                "source": "student",
            }
        )

    @classmethod
    def _create_group(cls, structure):
        """Create a draft group of the subject of a scenario.

        :param structure: dict returned by ``_create_structure``
        :return: the ``school_study_group``
        """
        return cls.env["school_study_group"].create(
            {
                "school_id": structure["school"].id,
                "academic_term_id": structure["term"].id,
                "grade_id": structure["grade"].id,
                "subject_id": structure["subject"].id,
            }
        )

    @classmethod
    def _open_group(cls, group):
        """Start a group through its workflow.

        :param group: the ``school_study_group``
        """
        group = group.with_user(cls.admin).with_context(bypass_policy_check=True)
        group.action_open()
        group.invalidate_cache()

    def test_create(self):
        """Run the create tour.

        IK: docs/school_study_group/01-create.md
        """
        self.start_tour(
            "/web", "ssi_school_academic_school_study_group_create", login="admin"
        )

    def test_open(self):
        """Run the start tour.

        IK: docs/school_study_group/02-open.md
        """
        self.start_tour(
            "/web", "ssi_school_academic_school_study_group_open", login="admin"
        )

    def test_finish(self):
        """Run the finish tour.

        IK: docs/school_study_group/03-finish.md
        """
        self.start_tour(
            "/web", "ssi_school_academic_school_study_group_finish", login="admin"
        )

    def test_cancel(self):
        """Run the cancel tour.

        IK: docs/school_study_group/04-cancel.md
        """
        self.start_tour(
            "/web", "ssi_school_academic_school_study_group_cancel", login="admin"
        )

    def test_form_groups(self):
        """Run the form groups tour.

        IK: docs/school_study_group/05-form-groups.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_study_group_form_groups",
            login="admin",
        )

    def test_copy_from_previous_term(self):
        """Run the copy tour.

        IK: docs/school_study_group/06-copy-from-previous-term.md
        """
        self.start_tour(
            "/web", "ssi_school_academic_school_study_group_copy", login="admin"
        )

    def test_add_members(self):
        """Run the add members tour.

        IK: docs/school_study_group/07-add-members.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_study_group_add_members",
            login="admin",
        )

    def test_fill_subject_choice(self):
        """Run the fill subject choices tour.

        IK: docs/school_enrollment/01-fill-subject-choice.md
        """
        self.start_tour(
            "/web",
            "ssi_school_academic_school_enrollment_fill_subject_choice",
            login="admin",
        )
