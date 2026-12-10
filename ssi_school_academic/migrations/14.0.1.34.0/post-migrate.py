# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.1.33.1 -> 14.0.1.34.0
#
# Changes: fills ``category_id`` of the curriculum lines and of the
#          curriculum standard lines from the legacy column made by the
#          pre script. Each of the five old selection keys has a record
#          of ``school_subject_category`` that the module data creates
#          with the XML ID ``school_subject_category_<old key>``. The
#          legacy data is read with SQL, since the old field is no
#          longer in the registry.

import logging

from openupgradelib import openupgrade
from psycopg2 import sql

_logger = logging.getLogger(__name__)

TABLES = ["school_curriculum_line", "school_curriculum_standard_line"]
COLUMN = "category"
MODULE = "ssi_school_academic"
MODEL = "school_subject_category"


@openupgrade.migrate()
def migrate(env, version):
    """Point the old categories to the matching master records.

    Only a row whose ``category_id`` is still empty and whose legacy
    value is filled is written, so a second run changes nothing and a
    category chosen by the user is never replaced. A row with an empty
    legacy value stays empty. A legacy value that matches none of the
    five records is counted in the log and left empty.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing; writes ``category_id`` of the line tables
    """
    cr = env.cr
    legacy = openupgrade.get_legacy_name(COLUMN)
    for table in TABLES:
        if not openupgrade.column_exists(cr, table, legacy):
            _logger.info("%s has no legacy category column, skipped.", table)
            continue
        rows = openupgrade.logged_query(
            cr,
            """
            UPDATE %(table)s line
            SET category_id = data.res_id
            FROM ir_model_data data
            WHERE data.module = %%s
            AND data.model = %%s
            AND data.name = 'school_subject_category_' || line."%(legacy)s"
            AND line.category_id IS NULL
            AND line."%(legacy)s" IS NOT NULL
            """
            % {"table": table, "legacy": legacy},
            (MODULE, MODEL),
        )
        cr.execute(
            sql.SQL(
                "SELECT COUNT(*) FROM {table} "
                "WHERE category_id IS NULL AND {legacy} IS NOT NULL"
            ).format(table=sql.Identifier(table), legacy=sql.Identifier(legacy))
        )
        unmapped = cr.fetchone()[0]
        _logger.info(
            "%s: %s row(s) mapped to a category, %s unmapped value(s) left empty.",
            table,
            rows,
            unmapped,
        )
