// Copyright 2027 OpenSynergy Indonesia
// Copyright 2027 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_school_academic_teacher_workload.school_teacher_workload_batch_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        function assertOnly(content, trigger, extraTrigger) {
            var step = {
                content: content,
                trigger: trigger,
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            };
            if (extraTrigger) {
                step.extra_trigger = extraTrigger;
            }
            return step;
        }

        // Flow 1 of every instruction: open the menu. "Subject & Scoring" is
        // a grouping menu without action, so it has no step of its own.
        function openList(menu, title) {
            return [
                tour.stepUtils.showAppsMenuItem(),
                {
                    content: "Open the School app",
                    trigger: '.o_app[data-menu-xmlid="ssi_school.menu_school_root"]',
                },
                {
                    content: "Open the Configuration menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_school.menu_school_configuration"]',
                },
                {
                    content: "Open the " + title + " menu",
                    trigger: '.o_menu_sections [data-menu-xmlid="' + menu + '"]',
                },
                assertOnly(
                    title + " list is displayed",
                    ".o_control_panel .breadcrumb-item.active:contains(" + title + ")",
                    ".o_list_view"
                ),
            ];
        }

        function openRecord(key) {
            return [
                {
                    content: "Open the record",
                    trigger: ".o_data_row:contains(" + key + ") .o_data_cell:first",
                    extra_trigger: ".o_list_view",
                },
                assertOnly("Form is open", ".o_form_view.o_form_readonly"),
            ];
        }

        function pickMany2one(fieldName, text) {
            return [
                {
                    content: "Select the " + fieldName,
                    trigger: ".o_field_many2one[name='" + fieldName + "'] input",
                    run: "text " + text,
                },
                {
                    content: "Pick the " + fieldName + " from the dropdown",
                    trigger: ".ui-autocomplete .ui-menu-item a:contains(" + text + ")",
                    in_modal: false,
                },
            ];
        }

        function assertStatus(status) {
            return assertOnly(
                "Status is " + status,
                ".o_statusbar_status .o_arrow_button[data-value='" +
                    status +
                    "'].btn-primary",
                "body:not(:has(.modal))"
            );
        }

        function clickWorkflowButton(buttonName, status) {
            return [
                {
                    content: "Click the " + buttonName + " button",
                    trigger: ".o_statusbar_buttons button[name='" + buttonName + "']",
                    extra_trigger: ".o_form_view",
                },
                {
                    content: "Confirm the dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                assertStatus(status),
            ];
        }

        function clickCancel(reason) {
            return [
                {
                    content: "Click the Cancel button",
                    trigger: ".o_statusbar_buttons button:contains(Cancel)",
                    extra_trigger: ".o_form_view",
                },
                assertOnly(
                    "Wizard is open",
                    ".o_field_widget[name='cancel_reason_id']"
                ),
                {
                    content: "Select the reason",
                    trigger:
                        ".o_field_widget[name='cancel_reason_id'] label:contains(" +
                        reason +
                        ")",
                },
                {
                    content: "Confirm the wizard",
                    trigger: ".modal-footer button[name='action_confirm']",
                },
                {
                    content: "Confirm the stacked dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                assertStatus("cancel"),
            ];
        }

        function clickNew() {
            return [
                {
                    content: "Click New",
                    trigger: ".o_list_button_add",
                    extra_trigger: ".o_list_view",
                },
                assertOnly("Form is open in edit mode", ".o_form_view.o_form_editable"),
            ];
        }

        function save() {
            return [
                {content: "Save the record", trigger: ".o_form_button_save"},
                assertOnly("Record is saved", ".o_form_view.o_form_readonly"),
            ];
        }

        // IK: docs/school_teacher_workload_batch/01-create.md
        tour.register(
            "ssi_school_academic_teacher_workload_school_teacher_workload_batch_create",
            {test: true, url: "/web"},
            [].concat(
                openList(
                    "ssi_school_academic_teacher_workload.school_teacher_workload_batch_menu",
                    "Teacher Workload Batches"
                ),
                clickNew(),
                pickMany2one("school_id", "TOUR BatchCreate School"),
                pickMany2one("academic_year_id", "TOUR BatchCreate Year"),
                save()
            )
        );

        // IK: docs/school_teacher_workload_batch/02-create-teacher-workloads.md
        tour.register(
            "ssi_school_academic_teacher_workload_school_teacher_workload_batch_generate",
            {test: true, url: "/web"},
            [].concat(
                openList(
                    "ssi_school_academic_teacher_workload.school_teacher_workload_batch_menu",
                    "Teacher Workload Batches"
                ),
                openRecord("TOUR BatchGenerate School"),
                [
                    {
                        content: "Click the button",
                        trigger:
                            ".o_statusbar_buttons button[name='action_create_teacher_workloads']",
                        extra_trigger: ".o_form_view",
                    },
                ],
                [
                    assertOnly(
                        "Value is shown",
                        ".o_field_widget[name='workload_ids'] .o_data_row:contains(TOUR BatchGenerate Teacher)"
                    ),
                ]
            )
        );

        // IK: docs/school_teacher_workload_batch/03-recompute-realization.md
        tour.register(
            "ssi_school_academic_teacher_workload_school_teacher_workload_batch_recompute",
            {test: true, url: "/web"},
            [].concat(
                openList(
                    "ssi_school_academic_teacher_workload.school_teacher_workload_batch_menu",
                    "Teacher Workload Batches"
                ),
                openRecord("TOUR BatchRecompute School"),
                [
                    {
                        content: "Click the button",
                        trigger:
                            ".o_statusbar_buttons button[name='action_recompute_realization']",
                        extra_trigger: ".o_form_view",
                    },
                ],
                [
                    {
                        content: "Open the Summary tab",
                        trigger: ".o_notebook .nav-link:contains(Summary)",
                    },
                    assertOnly(
                        "One teacher has enough hours",
                        ".o_field_widget[name='enough_count']:contains(1)"
                    ),
                ]
            )
        );

        // IK: docs/school_teacher_workload_batch/04-confirm.md
        tour.register(
            "ssi_school_academic_teacher_workload_school_teacher_workload_batch_confirm",
            {test: true, url: "/web"},
            [].concat(
                openList(
                    "ssi_school_academic_teacher_workload.school_teacher_workload_batch_menu",
                    "Teacher Workload Batches"
                ),
                openRecord("TOUR BatchConfirm School"),
                clickWorkflowButton("action_confirm", "confirm")
            )
        );

        // IK: docs/school_teacher_workload_batch/05-approve.md
        tour.register(
            "ssi_school_academic_teacher_workload_school_teacher_workload_batch_approve",
            {test: true, url: "/web"},
            [].concat(
                openList(
                    "ssi_school_academic_teacher_workload.school_teacher_workload_batch_menu",
                    "Teacher Workload Batches"
                ),
                openRecord("TOUR BatchApprove School"),
                clickWorkflowButton("action_approve_approval", "open")
            )
        );

        // IK: docs/school_teacher_workload_batch/06-done.md
        tour.register(
            "ssi_school_academic_teacher_workload_school_teacher_workload_batch_done",
            {test: true, url: "/web"},
            [].concat(
                openList(
                    "ssi_school_academic_teacher_workload.school_teacher_workload_batch_menu",
                    "Teacher Workload Batches"
                ),
                openRecord("TOUR BatchDone School"),
                clickWorkflowButton("action_done", "done")
            )
        );

        // IK: docs/school_teacher_workload_batch/07-cancel.md
        tour.register(
            "ssi_school_academic_teacher_workload_school_teacher_workload_batch_cancel",
            {test: true, url: "/web"},
            [].concat(
                openList(
                    "ssi_school_academic_teacher_workload.school_teacher_workload_batch_menu",
                    "Teacher Workload Batches"
                ),
                openRecord("TOUR BatchCancel School"),
                clickCancel("Tour TW Cancel Reason")
            )
        );

        // IK: docs/school_teacher_workload_batch/08-restart.md
        tour.register(
            "ssi_school_academic_teacher_workload_school_teacher_workload_batch_restart",
            {test: true, url: "/web"},
            [].concat(
                openList(
                    "ssi_school_academic_teacher_workload.school_teacher_workload_batch_menu",
                    "Teacher Workload Batches"
                ),
                openRecord("TOUR BatchRestart School"),
                clickWorkflowButton("action_restart", "draft")
            )
        );
    }
);
