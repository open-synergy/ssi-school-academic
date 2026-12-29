# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

{
    "name": "School Academic - Sub Subject",
    "version": "14.0.1.3.1",
    "website": "https://simetri-sinergi.id",
    # pylint: disable=line-too-long
    "author": "PT. Simetri Sinergi Indonesia, OpenSynergy Indonesia, Odoo Community Association (OCA)",  # noqa: B950
    # pylint: enable=line-too-long
    "license": "AGPL-3",
    "installable": True,
    "application": False,
    "auto_install": False,
    "depends": [
        "ssi_school_academic",
        "web_tour",
    ],
    "data": [
        "security/res_groups/school_sub_subject.xml",
        "security/ir_model_access/school_sub_subject.xml",
        "security/ir_model_access/school_curriculum_line_sub_subject.xml",
        "views/school_sub_subject.xml",
        "views/school_curriculum_line.xml",
        "views/school_curriculum.xml",
        "views/school_teaching_assignment.xml",
        "views/school_teaching_assignment_amendment.xml",
        "views/school_score_sheet.xml",
        "views/school_subject_outcome_objective.xml",
        "views/assets.xml",
    ],
}
