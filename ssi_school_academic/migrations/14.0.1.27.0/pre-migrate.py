# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.1.26.1 -> 14.0.1.27.0
#
# Changes: a curriculum line keeps the hours (JP) per year, split into
#          intracurricular and co-curricular, and the weekly hours are
#          computed from them. The category is no longer the subject
#          group. The yearly hours must exist and be filled BEFORE the
#          new weekly columns are created, because the ORM computes
#          those from the yearly hours when it adds them.

import logging

from openupgradelib import openupgrade

_logger = logging.getLogger(__name__)

TABLE = "school_curriculum_line"
# Weeks of the school year the old weekly hours stood for.
OLD_WEEKS = 36


@openupgrade.migrate()
def migrate(env, version):
    """Fill the yearly hours of the existing lines and clear categories.

    The script only acts while the intracurricular yearly column does
    not exist yet, so a second run changes nothing. The old weekly
    hours times 36 become the intracurricular yearly hours, so that the
    weekly hours stay the same with the default 36 effective weeks.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing; writes ``school_curriculum_line``
    """
    cr = env.cr
    if not openupgrade.table_exists(cr, TABLE):
        _logger.info("%s does not exist yet, skipped", TABLE)
        return
    if not openupgrade.column_exists(cr, TABLE, "intracurricular_yearly_hours"):
        openupgrade.logged_query(
            cr,
            """
            ALTER TABLE school_curriculum_line
            ADD COLUMN intracurricular_yearly_hours INTEGER,
            ADD COLUMN co_curricular_yearly_hours INTEGER
            """,
        )
        if openupgrade.column_exists(cr, TABLE, "weekly_hours"):
            openupgrade.logged_query(
                cr,
                """
                UPDATE school_curriculum_line
                SET intracurricular_yearly_hours = COALESCE(weekly_hours, 0) * %s,
                    co_curricular_yearly_hours = 0
                """,
                (OLD_WEEKS,),
            )
        else:
            openupgrade.logged_query(
                cr,
                """
                UPDATE school_curriculum_line
                SET intracurricular_yearly_hours = 0,
                    co_curricular_yearly_hours = 0
                """,
            )
    # The old categories are the subject groups, not curriculum ones.
    if openupgrade.column_exists(cr, TABLE, "category"):
        openupgrade.logged_query(
            cr,
            """
            UPDATE school_curriculum_line
            SET category = NULL
            WHERE category IN ('general', 'vocational')
            """,
        )
