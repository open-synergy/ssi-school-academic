# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.1.45.2 -> 14.0.1.46.0
#
# Changes: a curriculum is made for one grade. Every draft curriculum
#          without a grade gets one, and a draft curriculum that lists
#          several grades is split into one draft per grade, keeping the
#          ids of its lines. Curriculums that are not draft are not
#          touched. The shipped categories are not updated by an upgrade,
#          so Arts and Elective get their choice rule type here, and Arts
#          gets its parent, unless the user changed them.

import logging

from openupgradelib import openupgrade

_logger = logging.getLogger(__name__)

MODULE = "ssi_school_academic"
CHOICE_CATEGORIES = [
    "school_subject_category_arts",
    "school_subject_category_elective",
]


def _split_draft_curriculum(env, curriculum):
    """Give a draft curriculum without grade one grade per document.

    The grades are those of its lines and effective weeks, ordered by
    sequence and id. The curriculum keeps the first one, and a copy of
    the header is made for every other grade; the lines and the weeks of
    that grade are moved to the copy, so their ids do not change.

    :param env: the migration environment
    :param curriculum: a draft ``school_curriculum`` without a grade
    :return: nothing
    """
    if not curriculum.line_ids:
        return
    grades = curriculum.line_ids.mapped("grade_id")
    grades |= curriculum.effective_week_ids.mapped("grade_id")
    grades = grades.sorted(key=lambda g: (g.sequence, g.id))
    weeks = curriculum.effective_week_ids
    lines = curriculum.line_ids
    for grade in grades[1:]:
        copy = curriculum.copy(
            {"grade_id": grade.id, "line_ids": [], "effective_week_ids": []}
        )
        for table, records in (
            ("school_curriculum_line", lines),
            ("school_curriculum_effective_week", weeks),
        ):
            moved = records.filtered(lambda r, g=grade: r.grade_id == g)
            if moved:
                openupgrade.logged_query(
                    env.cr,
                    "UPDATE %s SET curriculum_id = %%s WHERE id IN %%s" % table,
                    (copy.id, tuple(moved.ids)),
                )
    openupgrade.logged_query(
        env.cr,
        "UPDATE school_curriculum SET grade_id = %s WHERE id = %s",
        (grades[0].id, curriculum.id),
    )
    env.cache.invalidate()
    _logger.info("Gave draft curriculum %s the grade of its lines.", curriculum.id)


def _update_categories(env):
    """Set the choice rule type and the parent of the shipped categories.

    Only a category that still has the rule type ``none`` or no parent is
    changed, so a choice of the user is kept.

    :param env: the migration environment
    :return: nothing
    """
    for name in CHOICE_CATEGORIES:
        category = env.ref("%s.%s" % (MODULE, name), raise_if_not_found=False)
        if category and category.default_rule_type == "none":
            category.write(
                {"default_rule_type": "choice", "default_selection_basis": "student"}
            )
    arts = env.ref("%s.school_subject_category_arts" % MODULE, raise_if_not_found=False)
    mandatory = env.ref(
        "%s.school_subject_category_mandatory" % MODULE, raise_if_not_found=False
    )
    if arts and mandatory and not arts.parent_id:
        arts.write({"parent_id": mandatory.id})


@openupgrade.migrate()
def migrate(env, version):
    """Give draft curriculums a grade and update two categories.

    Only drafts without a grade are handled, so a second run changes
    nothing.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing
    """
    drafts = env["school_curriculum"].search(
        [("state", "=", "draft"), ("grade_id", "=", False)], order="id"
    )
    for curriculum in drafts:
        _split_draft_curriculum(env, curriculum)
    _update_categories(env)
