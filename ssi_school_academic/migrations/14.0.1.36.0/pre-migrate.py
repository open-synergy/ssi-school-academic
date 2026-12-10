# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.1.35.1 -> 14.0.1.36.0
#
# Changes: the subject teacher no longer enters a direct input subject
#          on the report card line. The entry menu, its action, its two
#          views, the activity photos view of the line and the record
#          rule of the subject teacher are removed from the module
#          data, so they are deleted here before the new data is
#          loaded. Without this the old records stay in the database
#          and the old rule still refers to a field that is gone.

import logging

from openupgradelib import openupgrade

_logger = logging.getLogger(__name__)

MODULE = "ssi_school_academic"
XML_IDS = [
    "school_report_card_line_entry_menu",
    "school_report_card_line_entry_action",
    "school_report_card_line_entry_view_tree",
    "school_report_card_line_entry_view_search",
    "school_report_card_line_photo_view_form",
    "school_report_card_line_subject_teacher_rule",
]


@openupgrade.migrate()
def migrate(env, version):
    """Delete the records of the old report card line entry.

    Each record is deleted safely: a record that is already gone is
    skipped by the helper, so a second run changes nothing. The menu
    goes first, then its action, then the views the action points to.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing; deletes the records of the old entry
    """
    openupgrade.delete_records_safely_by_xml_id(
        env, ["%s.%s" % (MODULE, name) for name in XML_IDS]
    )
    _logger.info("Deleted the records of the old report card line entry.")
