# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.1.35.1 -> 14.0.1.36.0
#
# Changes: the activity photos of a report card line are no longer a
#          Many2many chosen by hand but copies of the photos of the
#          student row of the score sheet. The old relation table is
#          dropped, its content is not kept. Every score sheet that is
#          not cancelled gets one student row per open enrollment,
#          which is what Generate Lines does for a new sheet.

import logging

from openupgradelib import openupgrade

_logger = logging.getLogger(__name__)

OLD_TABLE = "rel_school_report_card_line_2_attachment"


@openupgrade.migrate()
def migrate(env, version):
    """Drop the old photo relation and add the student rows.

    The relation table is dropped only when it exists. The student
    rows are added only for the enrollments that have none, so a
    second run changes nothing and no photo is lost.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing; drops the old table and adds the student rows
    """
    openupgrade.logged_query(env.cr, "DROP TABLE IF EXISTS %s" % OLD_TABLE)
    sheets = env["school_score_sheet"].search([("state", "!=", "cancel")])
    sheets._upsert_student_lines()
    _logger.info("Added the student rows of %s score sheet(s).", len(sheets))
