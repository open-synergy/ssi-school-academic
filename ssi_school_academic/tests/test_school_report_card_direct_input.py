# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from unittest import mock

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolReportCardDirectInput(YamlTransactionCase):
    """Cover the student rows of the score sheet and their copy.

    The scenarios check that every sheet holds one student row per open
    enrollment, that a direct input sheet has no score line, the limit
    of the activity photos, the description template with the nickname,
    that Compute Scores copies the photos, the predicate and the
    description to the report card line, and the access of the subject
    teacher, the homeroom teacher and the All group. The skip of a
    line that needs no score sheet is covered by a pure Python method.
    """

    def test_direct_input(self):
        """Run the student row and direct input scenarios."""
        self.run_yaml_scenario("test_school_report_card_direct_input.yaml")

    def test_line_without_score_sheet_is_skipped(self):
        """Assert a line that needs no score sheet gets none.

        Pure Python -- trigger P6 and L-15 (the extension point
        ``_check_line_needs_score_sheet`` must be patched to return
        False, which a YAML scenario cannot do). The scenarios leave an
        open teaching assignment of the direct input subject D in the
        shared transaction, and the wizard is run on it.
        """
        self.run_yaml_scenario("test_school_report_card_direct_input.yaml")
        assignment = (
            self.env["school_teaching_assignment_line"]
            .search([("subject_id.name", "=", "RCDI Subject D")], order="id desc")[:1]
            .assignment_id
        )
        wizard = self.env["generate_score_sheet_from_teaching_assignment"].create(
            {"assignment_ids": [(6, 0, assignment.ids)]}
        )
        target = (
            "odoo.addons.ssi_school_academic.wizards."
            "generate_score_sheet_from_teaching_assignment."
            "GenerateScoreSheetFromTeachingAssignment."
            "_check_line_needs_score_sheet"
        )
        with mock.patch(target, return_value=False):
            sheets, notes, _no_user = wizard._create_score_sheets()
        self.assertFalse(sheets)
        self.assertTrue(any("needs no score sheet" in note for note in notes))
