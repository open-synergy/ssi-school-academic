// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school_academic.school_teaching_assignment_amendment_tour", function (
    require
) {
    "use strict";

    var tour = require("web_tour.tour");

    // Flow 1 of every IK: "Open the School > Configuration > Subject &
    // Scoring > Teaching Assignment Amendments menu." "Subject & Scoring"
    // is a level-3 grouping menuitem without action=, so 14.0 renders it
    // as a non-clickable dropdown header and there is no step for it.
    function openAmendmentList() {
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
                content: "Open the Teaching Assignment Amendments menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school_academic.school_teaching_assignment_amendment_menu"]',
            },
            {
                // Gate: wait for the TARGET action to be mounted.
                content: "Teaching Assignment Amendments list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Teaching Assignment Amendments)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
        ];
    }

    // Draft documents share the placeholder number "/", so the teacher
    // column is the only stable row key.
    function openAmendmentByTeacher(teacher) {
        return [
            {
                content: "Open the amendment",
                trigger: ".o_data_row:contains(" + teacher + ") .o_data_cell:first",
                extra_trigger: ".o_list_view",
            },
            {
                content: "Form is open",
                trigger: ".o_form_view",
                extra_trigger: ".o_form_view.o_form_readonly",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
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
                trigger:
                    ".ui-autocomplete .ui-menu-item:not(.o_m2o_dropdown_option) a:contains(" +
                    text +
                    ")",
                in_modal: false,
            },
        ];
    }

    function pickLineMany2one(fieldName, text) {
        return [
            {
                content: "Select the " + fieldName + " of the line",
                trigger:
                    ".o_selected_row .o_field_many2one[name='" + fieldName + "'] input",
                run: "text " + text,
            },
            {
                content: "Pick the " + fieldName + " of the line from the dropdown",
                trigger:
                    ".ui-autocomplete .ui-menu-item:not(.o_m2o_dropdown_option) a:contains(" +
                    text +
                    ")",
                in_modal: false,
            },
        ];
    }

    // Waits for the statusbar to show a status and no dialog.
    function statusIs(status) {
        return {
            content: "Status is " + status,
            trigger:
                ".o_statusbar_status .o_arrow_button[data-value='" +
                status +
                "'].btn-primary",
            extra_trigger: "body:not(:has(.modal))",
            run: function () {
                // Assertion only; do not trigger the default click action.
            },
        };
    }

    // Clicks a statusbar button, then OK on the confirmation dialog, then
    // waits for the status to settle.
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
            statusIs(status),
        ];
    }

    // IK: docs/school_teaching_assignment_amendment/01-create.md
    tour.register(
        "ssi_school_academic_school_teaching_assignment_amendment_create",
        {test: true, url: "/web"},
        [].concat(
            // Flow 1 -- Open the Teaching Assignment Amendments menu.
            openAmendmentList(),
            [
                // Flow 2 -- Click the New button. (14.0: "Create")
                {
                    content: "Click New",
                    trigger: ".o_list_button_add",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open in edit mode",
                    trigger: ".o_form_view.o_form_editable",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ],
            // Flow 3 -- Fill in the Teaching Assignment.
            pickMany2one("assignment_id", "TOUR TAA Create Assignment"),
            [
                {
                    // The Teacher is filled from the assignment.
                    content: "The Teacher follows the Teaching Assignment",
                    trigger:
                        ".o_field_widget[name='teacher_id']:contains(TOUR Create Teacher)",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },

                // Flow 5 -- Open the Amendment Detail tab.
                {
                    content: "Open the Amendment Detail tab",
                    trigger: ".o_notebook .nav-link:contains(Amendment Detail)",
                },

                // Flow 6 -- Add a line and fill it in. The Operation
                // keeps its default, Add Line.
                {
                    content: "Click Add a line",
                    trigger:
                        ".o_field_x2many[name='line_ids'] .o_field_x2many_list_row_add a",
                },
            ],
            pickLineMany2one("homeroom_id", "TOUR Create Class"),
            pickLineMany2one("subject_id", "TOUR Create Subject"),
            [
                {
                    // The Role has no default, and Add Line needs it. In
                    // 14.0 the selection is a <select> that carries the
                    // o_field_widget class itself.
                    content: "Select the Role of the line",
                    trigger: ".o_selected_row select.o_field_widget[name='role']",
                    run: "text Main",
                },
                {
                    content: "Fill in the Weekly Hours of the line",
                    trigger: ".o_selected_row .o_field_widget[name='weekly_hours']",
                    run: "text 3",
                },

                // Flow 8 -- Click Save.
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },

                // Post-Condition -- the record is created in draft.
                {
                    content: "Record is saved",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='draft'].btn-primary",
                    extra_trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
                {
                    content: "The line is listed",
                    trigger:
                        ".o_field_one2many[name='line_ids'] .o_data_row:contains(TOUR Create Subject)",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        )
    );

    // IK: docs/school_teaching_assignment_amendment/02-edit.md
    tour.register(
        "ssi_school_academic_school_teaching_assignment_amendment_edit",
        {test: true, url: "/web"},
        [].concat(openAmendmentList(), openAmendmentByTeacher("TOUR Edit Teacher"), [
            // Flow 3 -- Change the Note.
            {
                content: "Click Edit",
                trigger: ".o_form_button_edit",
            },
            {
                content: "Fill in the Note",
                trigger: ".o_field_widget[name='note']",
                run: "text TOUR Edited Note",
            },

            // Flow 4 -- Click Save.
            {
                content: "Save the record",
                trigger: ".o_form_button_save",
            },
            {
                content: "Record is saved",
                trigger:
                    ".o_statusbar_status .o_arrow_button[data-value='draft'].btn-primary",
                extra_trigger: ".o_form_view.o_form_readonly",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
        ])
    );

    // IK: docs/school_teaching_assignment_amendment/03-delete.md
    tour.register(
        "ssi_school_academic_school_teaching_assignment_amendment_delete",
        {test: true, url: "/web"},
        [].concat(openAmendmentList(), openAmendmentByTeacher("TOUR Delete Teacher"), [
            // Flow 3 -- Click Action and choose Delete.
            {
                content: "Open the Action menu",
                trigger: ".o_cp_action_menus button:contains(Action)",
                run: function () {
                    this.$anchor[0].click();
                },
            },
            {
                content: "Click Delete",
                trigger: ".o_cp_action_menus .o_menu_item a",
                run: function () {
                    var $item = $(".o_cp_action_menus .o_menu_item a").filter(
                        function () {
                            return $(this).text().trim() === "Delete";
                        }
                    );
                    $item[0].click();
                },
            },

            // Flow 4 -- Click OK to confirm.
            {
                content: "Confirm the deletion",
                trigger: ".modal-footer button.btn-primary",
                in_modal: true,
            },

            // Post-Condition -- the record is no longer listed.
            {
                content: "Click the list breadcrumb to return to the list",
                trigger:
                    ".breadcrumb-item.o_back_button a:contains(Teaching Assignment Amendments)",
                extra_trigger: "body:not(:has(.modal))",
            },
            {
                content: "The deleted amendment is no longer listed",
                trigger:
                    ".o_list_view:not(:has(.o_data_row:contains(TOUR Delete Teacher)))",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
        ])
    );

    // IK: docs/school_teaching_assignment_amendment/04-confirm.md
    tour.register(
        "ssi_school_academic_school_teaching_assignment_amendment_confirm",
        {test: true, url: "/web"},
        [].concat(
            openAmendmentList(),
            openAmendmentByTeacher("TOUR Confirm Teacher"),
            clickWorkflowButton("action_confirm", "confirm")
        )
    );

    // IK: docs/school_teaching_assignment_amendment/05-approve.md
    // The amendment reaches Done by itself once approved.
    tour.register(
        "ssi_school_academic_school_teaching_assignment_amendment_approve",
        {test: true, url: "/web"},
        [].concat(
            openAmendmentList(),
            openAmendmentByTeacher("TOUR Approve Teacher"),
            clickWorkflowButton("action_approve_approval", "done")
        )
    );

    // IK: docs/school_teaching_assignment_amendment/06-reject.md
    tour.register(
        "ssi_school_academic_school_teaching_assignment_amendment_reject",
        {test: true, url: "/web"},
        [].concat(
            openAmendmentList(),
            openAmendmentByTeacher("TOUR Reject Teacher"),
            clickWorkflowButton("action_reject_approval", "reject")
        )
    );

    // IK: docs/school_teaching_assignment_amendment/10-cancel.md
    tour.register(
        "ssi_school_academic_school_teaching_assignment_amendment_cancel",
        {test: true, url: "/web"},
        [].concat(openAmendmentList(), openAmendmentByTeacher("TOUR Cancel Teacher"), [
            {
                content: "Click the Cancel button",
                trigger: ".o_statusbar_buttons button:contains(Cancel)",
                extra_trigger: ".o_form_view",
            },
            {
                content: "Wizard is open",
                trigger: ".o_field_widget[name='cancel_reason_id']",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
            {
                content: "Select the reason",
                trigger:
                    ".o_field_widget[name='cancel_reason_id'] label:contains(Tour TAA Cancel Reason)",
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
            statusIs("cancel"),
        ])
    );

    // IK: docs/school_teaching_assignment_amendment/12-restart.md
    tour.register(
        "ssi_school_academic_school_teaching_assignment_amendment_restart",
        {test: true, url: "/web"},
        [].concat(
            openAmendmentList(),
            openAmendmentByTeacher("TOUR Restart Teacher"),
            clickWorkflowButton("action_restart", "draft")
        )
    );

    // IK: docs/school_teaching_assignment_amendment/14-restart-approval.md
    tour.register(
        "ssi_school_academic_school_teaching_assignment_amendment_restart_approval",
        {test: true, url: "/web"},
        [].concat(
            openAmendmentList(),
            openAmendmentByTeacher("TOUR RestartApproval Teacher"),
            [
                {
                    content: "Click the Restart Approval Process button",
                    trigger:
                        ".o_statusbar_buttons button[name='action_reload_approval_template']",
                    extra_trigger: ".o_form_view",
                },
                {
                    content: "Confirm the dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                statusIs("confirm"),
                {
                    content: "Open the Approvals tab",
                    trigger: ".o_notebook .nav-link:contains(Approvals)",
                },
                {
                    content: "Approval Template is re-assigned",
                    trigger:
                        ".o_field_widget[name='approval_template_id']:contains(Standard)",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        )
    );

    // IK: docs/school_teaching_assignment_amendment/15-reload-template-policy.md
    tour.register(
        "ssi_school_academic_school_teaching_assignment_amendment_reload_template_policy",
        {test: true, url: "/web"},
        [].concat(openAmendmentList(), openAmendmentByTeacher("TOUR Reload Teacher"), [
            {
                content: "Open the Policies tab",
                trigger: ".o_notebook .nav-link:contains(Policies)",
            },
            {
                content: "Click Reload Template Policy",
                trigger: "button[name='action_reload_policy_template']",
            },
            {
                content: "Policy Template is assigned",
                trigger:
                    ".o_field_widget[name='policy_template_id']:contains(Standard)",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
        ])
    );
});
