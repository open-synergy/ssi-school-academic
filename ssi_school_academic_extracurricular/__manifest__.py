# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

{
    "name": "School Academic - Extracurricular",
    "version": "14.0.1.2.1",
    "website": "https://simetri-sinergi.id",
    # pylint: disable=line-too-long
    "author": "OpenSynergy Indonesia, PT. Simetri Sinergi Indonesia, Odoo Community Association (OCA)",  # noqa: B950
    # pylint: enable=line-too-long
    "license": "AGPL-3",
    "installable": True,
    "application": False,
    "auto_install": False,
    "depends": [
        "ssi_school_academic",
        "ssi_school_extracurricular",
        "web_tour",
    ],
    "data": [
        "security/ir_model_access/school_extracurricular_criterion.xml",
        "security/ir_model_access/school_extracurricular_participant_criterion.xml",
        "security/ir_model_access/school_report_card_extracurricular_line.xml",
        "views/school_extracurricular.xml",
        "views/school_extracurricular_participant.xml",
        "views/school_extracurricular_offering.xml",
        "views/school_report_card.xml",
        "views/assets.xml",
    ],
    "demo": [],
}
