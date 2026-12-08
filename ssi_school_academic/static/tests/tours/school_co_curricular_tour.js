// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school_academic.school_co_curricular_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

    // Shared navigation block of every school_co_curricular IK: "Open the School >
    // Configuration > Subject & Scoring > Co-Curriculars menu." "Subject &
    // Scoring" (ssi_school.menu_subject_configuration) is a level-3 grouping
    // menuitem with no action, so 14.0 renders it as a non-clickable dropdown
    // header without data-menu-xmlid -- there is no step for it.
    function openList() {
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
                content: "Open the Co-Curriculars menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school_academic.school_co_curricular_menu"]',
            },
            {
                // Gate: wait for the TARGET action to be mounted.
                content: "Co-Curriculars list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Co-Curriculars)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
        ];
    }

    // Open the record whose exact Name cell matches.
    function openRecord(name) {
        return [
            {
                content: "Open the record",
                trigger:
                    ".o_data_row:has(.o_data_cell.o_list_char[title='" +
                    name +
                    "']) .o_data_cell:first",
                extra_trigger: ".o_list_view",
            },
            {
                content: "Form is open",
                trigger: ".o_form_view",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
        ];
    }

    // IK: docs/school_co_curricular/01-create.md
    tour.register(
        "ssi_school_academic_school_co_curricular_create",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the menu.
            openList(),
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
                // Flow 3 -- Fill in the fields.
                {
                    content: "Fill in the Name",
                    trigger: ".o_field_widget[name='name']",
                    extra_trigger: ".o_form_view.o_form_editable",
                    run: "text TOUR SCM Create",
                },
                {
                    content: "Fill in the Code",
                    trigger: ".o_field_widget[name='code']",
                    extra_trigger: ".o_form_view.o_form_editable",
                    run: "text /",
                },
                {
                    content: "Fill in the Theme",
                    trigger: ".o_field_widget[name='theme']",
                    extra_trigger: ".o_form_view.o_form_editable",
                    run: "text TOUR SCM Theme Create",
                },
                {
                    content: "Select the Grade",
                    trigger: ".o_field_many2one[name='grade_id'] input",
                    run: "text TOUR SCM Grade",
                },
                {
                    content: "Pick it from the dropdown",
                    trigger:
                        ".ui-autocomplete .ui-menu-item a:contains(TOUR SCM Grade)",
                    in_modal: false,
                },
                {
                    content: "Select the Academic Term",
                    trigger: ".o_field_many2one[name='academic_term_id'] input",
                    run: "text TOUR SCM Term",
                },
                {
                    content: "Pick it from the dropdown",
                    trigger: ".ui-autocomplete .ui-menu-item a:contains(TOUR SCM Term)",
                    in_modal: false,
                },
                {
                    // 14.0: a selection <select> carries o_field_widget itself.
                    content: "Select the Term Type",
                    trigger: "select.o_field_widget[name='term_type']",
                    run: "text Mid-Term",
                },

                // Flow 4 -- Click Save.
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },

                // Post-Condition -- a new record is created.
                {
                    content: "Record is saved",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(TOUR SCM Create)",
                    extra_trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        )
    );

    // IK: docs/school_co_curricular/02-edit.md
    tour.register(
        "ssi_school_academic_school_co_curricular_edit",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the menu.
            openList(),
            // Flow 2 -- Find and open the record to edit.
            openRecord("TOUR SCM Edit"),
            [
                {
                    content: "Click the Edit button",
                    trigger: ".o_form_button_edit",
                },
                {
                    content: "Form is now editable",
                    trigger: ".o_form_view.o_form_editable",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
                // Flow 3 -- Fill in the fields.
                {
                    content: "Change the Name",
                    trigger: ".o_field_widget[name='name']",
                    extra_trigger: ".o_form_view.o_form_editable",
                    run: "text TOUR SCM Edit Changed",
                },
                {
                    content: "Change the Theme",
                    trigger: ".o_field_widget[name='theme']",
                    extra_trigger: ".o_form_view.o_form_editable",
                    run: "text TOUR SCM Theme Changed",
                },
                {
                    // 14.0: a selection <select> carries o_field_widget itself.
                    content: "Select the Term Type",
                    trigger: "select.o_field_widget[name='term_type']",
                    run: "text Final",
                },

                // Flow 4 -- Click Save.
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },

                // Post-Condition -- the record is updated.
                {
                    content: "Record is saved",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(TOUR SCM Edit Changed)",
                    extra_trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        )
    );

    // IK: docs/school_co_curricular/03-archive.md
    tour.register(
        "ssi_school_academic_school_co_curricular_archive",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the menu.
            openList(),
            [
                // Flow 2 -- Select the record to archive.
                {
                    content: "Select the record's checkbox",
                    trigger:
                        ".o_data_row:has(.o_data_cell.o_list_char[title='TOUR SCM Archive']) .o_list_record_selector input",
                    run: "click",
                },

                // Flow 3 -- Click Action > Archive.
                {
                    content: "Open the Action menu",
                    trigger: ".o_cp_action_menus button:contains(Action)",
                },
                {
                    content: "Click Archive",
                    trigger: ".o_cp_action_menus .o_menu_item a",
                    run: function () {
                        var $archive = $(".o_cp_action_menus .o_menu_item a").filter(
                            function () {
                                return $(this).text().trim() === "Archive";
                            }
                        );
                        $archive[0].click();
                    },
                },

                // Flow 4 -- Click OK to confirm.
                {
                    content: "Confirm archive",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },

                // Post-Condition -- the record no longer appears in the
                // default list view.
                {
                    content: "Record no longer in the default list",
                    trigger:
                        ".o_list_view:not(:has(.o_data_cell.o_list_char[title='TOUR SCM Archive']))",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        )
    );

    // IK: docs/school_co_curricular/04-set-predicate-table.md
    tour.register(
        "ssi_school_academic_school_co_curricular_set_predicate_table",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the menu.
            openList(),
            // Flow 2 -- Find and open the record to change.
            openRecord("TOUR SCM Table"),
            [
                {
                    content: "Click the Edit button",
                    trigger: ".o_form_button_edit",
                },
                {
                    content: "Form is now editable",
                    trigger: ".o_form_view.o_form_editable",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
                // Flow 3 -- Select the Predicate Table.
                {
                    content: "Select the Predicate Table",
                    trigger: ".o_field_many2one[name='predicate_id'] input",
                    extra_trigger: ".o_form_view.o_form_editable",
                    run: "text TOUR SCM Predicate",
                },
                {
                    content: "Pick it from the dropdown",
                    trigger:
                        ".ui-autocomplete .ui-menu-item a:contains(TOUR SCM Predicate)",
                    in_modal: false,
                },

                // Flow 4 -- Click Save.
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },

                // Post-Condition -- the record keeps the table.
                {
                    content: "The Predicate Table is shown",
                    trigger:
                        ".o_form_view.o_form_readonly .o_field_widget[name='predicate_id']:contains(TOUR SCM Predicate)",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        )
    );
});
