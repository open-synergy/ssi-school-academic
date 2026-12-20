# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

{
    "name": "School Academic - Health",
    "version": "14.0.1.0.2",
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
        "ssi_school_health_examination",
        "web_tour",
    ],
    "data": [
        "security/ir_model_access/school_report_card_health.xml",
        "security/ir_rule/school_report_card_health.xml",
        "views/school_report_card_type.xml",
        "views/school_report_card.xml",
        "views/assets.xml",
    ],
    "demo": [],
}
