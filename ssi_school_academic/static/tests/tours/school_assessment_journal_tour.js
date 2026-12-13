// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school_academic.school_assessment_journal_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

    // Shared navigation block, Flow step 1 of every IK in
    // docs/school_assessment_journal/: "Open the School > Classroom >
    // Assessment Journals menu." App root > Classroom section > leaf.
    function openList() {
        return [
            tour.stepUtils.showAppsMenuItem(),
            {
                content: "Open the School app",
                trigger: '.o_app[data-menu-xmlid="ssi_school.menu_school_root"]',
            },
            {
                content: "Open the Classroom menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school.menu_school_classroom"]',
            },
            {
                content: "Open the Assessment Journals menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school_academic.school_assessment_journal_menu"]',
            },
            {
                // Gate: wait for the TARGET action to be mounted.
                content: "Assessment Journals list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Assessment Journals)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
        ];
    }

    // Each scenario owns one journal with a unique topic, so the row is
    // unique in the list.
    function openRecord(searchText) {
        return [
            {
                content: "Open the record",
                trigger: ".o_data_row:contains(" + searchText + ") .o_data_cell:first",
            },
            {
                content: "Form is open",
                trigger: ".o_form_view",
                extra_trigger: ".o_form_view.o_form_readonly",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
        ];
    }

    function confirmDialog() {
        return [
            {
                content: "Confirm the dialog",
                trigger: ".modal-footer button.btn-primary",
                in_modal: true,
            },
        ];
    }

    // Click a statusbar button, confirm the dialog, wait for the status.
    function clickWorkflowButton(buttonName, status) {
        return [].concat(
            [
                {
                    content: "Click the " + buttonName + " button",
                    trigger: ".o_statusbar_buttons button[name='" + buttonName + "']",
                    extra_trigger: ".o_form_view",
                },
            ],
            confirmDialog(),
            [
                {
                    content: "Status is " + status,
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='" +
                        status +
                        "'].btn-primary",
                    extra_trigger: "body:not(:has(.modal))",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ]
        );
    }

    // IK: docs/school_assessment_journal/01-create.md
    tour.register(
        "ssi_school_academic_school_assessment_journal_create",
        {test: true, url: "/web"},
        [].concat(openList(), [
            {
                content: "Click New",
                trigger: ".o_list_button_add",
                extra_trigger: ".o_list_view",
            },
            {
                content: "Form is open in edit mode",
                trigger: ".o_form_view.o_form_editable",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
            {
                content: "Select the Homeroom",
                trigger: ".o_field_many2one[name='homeroom_id'] input",
                run: "text TOUR-SAJ-HR-001",
            },
            {
                content: "Pick the Homeroom from the dropdown",
                trigger:
                    ".ui-autocomplete .ui-menu-item:not(.o_m2o_dropdown_option) a:contains(TOUR-SAJ-HR-001)",
                in_modal: false,
            },
            {
                // The Grade Class is filled from the Homeroom, so wait for
                // it before moving on.
                content: "The Grade Class follows the Homeroom",
                trigger:
                    ".o_field_widget[name='grade_class_id']:contains(TOUR SAJ Class)",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
            {
                content: "Type the Topic",
                trigger: "input.o_field_widget[name='topic']",
                run: "text TOUR SAJ CREATE",
            },
            {
                content: "Type the Start Date",
                trigger: ".o_field_widget[name='date_start'] input",
                run: "text 12/07/2026",
            },
            {
                content: "Type the End Date",
                trigger: ".o_field_widget[name='date_end'] input",
                run: "text 12/11/2026",
            },
            {
                content: "Save the record",
                trigger: ".o_form_button_save",
            },
            {
                content: "Record is saved",
                trigger: ".o_form_view.o_form_readonly",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
            {
                content: "Status is Draft",
                trigger:
                    ".o_statusbar_status .o_arrow_button[data-value='draft'].btn-primary",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
        ])
    );

    // IK: docs/school_assessment_journal/02-load-homeroom-students.md
    tour.register(
        "ssi_school_academic_school_assessment_journal_load_homeroom_students",
        {test: true, url: "/web"},
        [].concat(
            openList(),
            openRecord("TOUR SAJ LOAD"),
            [
                {
                    content: "Click the Load Homeroom Students button",
                    trigger:
                        ".o_statusbar_buttons button[name='action_load_homeroom_students']",
                    extra_trigger: ".o_form_view",
                },
            ],
            confirmDialog(),
            [
                {
                    content: "Open the Students tab",
                    trigger: ".o_notebook .nav-link:contains(Students)",
                    extra_trigger: "body:not(:has(.modal))",
                },
                {
                    // Post-Condition: the fixture journal starts without
                    // lines, so a row can only appear once the load ran.
                    content: "A line is listed for the student",
                    trigger:
                        ".o_field_one2many[name='line_ids'] .o_data_row:contains(TOUR SAJ Student)",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ]
        )
    );

    // IK: docs/school_assessment_journal/03-confirm.md
    tour.register(
        "ssi_school_academic_school_assessment_journal_confirm",
        {test: true, url: "/web"},
        [].concat(
            openList(),
            openRecord("TOUR SAJ CONFIRM"),
            clickWorkflowButton("action_confirm", "confirm")
        )
    );

    // IK: docs/school_assessment_journal/04-approve.md
    tour.register(
        "ssi_school_academic_school_assessment_journal_approve",
        {test: true, url: "/web"},
        [].concat(
            openList(),
            openRecord("TOUR SAJ APPROVE"),
            clickWorkflowButton("action_approve_approval", "done")
        )
    );

    // IK: docs/school_assessment_journal/05-reject.md
    tour.register(
        "ssi_school_academic_school_assessment_journal_reject",
        {test: true, url: "/web"},
        [].concat(
            openList(),
            openRecord("TOUR SAJ REJECT"),
            clickWorkflowButton("action_reject_approval", "reject")
        )
    );

    // IK: docs/school_assessment_journal/06-cancel.md
    tour.register(
        "ssi_school_academic_school_assessment_journal_cancel",
        {test: true, url: "/web"},
        [].concat(
            openList(),
            openRecord("TOUR SAJ CANCEL"),
            [
                // The Cancel button is a `type="action"` button, so its
                // `name` attribute is a numeric action id in the DOM;
                // target it by label instead.
                {
                    content: "Click the Cancel button",
                    trigger: ".o_statusbar_buttons button:enabled:contains('Cancel')",
                    extra_trigger: ".o_form_view",
                },
                {
                    // 14.0: do NOT prefix the trigger with `.modal`.
                    content: "Select the Cancellation Reason",
                    trigger:
                        ".o_field_widget[name='cancel_reason_id'] .o_radio_item:contains(TOUR SAJ Cancel Reason) input",
                    in_modal: true,
                },
                {
                    content: "Confirm the wizard",
                    trigger: ".modal-footer button[name='action_confirm']",
                },
            ],
            confirmDialog(),
            [
                {
                    content: "Status is Cancelled",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='cancel'].btn-primary",
                    extra_trigger: "body:not(:has(.modal))",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ]
        )
    );

    // IK: docs/school_assessment_journal/07-restart.md
    tour.register(
        "ssi_school_academic_school_assessment_journal_restart",
        {test: true, url: "/web"},
        [].concat(
            openList(),
            openRecord("TOUR SAJ RESTART"),
            clickWorkflowButton("action_restart", "draft")
        )
    );

    // IK: docs/school_assessment_journal/08-print-weekly-report.md
    // The PDF download has no DOM signal that it finished, so the tour
    // stops at the Weekly Report entry of the Print menu instead of
    // clicking it.
    tour.register(
        "ssi_school_academic_school_assessment_journal_print_weekly_report",
        {test: true, url: "/web"},
        [].concat(openList(), openRecord("TOUR SAJ PRINT"), [
            {
                content: "Open the Print menu",
                trigger: ".o_cp_action_menus button:contains(Print)",
                extra_trigger: ".o_form_view",
            },
            {
                content: "The Weekly Report is offered",
                trigger: ".o_cp_action_menus .o_menu_item a:contains(Weekly Report)",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
        ])
    );

    // IK: docs/school_assessment_journal/09-use-objective-suggestions.md
    // The fixture journal has one line without a note, and a learning
    // objective with the keyword TOURKW. The suggestion is read from the
    // Objective Suggestions cell; the code TOURSUGTP is in no other cell
    // until the teacher selects the objective.
    tour.register(
        "ssi_school_academic_school_assessment_journal_use_objective_suggestions",
        {test: true, url: "/web"},
        [].concat(openList(), openRecord("TOUR SAJ SUGGEST"), [
            {
                content: "Click Edit",
                trigger: ".o_form_button_edit",
                extra_trigger: ".o_form_view.o_form_readonly",
            },
            {
                content: "Open the Students tab",
                trigger: ".o_notebook .nav-link:contains(Students)",
                extra_trigger: ".o_form_view.o_form_editable",
            },
            {
                content: "Click the Anecdotal Note cell of the line",
                trigger:
                    ".o_field_one2many[name='line_ids'] .o_data_row:contains(TOUR SAJ Student) .o_data_cell:eq(8)",
            },
            {
                content: "Type the note with the keyword",
                trigger: ".o_selected_row textarea.o_field_widget[name='note']",
                run: "text Budi belajar TOURKW di kelas",
            },
            {
                content: "Save the record",
                trigger: ".o_form_button_save",
            },
            {
                // Post-Condition: the code is only in the suggestion.
                content: "The suggestion names the learning objective",
                trigger:
                    ".o_field_one2many[name='line_ids'] .o_data_row .o_data_cell:contains(TOURSUGTP)",
                extra_trigger: ".o_form_view.o_form_readonly",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
            {
                content: "Click Edit to choose the learning objective",
                trigger: ".o_form_button_edit",
                extra_trigger: ".o_form_view.o_form_readonly",
            },
            {
                content: "Click the Learning Objective cell of the line",
                trigger:
                    ".o_field_one2many[name='line_ids'] .o_data_row .o_data_cell:eq(3)",
                extra_trigger: ".o_form_view.o_form_editable",
            },
            {
                content: "Type the suggested learning objective",
                trigger: ".o_selected_row .o_field_many2one[name='objective_id'] input",
                run: "text TOURSUGTP",
            },
            {
                content: "Pick the learning objective from the dropdown",
                trigger:
                    ".ui-autocomplete .ui-menu-item:not(.o_m2o_dropdown_option) a:contains(TOURSUGTP)",
                in_modal: false,
            },
            {
                content: "Save the record",
                trigger: ".o_form_button_save",
            },
            {
                content: "The learning objective is chosen",
                trigger:
                    ".o_field_one2many[name='line_ids'] .o_data_row .o_data_cell:eq(3):contains(TOURSUGTP)",
                extra_trigger: ".o_form_view.o_form_readonly",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
        ])
    );
});
