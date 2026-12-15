// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school_academic.school_score_sheet_student_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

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

    // Shared navigation block, Flow step 1 of the IK in
    // docs/school_score_sheet/: "Open the School > Classroom > Score
    // Sheets menu."
    function openSheetsList() {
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
                content: "Open the Score Sheets menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school_academic.school_score_sheet_menu"]',
            },
            {
                content: "Score Sheets list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(School Score Sheets)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
        ];
    }

    // Flow steps 2 and 3 -- open the record, click Edit, open the Students tab.
    function openStudents(searchText) {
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
            {
                content: "Click the Edit button",
                trigger: ".o_form_button_edit",
            },
            {
                content: "Form is now editable",
                trigger: ".o_form_view.o_form_editable",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
            {
                content: "Open the Students tab",
                trigger: ".o_notebook .nav-link:contains(Students)",
            },
            {
                content: "Click the row of the student",
                trigger:
                    ".o_field_one2many[name='student_line_ids'] .o_data_row:contains(TOUR SSD Student) .o_data_cell:first",
            },
        ];
    }

    // Closing steps -- click Save and check that the sheet stays Draft.
    function saveSheet() {
        return [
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
                content: "Status is Draft",
                trigger:
                    ".o_statusbar_status .o_arrow_button[data-value='draft'].btn-primary",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
        ];
    }

    // IK: docs/school_score_sheet/12-enter-direct-input.md
    tour.register(
        "ssi_school_academic_school_score_sheet_enter_direct_input",
        {test: true, url: "/web"},
        [].concat(
            // Flow 1 -- Open the Score Sheets menu.
            openSheetsList(),
            // Flow 2 to 5 -- Open the record, edit, Students tab, student row.
            openStudents("TOUR SSD Subject DIRECT"),
            [
                // Flow 6 -- Fill in the row.
                {
                    content: "Select the Predicate",
                    trigger: ".o_field_many2one[name='predicate_line_id'] input",
                    run: "text TOUR SSD Top",
                },
                {
                    content: "Pick the Predicate from the dropdown",
                    trigger: ".ui-autocomplete .ui-menu-item a:contains(TOUR SSD Top)",
                    in_modal: false,
                },
                {
                    content: "Fill in the Description",
                    trigger: ".o_field_widget[name='description']",
                    run: "text Written by the teacher.",
                },
                // Flow 7 -- Click Save.
                clickDialogSaveStep("Click Save of the student row"),
                {
                    content: "The dialog is closed",
                    trigger: "body:not(:has(.modal))",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
                {
                    content: "The student row shows the Predicate",
                    trigger:
                        ".o_field_one2many[name='student_line_ids'] .o_data_row:contains(TOUR SSD Top)",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ],
            // Flow 9 -- Click Save.
            saveSheet()
        )
    );

    // IK: docs/school_score_sheet/13-fill-activity-photos.md
    tour.register(
        "ssi_school_academic_school_score_sheet_fill_activity_photos",
        {test: true, url: "/web"},
        [].concat(
            // Flow 1 -- Open the Score Sheets menu.
            openSheetsList(),
            // Flow 2 to 5 -- Open the record, edit, Students tab, student row.
            openStudents("TOUR SSD Subject PHOTO"),
            [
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
                    run: "text TOUR SSD Photo",
                },
                {
                    content: "Fill in the Caption of the photo",
                    trigger: ".o_form_view .o_field_widget[name='description']",
                    run: "text TOUR SSD Photo Caption",
                },
                // Flow 7 -- Click Save & Close.
                {
                    content: "Click Save & Close of the photo",
                    trigger: ".modal-footer .btn-primary:contains(Save & Close)",
                },
                {
                    content: "The photo is a line of the student row dialog",
                    trigger:
                        ".o_field_one2many[name='photo_attachment_ids'] .o_data_row:contains(TOUR SSD Photo)",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
                // Flow 8 -- Click Save of the student row dialog.
                clickDialogSaveStep("Click Save of the student row"),
                {
                    content: "The dialog is closed",
                    trigger: "body:not(:has(.modal))",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ],
            // Flow 9 -- Click Save.
            saveSheet(),
            [
                // Post-Condition -- the photo is kept on the student row.
                {
                    content: "The student row counts the photo",
                    trigger:
                        ".o_field_one2many[name='student_line_ids'] .o_data_row:contains(TOUR SSD Student) .o_list_number:contains(1)",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ]
        )
    );
    // IK: docs/school_score_sheet/14-fill-from-assessment-journal.md
    tour.register(
        "ssi_school_academic_school_score_sheet_fill_from_assessment_journal",
        {test: true, url: "/web"},
        [].concat(
            // Flow 1 and 2 -- Open the Score Sheets menu, open the record.
            openSheetsList(),
            [
                {
                    content: "Open the record",
                    trigger:
                        ".o_data_row:contains(TOUR SSD Subject JHEAD) .o_data_cell:first",
                },
                {
                    content: "Form is open",
                    trigger: ".o_form_view",
                    extra_trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
                // Flow 3 -- Click the Fill from Assessment Journal button.
                {
                    content: "Click the Fill from Assessment Journal button",
                    trigger:
                        ".o_statusbar_buttons button[name='action_fill_from_assessment_journal']",
                    extra_trigger: ".o_form_view",
                },
                // Flow 4 -- Click OK in the confirmation dialog.
                {
                    content: "Confirm the dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                // Flow 5 -- Open the Students tab.
                {
                    content: "Open the Students tab",
                    trigger: ".o_notebook .nav-link:contains(Students)",
                    extra_trigger: "body:not(:has(.modal))",
                },
                // Post-Condition -- the row holds the sentence with the nickname.
                {
                    content: "The student row holds the sentence with the nickname",
                    trigger:
                        ".o_field_one2many[name='student_line_ids'] .o_data_row:contains(TOURBudi is already very good in objective JHEAD)",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
                // Post-Condition -- the Predicate of the row is filled too.
                {
                    content: "The student row holds the predicate of the journal",
                    trigger:
                        ".o_field_one2many[name='student_line_ids'] .o_data_row:contains(TOURBudi is already very good in objective JHEAD):contains(TOUR SSD VG)",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ]
        )
    );

    // IK: docs/school_score_sheet/15-choose-journal-photo.md
    tour.register(
        "ssi_school_academic_school_score_sheet_choose_journal_photo",
        {test: true, url: "/web"},
        [].concat(
            // Flow 1 to 5 -- Open the menu, the record, edit, Students tab, row.
            openSheetsList(),
            openStudents("TOUR SSD Subject JPHOTO"),
            [
                // Flow 6 -- Select the photo in Journal Photos.
                {
                    content: "Type the name of the journal photo",
                    trigger:
                        ".o_field_many2manytags[name='journal_photo_attachment_ids'] input",
                    run: "text TOUR SSD Journal",
                },
                {
                    content: "Pick the journal photo from the dropdown",
                    trigger:
                        ".ui-autocomplete .ui-menu-item:not(.o_m2o_dropdown_option) a:contains(TOUR SSD Journal Photo)",
                    in_modal: false,
                },
                {
                    content: "The journal photo is a tag of the field",
                    trigger:
                        ".o_field_many2manytags[name='journal_photo_attachment_ids'] .badge:contains(TOUR SSD Journal Photo)",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
                // Flow 7 -- Click Save of the student row dialog.
                clickDialogSaveStep("Click Save of the student row"),
                {
                    content: "The dialog is closed",
                    trigger: "body:not(:has(.modal))",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ],
            // Flow 8 -- Click Save.
            saveSheet()
        )
    );

    // IK: docs/school_score_sheet/16-compose-student-narrative.md
    tour.register(
        "ssi_school_academic_school_score_sheet_compose_student_narrative",
        {test: true, url: "/web"},
        [].concat(
            // Flow 1 and 2 -- Open the Score Sheets menu, open the record.
            openSheetsList(),
            [
                {
                    content: "Open the record",
                    trigger:
                        ".o_data_row:contains(TOUR SSD Subject JROW) .o_data_cell:first",
                },
                {
                    content: "Form is open",
                    trigger: ".o_form_view",
                    extra_trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
                // Flow 3 -- Open the Students tab.
                {
                    content: "Open the Students tab",
                    trigger: ".o_notebook .nav-link:contains(Students)",
                },
                // Flow 4 -- Click the button on the row of the student.
                {
                    content: "Click Compose Narrative from Journal on the row",
                    trigger:
                        ".o_field_one2many[name='student_line_ids'] .o_data_row:contains(TOUR SSD Student) button[name='action_compose_journal_narrative']",
                },
                // Post-Condition -- the row holds the sentence with the nickname.
                {
                    content: "The student row holds the sentence with the nickname",
                    trigger:
                        ".o_field_one2many[name='student_line_ids'] .o_data_row:contains(TOURBudi is already very good in objective JROW)",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
                // Post-Condition -- the Predicate of the row is filled too.
                {
                    content: "The student row holds the predicate of the journal",
                    trigger:
                        ".o_field_one2many[name='student_line_ids'] .o_data_row:contains(TOURBudi is already very good in objective JROW):contains(TOUR SSD VG)",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ]
        )
    );
});
