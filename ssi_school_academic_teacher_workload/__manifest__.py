# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
{
    "name": "School Academic - Teacher Workload",
    "version": "14.0.1.0.0",
    "website": "https://simetri-sinergi.id",
    # pylint: disable=line-too-long
    "author": "PT. Simetri Sinergi Indonesia, OpenSynergy Indonesia, Odoo Community Association (OCA)",  # noqa: B950
    # pylint: enable=line-too-long
    "license": "AGPL-3",
    "installable": True,
    "application": False,
    "depends": [
        "ssi_school_academic",
        "ssi_employee_other_duties_assignment",
        "ssi_transaction_confirm_mixin",
        "ssi_transaction_open_mixin",
        "ssi_transaction_done_mixin",
        "ssi_transaction_cancel_mixin",
        "ssi_decorator",
        "web_tour",
    ],
    "data": [
        "security/ir_module_category/school_teacher_workload.xml",
        "security/ir_module_category/school_teacher_workload_batch.xml",
        "security/res_groups/school_teacher_workload.xml",
        "security/res_groups/school_teacher_workload_batch.xml",
        "security/ir_model_access/school_teacher_workload.xml",
        "security/ir_model_access/school_teacher_workload_batch.xml",
        "security/ir_rule/school_teacher_workload.xml",
        "security/ir_rule/school_teacher_workload_batch.xml",
        "ir_sequence/school_teacher_workload.xml",
        "ir_sequence/school_teacher_workload_batch.xml",
        "sequence_template/school_teacher_workload.xml",
        "sequence_template/school_teacher_workload_batch.xml",
        "approval_template/school_teacher_workload.xml",
        "approval_template/school_teacher_workload_batch.xml",
        "policy_template/school_teacher_workload.xml",
        "policy_template/school_teacher_workload_batch.xml",
        "views/school_teacher_workload.xml",
        "views/school_teacher_workload_batch.xml",
        "views/school_homeroom.xml",
        "views/assets.xml",
        "data/ir_cron.xml",
    ],
    "demo": [],
}
