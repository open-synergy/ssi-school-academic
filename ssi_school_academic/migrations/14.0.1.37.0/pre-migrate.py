# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.1.36.0 -> 14.0.1.37.0
#
# Changes: the activity photos of a co-curricular line of the report
#          card are no longer chosen in a dialog of the report card. The
#          view of that dialog is removed from the module data, so it is
#          deleted here before the new data is loaded. Without this the
#          old view stays in the database and still refers to a button
#          action that is gone.

import logging

from openupgradelib import openupgrade

_logger = logging.getLogger(__name__)

MODULE = "ssi_school_academic"
XML_IDS = [
    "school_report_card_co_curricular_photo_view_form",
]


@openupgrade.migrate()
def migrate(env, version):
    """Delete the view of the old co-curricular photos dialog.

    Each record is deleted safely: a record that is already gone is
    skipped by the helper, so a second run changes nothing.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing; deletes the view of the old dialog
    """
    openupgrade.delete_records_safely_by_xml_id(
        env, ["%s.%s" % (MODULE, name) for name in XML_IDS]
    )
    _logger.info("Deleted the view of the old co-curricular photos dialog.")
