// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school_academic.school_co_curricular_assessment_tour", function (
    require
) {
    "use strict";

    var tour = require("web_tour.tour");

    // Shared navigation block, Flow step 1 of every IK in
    // docs/school_co_curricular_assessment/: "Open the School > Classroom >
    // Co-Curricular Assessments menu." App root > Classroom section > leaf.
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
                content: "Open the Co-Curricular Assessments menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school_academic.school_co_curricular_assessment_menu"]',
            },
            {
                // Gate: wait for the TARGET action to be mounted.
                content: "Co-Curricular Assessments list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Co-Curricular Assessments)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
        ];
    }

    // The search text is the dedicated Co-Curricular module name of the
    // scenario. Each module owns exactly one assessment, and no scenario
    // suffix is a prefix of another, so the row is unique in the list.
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

    // Save button of a dialog: "Save" for a record that exists, "Save &
    // Close" for a new one (view_dialogs.js).
    function clickDialogSaveStep(content) {
        return {
            content: content,
            trigger: ".modal-footer button.btn-primary",
            run: function () {
                var $btn = $(".modal:visible")
                    .last()
                    .find(".modal-footer button.btn-primary")
                    .filter(function () {
                        var text = $(this).text().trim();
                        return text === "Save & Close" || text === "Save";
                    });
                $btn[0].click();
            },
        };
    }

    // IK: docs/school_co_curricular_assessment/01-create.md
    tour.register(
        "ssi_school_academic_school_co_curricular_assessment_create",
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
                run: "text TOUR-SCA-HR-001",
            },
            {
                content: "Pick the Homeroom from the dropdown",
                trigger: ".ui-autocomplete .ui-menu-item a:contains(TOUR-SCA-HR-001)",
                in_modal: false,
            },
            {
                // The Grade Class is filled by the onchange of the
                // Homeroom, so wait for it before moving on.
                content: "The Grade Class follows the Homeroom",
                trigger:
                    ".o_field_widget[name='grade_class_id']:contains(TOUR SCA Class)",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
            {
                content: "Select the Term Type",
                trigger: "select.o_field_widget[name='term_type']",
                run: "text Mid-Term",
            },
            {
                content: "Select the Co-Curricular",
                trigger: ".o_field_many2one[name='co_curricular_id'] input",
                run: "text TOUR SCA Module CREATE",
            },
            {
                content: "Pick the Co-Curricular from the dropdown",
                trigger:
                    ".ui-autocomplete .ui-menu-item a:contains(TOUR SCA Module CREATE)",
                in_modal: false,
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

    // IK: docs/school_co_curricular_assessment/02-generate-lines.md
    tour.register(
        "ssi_school_academic_school_co_curricular_assessment_generate_lines",
        {test: true, url: "/web"},
        [].concat(
            openList(),
            openRecord("TOUR SCA Module GENERATE"),
            [
                {
                    content: "Click the Generate Lines button",
                    trigger:
                        ".o_statusbar_buttons button[name='action_generate_lines']",
                    extra_trigger: ".o_form_view",
                },
            ],
            confirmDialog(),
            [
                {
                    content: "Open the Dimensions tab",
                    trigger: ".o_notebook .nav-link:contains(Dimensions)",
                    extra_trigger: "body:not(:has(.modal))",
                },
                {
                    // Post-Condition: the fixture assessment starts without
                    // lines, so a row can only appear once the generation ran.
                    content: "A dimension line is listed",
                    trigger:
                        ".o_field_one2many[name='dimension_ids'] .o_data_row:contains(Faith and Piety)",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
                {
                    content: "Open the Scores tab",
                    trigger: ".o_notebook .nav-link:contains(Scores)",
                },
                {
                    content: "A score line is listed for the student",
                    trigger:
                        ".o_field_one2many[name='score_ids'] .o_data_row:contains(TOUR SCA Student)",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ]
        )
    );

    // IK: docs/school_co_curricular_assessment/03-confirm.md
    tour.register(
        "ssi_school_academic_school_co_curricular_assessment_confirm",
        {test: true, url: "/web"},
        [].concat(
            openList(),
            openRecord("TOUR SCA Module CONFIRM"),
            [
                {
                    content: "Click the Confirm button",
                    trigger: ".o_statusbar_buttons button[name='action_confirm']",
                    extra_trigger: ".o_form_view",
                },
            ],
            confirmDialog(),
            [
                {
                    content: "Status is Waiting for Approval",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='confirm'].btn-primary",
                    extra_trigger: "body:not(:has(.modal))",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ]
        )
    );

    // IK: docs/school_co_curricular_assessment/04-approve.md
    tour.register(
        "ssi_school_academic_school_co_curricular_assessment_approve",
        {test: true, url: "/web"},
        [].concat(
            openList(),
            openRecord("TOUR SCA Module APPROVE"),
            [
                {
                    content: "Click the Approve button",
                    trigger:
                        ".o_statusbar_buttons button[name='action_approve_approval']",
                    extra_trigger: ".o_form_view",
                },
            ],
            confirmDialog(),
            [
                {
                    content: "Status is Done",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='done'].btn-primary",
                    extra_trigger: "body:not(:has(.modal))",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ]
        )
    );

    // IK: docs/school_co_curricular_assessment/05-reject.md
    tour.register(
        "ssi_school_academic_school_co_curricular_assessment_reject",
        {test: true, url: "/web"},
        [].concat(
            openList(),
            openRecord("TOUR SCA Module REJECT"),
            [
                {
                    content: "Click the Reject button",
                    trigger:
                        ".o_statusbar_buttons button[name='action_reject_approval']",
                    extra_trigger: ".o_form_view",
                },
            ],
            confirmDialog(),
            [
                {
                    content: "Status is Rejected",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='reject'].btn-primary",
                    extra_trigger: "body:not(:has(.modal))",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ]
        )
    );

    // IK: docs/school_co_curricular_assessment/06-cancel.md
    tour.register(
        "ssi_school_academic_school_co_curricular_assessment_cancel",
        {test: true, url: "/web"},
        [].concat(
            openList(),
            openRecord("TOUR SCA Module CANCEL"),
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
                        ".o_field_widget[name='cancel_reason_id'] .o_radio_item:contains(TOUR SCA Cancel Reason) input",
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

    // IK: docs/school_co_curricular_assessment/07-enter-predicates.md
    tour.register(
        "ssi_school_academic_school_co_curricular_assessment_enter_predicates",
        {test: true, url: "/web"},
        [].concat(openList(), openRecord("TOUR SCA Module ENTER"), [
            {
                content: "Click Edit",
                trigger: ".o_form_button_edit",
                extra_trigger: ".o_form_view.o_form_readonly",
            },
            {
                content: "Form is in edit mode",
                trigger: ".o_form_view.o_form_editable",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
            {
                content: "Open the Scores tab",
                trigger: ".o_notebook .nav-link:contains(Scores)",
            },
            {
                // The matrix has one column per dimension, the first
                // one being the dimension with the lowest sequence.
                content: "The matrix has a column for the first dimension",
                trigger:
                    ".o_field_x2many_2d_matrix[name='score_ids'] thead th:contains(Faith and Piety)",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
            {
                // The cell is a Selection widget in edit mode; the row
                // is found by the student name inside its label.
                content: "Choose the predicate in the first dimension cell",
                trigger:
                    ".o_field_x2many_2d_matrix[name='score_ids'] .o_data_row:contains(TOUR SCA Student) td.o_data_cell:first select.o_field_widget[name='predicate']",
                run: "text Fair",
            },
            {
                content: "Save the record",
                trigger: ".o_form_button_save",
            },
            {
                // Post-Condition: the fixture lines start without a
                // predicate, so Fair can only be shown once saved.
                content: "The saved predicate is shown in the cell",
                trigger:
                    ".o_field_x2many_2d_matrix[name='score_ids'] .o_data_row:contains(TOUR SCA Student) td.o_data_cell:first .o_field_widget[name='predicate']:contains(Fair)",
                extra_trigger: ".o_form_view.o_form_readonly",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
            {
                content: "Status is still Draft",
                trigger:
                    ".o_statusbar_status .o_arrow_button[data-value='draft'].btn-primary",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
        ])
    );

    // IK: docs/school_co_curricular_assessment/08-enter-table-predicates.md
    tour.register(
        "ssi_school_academic_school_co_curricular_assessment_enter_table_predicates",
        {test: true, url: "/web"},
        [].concat(openList(), openRecord("TOUR SCA Module TBLSCORES"), [
            {
                content: "Click Edit",
                trigger: ".o_form_button_edit",
                extra_trigger: ".o_form_view.o_form_readonly",
            },
            {
                content: "Form is in edit mode",
                trigger: ".o_form_view.o_form_editable",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
            {
                // The default Scores tab is hidden for a module with a
                // table, so only the table tab is visible.
                content: "Open the Scores tab",
                trigger: ".o_notebook .nav-link:visible:contains(Scores)",
            },
            {
                content: "The matrix has a column for the first dimension",
                trigger:
                    ".o_field_x2many_2d_matrix[name='score_table_ids'] thead th:contains(Faith and Piety)",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
            {
                content: "Choose the table line in the first dimension cell",
                trigger:
                    ".o_field_x2many_2d_matrix[name='score_table_ids'] .o_data_row:contains(TOUR SCA Student) td.o_data_cell:first .o_field_many2one[name='predicate_line_id'] input",
                run: "text BSB",
            },
            {
                content: "Pick it from the dropdown",
                trigger: ".ui-autocomplete .ui-menu-item a:contains(BSB)",
                in_modal: false,
            },
            {
                content: "Save the record",
                trigger: ".o_form_button_save",
            },
            {
                // Post-Condition: the fixture lines start without a
                // table line, so BSB can only be shown once saved.
                content: "The saved table line is shown in the cell",
                trigger:
                    ".o_field_x2many_2d_matrix[name='score_table_ids'] .o_data_row:contains(TOUR SCA Student) td.o_data_cell:first .o_field_widget[name='predicate_line_id']:contains(BSB)",
                extra_trigger: ".o_form_view.o_form_readonly",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
            {
                content: "Status is still Draft",
                trigger:
                    ".o_statusbar_status .o_arrow_button[data-value='draft'].btn-primary",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
        ])
    );

    // IK: docs/school_co_curricular_assessment/09-fill-activity-photos.md
    tour.register(
        "ssi_school_academic_school_co_curricular_assessment_fill_activity_photos",
        {test: true, url: "/web"},
        [].concat(
            // Flow 1 -- Open the Co-Curricular Assessments menu.
            openList(),
            // Flow 2 -- Open the record to fill.
            openRecord("TOUR SCA Module PHOTO"),
            [
                // Flow 3 -- Click the Edit button.
                {
                    content: "Click Edit",
                    trigger: ".o_form_button_edit",
                    extra_trigger: ".o_form_view.o_form_readonly",
                },
                {
                    content: "Form is in edit mode",
                    trigger: ".o_form_view.o_form_editable",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
                // Flow 4 -- Open the Activity Photos tab.
                {
                    content: "Open the Activity Photos tab",
                    trigger: ".o_notebook .nav-link:contains(Activity Photos)",
                },
                // Flow 5 -- Click the row of the student.
                {
                    content: "Click the row of the student",
                    trigger:
                        ".o_field_one2many[name='student_ids'] .o_data_row:contains(TOUR SCA Student) .o_data_cell:first",
                },
                // Flow 6 -- Add a line and fill it in. The Photo upload is a
                // file chooser that a tour cannot drive, so the tour fills in
                // the Name and the Caption only.
                {
                    content: "Click Add a line in the student row dialog",
                    trigger:
                        ".o_field_one2many[name='photo_attachment_ids'] .o_field_x2many_list_row_add a",
                },
                {
                    content: "Fill in the Name of the photo",
                    trigger: ".o_form_view .o_field_widget[name='name']",
                    run: "text TOUR SCA Photo",
                },
                {
                    content: "Fill in the Caption of the photo",
                    trigger: ".o_form_view .o_field_widget[name='description']",
                    run: "text TOUR SCA Photo Caption",
                },
                // Flow 7 -- Click Save & Close of the new photo.
                {
                    content: "Click Save & Close of the photo",
                    trigger: ".modal-footer .btn-primary:contains(Save & Close)",
                },
                {
                    content: "The photo is a line of the student row dialog",
                    trigger:
                        ".o_field_one2many[name='photo_attachment_ids'] .o_data_row:contains(TOUR SCA Photo)",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
                // Flow 8 -- Click Save of the student row dialog, which holds
                // a record that already exists.
                clickDialogSaveStep("Click Save of the student row"),
                {
                    content: "The dialog is closed",
                    trigger: "body:not(:has(.modal))",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
                // Flow 9 -- Click the Save button.
                {
                    content: "Click the Save button",
                    trigger: ".o_form_button_save",
                },
                {
                    content: "The record is saved",
                    trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
                {
                    content: "Status is still Draft",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='draft'].btn-primary",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
                // Post-Condition -- the photo is kept on the student row.
                {
                    content: "The student row counts the photo",
                    trigger:
                        ".o_field_one2many[name='student_ids'] .o_data_row:contains(TOUR SCA Student) .o_list_number:contains(1)",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ]
        )
    );

    // IK: docs/school_co_curricular_assessment/10-assign-teachers.md
    tour.register(
        "ssi_school_academic_school_co_curricular_assessment_assign_teachers",
        {test: true, url: "/web"},
        [].concat(
            // Flow 1 -- Open the Co-Curricular Assessments menu.
            openList(),
            // Flow 2 -- Open the record to fill.
            openRecord("TOUR SCA Module TEACHERS"),
            [
                // Flow 3 -- Click the Edit button.
                {
                    content: "Click Edit",
                    trigger: ".o_form_button_edit",
                    extra_trigger: ".o_form_view.o_form_readonly",
                },
                // Flow 4 -- Open the Teachers tab.
                {
                    content: "Open the Teachers tab",
                    trigger: ".o_notebook .nav-link:contains(Teachers)",
                    extra_trigger: ".o_form_view.o_form_editable",
                },
                // Flow 5 -- Add the facilitator and the project coordinator.
                {
                    content: "Click Add a line for the facilitator",
                    trigger:
                        ".o_field_one2many[name='teacher_ids'] .o_field_x2many_list_row_add a",
                },
                {
                    content: "Select the Teacher of the facilitator",
                    trigger:
                        ".o_field_one2many[name='teacher_ids'] .o_selected_row .o_field_many2one[name='teacher_id'] input",
                    run: "text TOUR SCA Facilitator",
                },
                {
                    content: "Pick the facilitator from the dropdown",
                    trigger:
                        ".ui-autocomplete .ui-menu-item a:contains(TOUR SCA Facilitator)",
                },
                {
                    content: "Select the Role of the facilitator",
                    trigger:
                        ".o_field_one2many[name='teacher_ids'] .o_selected_row select[name='role']",
                    run: "text Facilitator",
                },
                {
                    content: "Fill in the Weekly Hours of the facilitator",
                    trigger:
                        ".o_field_one2many[name='teacher_ids'] .o_selected_row input[name='weekly_hours']",
                    run: "text 2",
                },
                {
                    content: "Click Add a line for the coordinator",
                    trigger:
                        ".o_field_one2many[name='teacher_ids'] .o_field_x2many_list_row_add a",
                },
                {
                    content: "Select the Teacher of the coordinator",
                    trigger:
                        ".o_field_one2many[name='teacher_ids'] .o_selected_row .o_field_many2one[name='teacher_id'] input",
                    extra_trigger:
                        ".o_field_one2many[name='teacher_ids'] .o_data_row:not(.o_selected_row):contains(TOUR SCA Facilitator)",
                    run: "text TOUR SCA Coordinator",
                },
                {
                    content: "Pick the coordinator from the dropdown",
                    trigger:
                        ".ui-autocomplete .ui-menu-item a:contains(TOUR SCA Coordinator)",
                },
                {
                    content: "Select the Role of the coordinator",
                    trigger:
                        ".o_field_one2many[name='teacher_ids'] .o_selected_row select[name='role']",
                    run: "text Project Coordinator",
                },
                {
                    content: "Fill in the Weekly Hours of the coordinator",
                    trigger:
                        ".o_field_one2many[name='teacher_ids'] .o_selected_row input[name='weekly_hours']",
                    run: "text 3",
                },
                // Flow 6 -- Click the Save button.
                {
                    content: "Click the Save button",
                    trigger: ".o_form_button_save",
                },
                {
                    content: "The record is saved",
                    trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
                {
                    content: "Status is still Draft",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='draft'].btn-primary",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
                // Post-Condition -- both lines are kept on the assessment.
                {
                    content: "The facilitator line is kept",
                    trigger:
                        ".o_field_one2many[name='teacher_ids'] .o_data_row:contains(TOUR SCA Facilitator)",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
                {
                    content: "The coordinator line is kept",
                    trigger:
                        ".o_field_one2many[name='teacher_ids'] .o_data_row:contains(TOUR SCA Coordinator):contains(Project Coordinator)",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ]
        )
    );
});
