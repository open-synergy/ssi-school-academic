// Copyright 2027 OpenSynergy Indonesia
// Copyright 2027 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_school_academic_teacher_workload.school_teacher_workload_tour",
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

        // IK: docs/school_teacher_workload/01-create.md
        tour.register(
            "ssi_school_academic_teacher_workload_school_teacher_workload_create",
            {test: true, url: "/web"},
            [].concat(
                openList(
                    "ssi_school_academic_teacher_workload.school_teacher_workload_menu",
                    "Teacher Workloads"
                ),
                clickNew(),
                pickMany2one("teacher_id", "TOUR Create Teacher"),
                pickMany2one("school_id", "TOUR Create School"),
                [
                    assertOnly(
                        "Hours follow the school",
                        "input[name='mandatory_weekly_hours']:propValueContains(24)"
                    ),
                ],
                pickMany2one("academic_year_id", "TOUR Create Year"),
                save(),
                [
                    assertOnly(
                        "Value is shown",
                        ".o_field_widget[name='term_ids'] .o_data_row:contains(TOUR Create Term)"
                    ),
                ]
            )
        );

        // IK: docs/school_teacher_workload/02-recompute-realization.md
        tour.register(
            "ssi_school_academic_teacher_workload_school_teacher_workload_recompute",
            {test: true, url: "/web"},
            [].concat(
                openList(
                    "ssi_school_academic_teacher_workload.school_teacher_workload_menu",
                    "Teacher Workloads"
                ),
                openRecord("TOUR Recompute Teacher"),
                [
                    {
                        content: "Click the button",
                        trigger:
                            ".o_statusbar_buttons button[name='action_recompute_realization']",
                        extra_trigger: ".o_form_view",
                    },
                ],
                [
                    assertOnly(
                        "Value is shown",
                        ".o_field_widget[name='term_ids'] .o_data_row:contains(18.00)"
                    ),
                ]
            )
        );

        // IK: docs/school_teacher_workload/03-confirm.md
        tour.register(
            "ssi_school_academic_teacher_workload_school_teacher_workload_confirm",
            {test: true, url: "/web"},
            [].concat(
                openList(
                    "ssi_school_academic_teacher_workload.school_teacher_workload_menu",
                    "Teacher Workloads"
                ),
                openRecord("TOUR Confirm Teacher"),
                clickWorkflowButton("action_confirm", "confirm")
            )
        );

        // IK: docs/school_teacher_workload/04-approve.md
        tour.register(
            "ssi_school_academic_teacher_workload_school_teacher_workload_approve",
            {test: true, url: "/web"},
            [].concat(
                openList(
                    "ssi_school_academic_teacher_workload.school_teacher_workload_menu",
                    "Teacher Workloads"
                ),
                openRecord("TOUR Approve Teacher"),
                clickWorkflowButton("action_approve_approval", "open")
            )
        );

        // IK: docs/school_teacher_workload/05-reject.md
        tour.register(
            "ssi_school_academic_teacher_workload_school_teacher_workload_reject",
            {test: true, url: "/web"},
            [].concat(
                openList(
                    "ssi_school_academic_teacher_workload.school_teacher_workload_menu",
                    "Teacher Workloads"
                ),
                openRecord("TOUR Reject Teacher"),
                clickWorkflowButton("action_reject_approval", "reject")
            )
        );

        // IK: docs/school_teacher_workload/06-done.md
        tour.register(
            "ssi_school_academic_teacher_workload_school_teacher_workload_done",
            {test: true, url: "/web"},
            [].concat(
                openList(
                    "ssi_school_academic_teacher_workload.school_teacher_workload_menu",
                    "Teacher Workloads"
                ),
                openRecord("TOUR Done Teacher"),
                clickWorkflowButton("action_done", "done")
            )
        );

        // IK: docs/school_teacher_workload/07-cancel.md
        tour.register(
            "ssi_school_academic_teacher_workload_school_teacher_workload_cancel",
            {test: true, url: "/web"},
            [].concat(
                openList(
                    "ssi_school_academic_teacher_workload.school_teacher_workload_menu",
                    "Teacher Workloads"
                ),
                openRecord("TOUR Cancel Teacher"),
                clickCancel("Tour TW Cancel Reason")
            )
        );

        // IK: docs/school_homeroom/01-create.md
        tour.register(
            "ssi_school_academic_teacher_workload_school_homeroom_create",
            {test: true, url: "/web"},
            [].concat(
                [
                    tour.stepUtils.showAppsMenuItem(),
                    {
                        content: "Open the School app",
                        trigger:
                            '.o_app[data-menu-xmlid="ssi_school.menu_school_root"]',
                    },
                    {
                        content: "Open the Student Activity menu",
                        trigger:
                            '.o_menu_sections [data-menu-xmlid="ssi_school.menu_school_student_activity"]',
                    },
                    {
                        content: "Open the Homeroom menu",
                        trigger:
                            '.o_menu_sections [data-menu-xmlid="ssi_school.school_homeroom_menu"]',
                    },
                ],
                [
                    assertOnly(
                        "Homeroom list is displayed",
                        ".o_control_panel .breadcrumb-item.active:contains(Homeroom)",
                        ".o_list_view"
                    ),
                ],
                clickNew(),
                [
                    assertOnly(
                        "The added field is on the form",
                        ".o_field_widget[name='homeroom_teacher_weekly_hours']"
                    ),
                ]
            )
        );
    }
);
