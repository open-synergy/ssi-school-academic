# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolScoreSheetJournalNarrative(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the narrative and the photos taken from the assessment journal.

    The scenarios exercise composing the description of one student row
    of a score sheet and of every row from the journal lines, the lines
    that are left out, the choice of the journal photos with their slot
    limit, and the copy of the photos to the report card. They also
    cover the paragraphs per learning outcome of the KPIL style.
    """

    def test_journal_narrative(self):
        """Run the journal narrative scenarios."""
        self.run_yaml_scenario("test_school_score_sheet_journal_narrative.yaml")
