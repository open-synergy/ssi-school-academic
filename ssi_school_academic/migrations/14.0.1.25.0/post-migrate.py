# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.1.24.1 -> 14.0.1.25.0
#
# Changes: the teaching assignment turns from a master data into a
#          transaction document with a state. The assignments that exist
#          before the upgrade were already in use, so the active ones
#          become on progress and the archived ones become cancelled.
#          No score sheet is made: the state is written with SQL, so the
#          hooks that run when an assignment opens never fire.

import logging

from openupgradelib import openupgrade

_logger = logging.getLogger(__name__)


@openupgrade.migrate()
def migrate(env, version):
    """Give the existing teaching assignments their new state.

    The assignments are all in draft state when the new column is
    created, so only the draft ones are handled, which lets the script
    run twice without harm. The ``code`` and ``active`` columns are left
    in the table, orphaned.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing; writes the state of ``school_teaching_assignment``
    """
    cr = env.cr
    if not openupgrade.column_exists(cr, "school_teaching_assignment", "active"):
        _logger.info("school_teaching_assignment has no active column, skipped")
        return
    # Archived assignments are cancelled, all the others are on progress.
    openupgrade.logged_query(
        cr,
        """
        UPDATE school_teaching_assignment
        SET state = CASE WHEN active IS FALSE THEN 'cancel' ELSE 'open' END
        WHERE state = 'draft'
        """,
    )
