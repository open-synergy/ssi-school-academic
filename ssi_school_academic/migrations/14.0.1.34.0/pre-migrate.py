# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.1.33.1 -> 14.0.1.34.0
#
# Changes: the category of a curriculum line and of a curriculum
#          standard line is no longer a fixed selection but a Many2one
#          to the master data ``school_subject_category``. The new
#          field has another name (``category_id``), so the old
#          ``category`` column is kept as it is. It is copied to a
#          legacy column here, which the post script reads to fill the
#          new field.

import logging

from openupgradelib import openupgrade

_logger = logging.getLogger(__name__)

TABLES = ["school_curriculum_line", "school_curriculum_standard_line"]
COLUMN = "category"


@openupgrade.migrate()
def migrate(env, version):
    """Copy the old category column of both line tables to a legacy one.

    A table or a column that does not exist, or a legacy column that
    already exists, is skipped, so a second run changes nothing.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing; adds a legacy column to the line tables
    """
    cr = env.cr
    legacy = openupgrade.get_legacy_name(COLUMN)
    specs = {}
    for table in TABLES:
        if (
            openupgrade.table_exists(cr, table)
            and openupgrade.column_exists(cr, table, COLUMN)
            and not openupgrade.column_exists(cr, table, legacy)
        ):
            specs[table] = [(COLUMN, None, None)]
    if specs:
        openupgrade.copy_columns(cr, specs)
    _logger.info("Copied the old category column of %s table(s).", len(specs))
