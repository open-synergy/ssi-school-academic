# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolAssessmentJournal(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the ``school_assessment_journal`` transaction.

    The scenarios load the students of a homeroom once, run the
    confirm and approve workflow, lock the journal outside draft,
    require the learning objective of an achievement line on confirm,
    refuse invalid dates and lines, and check that the record rules
    show a journal only to the teacher of its homeroom and to the
    coordinator. They also suggest the learning objectives and
    indicators whose keywords appear in the note of a line. The
    journal reads the KPIL style option of the school of its homeroom.
    """

    def test_journal(self):
        """Run the journal scenarios."""
        self.run_yaml_scenario("test_school_assessment_journal.yaml")
