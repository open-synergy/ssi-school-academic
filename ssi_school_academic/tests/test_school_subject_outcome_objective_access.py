# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolSubjectOutcomeObjectiveAccess(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover who may manage the learning objectives (TP).

    A teacher creates, changes and deletes the objectives of the
    subject, grade and academic term of an own main teaching line, reads
    only those, the own ones and those chosen on an own score sheet,
    and never manages the learning outcomes. The groups Learning
    Objective, Score Sheet Validator and Subject Outcome keep their own
    reach, and the search on My Teaching finds the objectives of the
    main lines.
    """

    def test_objective_access(self):
        """Run the access scenarios of the learning objectives."""
        self.run_yaml_scenario("test_school_subject_outcome_objective_access.yaml")
