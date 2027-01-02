# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.1.51.0 -> 14.0.1.52.0
#
# Changes: every school has assessment trend thresholds. A new school gets
#          them by default; the existing schools, archived ones included,
#          get the same three rows here.

from openupgradelib import openupgrade


@openupgrade.migrate()
def migrate(env, version):
    """Give every school without thresholds the default ones.

    A school that already has a threshold is not touched, so a second run
    changes nothing.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing
    """
    schools = env["school"].with_context(active_test=False).search([])
    schools._create_default_assessment_trend_thresholds()
