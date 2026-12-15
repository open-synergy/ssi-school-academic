# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from datetime import date

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolSubjectOutcomeObjectiveNameSearch(YamlTransactionCase):
    """Cover the search of a learning objective by code or description.

    The tests check the value returned by ``name_search``, so they are
    pure Python (P1, L-01: the ``call`` action discards the return
    value of a method).
    """

    def setUp(self):
        """Create two subjects, each with a learning objective TP 1.

        Both objectives have the same code and different descriptions.
        """
        super().setUp()
        env = self.env
        grade_type = env["school_grade_type"].create(
            {
                "name": "SSON Grade Type",
                "code": "SSONGT%d" % env["school_grade_type"].search_count([]),
            }
        )
        year = env["school_academic_year"].create(
            {
                "name": "SSON Year",
                "code": "SSONAY%d" % env["school_academic_year"].search_count([]),
                "date_start": date(2026, 7, 1),
                "date_end": date(2027, 6, 30),
            }
        )
        term = env["school_academic_term"].create(
            {
                "name": "SSON Term",
                "code": "SSONTM%d" % env["school_academic_term"].search_count([]),
                "date_start": date(2026, 7, 1),
                "date_end": date(2026, 12, 31),
                "year_id": year.id,
            }
        )
        grade = env["school_grade"].create(
            {
                "name": "SSON Grade",
                "code": "SSONGR%d" % env["school_grade"].search_count([]),
                "type_id": grade_type.id,
            }
        )
        self.objectives = env["school_subject_outcome_objective"]
        for index, text in enumerate(
            ("Menyebutkan ciptaan Tuhan", "Mengenal huruf vokal")
        ):
            subject = env["school_subject"].create(
                {
                    "name": "SSON Subject %d" % index,
                    "code": "SSONSJ%d"
                    % (env["school_subject"].search_count([]) + index),
                    "grade_ids": [(6, 0, [grade.id])],
                }
            )
            outcome = env["school_subject_outcome"].create(
                {
                    "name": "SSON Outcome %d" % index,
                    "code": "SSONCP%d"
                    % (env["school_subject_outcome"].search_count([]) + index),
                    "subject_id": subject.id,
                    "grade_id": grade.id,
                    "academic_term_id": term.id,
                }
            )
            self.objectives |= env["school_subject_outcome_objective"].create(
                {
                    "outcome_id": outcome.id,
                    "code": "SSON TP 1",
                    "description": text,
                }
            )

    def test_name_search_by_description(self):
        """A part of the description finds only the matching objective.

        Covers L-01 (P1): ``name_search`` returns a list of tuples.
        """
        model = self.env["school_subject_outcome_objective"]
        found = [r[0] for r in model.name_search("ciptaan tuhan")]
        self.assertIn(self.objectives[0].id, found)
        self.assertNotIn(self.objectives[1].id, found)

    def test_name_search_by_code(self):
        """The code still finds both objectives that share it.

        Covers L-01 (P1): ``name_search`` returns a list of tuples.
        """
        model = self.env["school_subject_outcome_objective"]
        found = [r[0] for r in model.name_search("SSON TP 1")]
        self.assertIn(self.objectives[0].id, found)
        self.assertIn(self.objectives[1].id, found)
