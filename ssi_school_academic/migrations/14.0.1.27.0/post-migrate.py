# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.1.26.1 -> 14.0.1.27.0
#
# Changes: the existing curriculum lines get the minutes per hour of
#          their grade, and their weekly hours are rebuilt from the new
#          formula. The weekly hours column keeps its type, so the ORM
#          does not compute it again on its own.

import logging

from openupgradelib import openupgrade

_logger = logging.getLogger(__name__)


@openupgrade.migrate()
def migrate(env, version):
    """Copy the minutes per hour and rebuild the weekly hours.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing; writes ``school_curriculum_line``
    """
    cr = env.cr
    openupgrade.logged_query(
        cr,
        """
        UPDATE school_curriculum_line line
        SET minutes_per_hour = COALESCE(grade.minutes_per_hour, 0)
        FROM school_grade grade
        WHERE grade.id = line.grade_id
        AND line.minutes_per_hour IS NULL
        """,
    )
    lines = env["school_curriculum_line"].search([])
    fields = lines._fields
    env.add_to_compute(fields["intracurricular_weekly_hours"], lines)
    env.add_to_compute(fields["co_curricular_weekly_hours"], lines)
    lines.flush(["intracurricular_weekly_hours", "co_curricular_weekly_hours"])
    env.add_to_compute(fields["weekly_hours"], lines)
    lines.flush(["weekly_hours"])
    _logger.info("Recomputed the weekly hours of %s line(s).", len(lines))
