// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school_academic.school_subject_category_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

    // Shared navigation block of every school_subject_category IK: "Open the School >
    // Configuration > Subject & Scoring > Subject Categories menu." "Subject &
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
                content: "Open the Subject Categories menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school_academic.school_subject_category_menu"]',
            },
            {
                // Gate: wait for the TARGET action to be mounted.
                content: "Subject Categories list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Subject Categories)",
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
                // The first cell of the row is the sequence handle, so
                // the Name cell is clicked.
                trigger: ".o_data_row .o_data_cell.o_list_char[title='" + name + "']",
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

    // IK: docs/school_subject_category/01-create.md
    tour.register(
        "ssi_school_academic_school_subject_category_create",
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
                    run: "text TOUR SSC Create",
                },
                {
                    content: "Fill in the Code",
                    trigger: ".o_field_widget[name='code']",
                    extra_trigger: ".o_form_view.o_form_editable",
                    run: "text /",
                },
                {
                    content: "Fill in the Sequence",
                    trigger: ".o_field_widget[name='sequence']",
                    extra_trigger: ".o_form_view.o_form_editable",
                    run: "text 95",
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
                        ".o_control_panel .breadcrumb-item.active:contains(TOUR SSC Create)",
                    extra_trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        )
    );

    // IK: docs/school_subject_category/02-edit.md
    tour.register(
        "ssi_school_academic_school_subject_category_edit",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the menu.
            openList(),
            // Flow 2 -- Find and open the record to edit.
            openRecord("TOUR SSC Edit"),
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
                    run: "text TOUR SSC Edit Changed",
                },
                {
                    content: "Change the Sequence",
                    trigger: ".o_field_widget[name='sequence']",
                    extra_trigger: ".o_form_view.o_form_editable",
                    run: "text 5",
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
                        ".o_control_panel .breadcrumb-item.active:contains(TOUR SSC Edit Changed)",
                    extra_trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        )
    );

    // IK: docs/school_subject_category/03-archive.md
    tour.register(
        "ssi_school_academic_school_subject_category_archive",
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
                        ".o_data_row:has(.o_data_cell.o_list_char[title='TOUR SSC Archive']) .o_list_record_selector input",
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
                        ".o_list_view:not(:has(.o_data_cell.o_list_char[title='TOUR SSC Archive']))",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        )
    );
});
