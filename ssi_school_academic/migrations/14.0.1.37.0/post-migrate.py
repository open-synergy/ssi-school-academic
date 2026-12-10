# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.1.36.0 -> 14.0.1.37.0
#
# Changes: the activity photos of a co-curricular line of the report
#          card are no longer a Many2many chosen by hand but copies of
#          the photos of the student row of the co-curricular
#          assessment. The old relation table is dropped, its content is
#          not kept. Every assessment that is still draft gets one
#          student row per open enrollment, so the person in charge can
#          add photos without generating the lines again.

import logging

from openupgradelib import openupgrade

_logger = logging.getLogger(__name__)

OLD_TABLE = "rel_school_report_card_co_curricular_2_attachment"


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
    assessments = env["school_co_curricular_assessment"].search(
        [("state", "=", "draft")]
    )
    assessments._upsert_student_lines()
    _logger.info("Added the student rows of %s assessment(s).", len(assessments))
