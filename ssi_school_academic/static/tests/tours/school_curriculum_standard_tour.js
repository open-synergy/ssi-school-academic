// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school_academic.school_curriculum_standard_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

    // Shared navigation block -- Flow 1 of every school_curriculum_standard
    // IK: "Open the School > Configuration > Subject & Scoring > Curriculum
    // Standards menu." "Subject & Scoring" is a level-3 grouping menuitem
    // without an action, rendered as a non-clickable dropdown header in
    // 14.0, so there is no step for it.
    function openStandardList() {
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
                content: "Open the Curriculum Standards menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school_academic.school_curriculum_standard_menu"]',
            },
            {
                // Gate: wait for the TARGET action to be mounted.
                content: "Curriculum Standards list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Curriculum Standards)",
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

    // IK: docs/school_curriculum_standard/01-create.md
    tour.register(
        "ssi_school_academic_school_curriculum_standard_create",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Curriculum Standards menu.
            openStandardList(),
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

                // Flow 3 -- Fill in Name and Code.
                {
                    content: "Fill in the Name",
                    trigger: ".o_field_widget[name='name']",
                    extra_trigger: ".o_form_view.o_form_editable",
                    run: "text TOUR Standard Create",
                },
                {
                    content: "Fill in the Code",
                    trigger: ".o_field_widget[name='code']",
                    run: "text /",
                },

                // Flow 4 -- On the General tab, keep Effective Weeks and
                // fill in the Regulation.
                {
                    content: "Fill in the Regulation",
                    trigger: ".o_field_widget[name='regulation']",
                    run: "text TOUR Regulation 1",
                },

                // Flow 5 -- On the Lines tab, add a line.
                {
                    content: "Open the Lines tab",
                    trigger: ".o_notebook .nav-link:contains(Lines)",
                },
                {
                    content: "Click Add a line",
                    trigger:
                        ".o_field_x2many[name='line_ids'] .o_field_x2many_list_row_add a",
                },
                {
                    content: "Select the Subject of the line",
                    trigger:
                        ".o_selected_row .o_field_many2one[name='subject_id'] input",
                    run: "text TOUR Standard Subject Create",
                },
                {
                    content: "Pick the Subject of the line from the dropdown",
                    trigger:
                        ".ui-autocomplete:visible .ui-menu-item a:contains(TOUR Standard Subject Create)",
                    in_modal: false,
                },
                {
                    content: "Select the Grade of the line",
                    trigger: ".o_selected_row .o_field_many2one[name='grade_id'] input",
                    run: "text TOUR Standard Grade Create",
                },
                {
                    content: "Pick the Grade of the line from the dropdown",
                    trigger:
                        ".ui-autocomplete:visible .ui-menu-item a:contains(TOUR Standard Grade Create)",
                    in_modal: false,
                },
                {
                    content: "Fill in the Intracurricular Yearly Hours of the line",
                    trigger:
                        ".o_selected_row .o_field_widget[name='intracurricular_yearly_hours']",
                    run: "text 108",
                },
                {
                    content: "Fill in the Co-Curricular Yearly Hours of the line",
                    trigger:
                        ".o_selected_row .o_field_widget[name='co_curricular_yearly_hours']",
                    run: "text 36",
                },

                // Flow 6 -- On the Effective Weeks per Grade tab, add a row.
                {
                    content: "Open the Effective Weeks per Grade tab",
                    trigger:
                        ".o_notebook .nav-link:contains(Effective Weeks per Grade)",
                },
                {
                    content: "Click Add a line of the effective weeks",
                    trigger:
                        ".o_field_x2many[name='effective_week_ids'] .o_field_x2many_list_row_add a",
                },
                {
                    content: "Select the Grade of the effective weeks",
                    trigger: ".o_selected_row .o_field_many2one[name='grade_id'] input",
                    run: "text TOUR Standard Grade Create",
                },
                {
                    content: "Pick the Grade of the effective weeks from the dropdown",
                    trigger:
                        ".ui-autocomplete:visible .ui-menu-item a:contains(TOUR Standard Grade Create)",
                    in_modal: false,
                },
                {
                    content: "Fill in the Effective Weeks of the grade",
                    trigger: ".o_selected_row .o_field_widget[name='effective_weeks']",
                    run: "text 24",
                },

                // Flow 7 -- Click Save.
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },

                // Post-Condition -- a new record is created.
                {
                    content: "Record is saved",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(TOUR Standard Create)",
                    extra_trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        )
    );

    // IK: docs/school_curriculum_standard/02-edit.md
    tour.register(
        "ssi_school_academic_school_curriculum_standard_edit",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Curriculum Standards menu.
            openStandardList(),
            // Flow 2 -- Find and open the record to edit.
            openRecord("TOUR Standard Edit"),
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

                // Flow 3 -- Change the Name.
                {
                    content: "Change the Name",
                    trigger: ".o_field_widget[name='name']",
                    run: "text TOUR Standard Edit Changed",
                },

                // Flow 4 -- On the Lines tab, change the hours.
                {
                    content: "Open the Lines tab",
                    trigger: ".o_notebook .nav-link:contains(Lines)",
                },
                {
                    // Columns: subject_id (0), grade_id (1), category_id (2),
                    // intracurricular_yearly_hours (3); a 14.0 <td> has no
                    // name attribute.
                    content: "Click the Intracurricular Yearly Hours cell",
                    trigger:
                        ".o_field_x2many[name='line_ids'] .o_data_row:first .o_data_cell:eq(3)",
                },
                {
                    content: "Change the Intracurricular Yearly Hours of the line",
                    trigger:
                        ".o_selected_row .o_field_widget[name='intracurricular_yearly_hours']",
                    run: "text 72",
                },

                // Flow 5 -- Click Save.
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },

                // Post-Condition -- the record is updated.
                {
                    content: "Record is saved",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(TOUR Standard Edit Changed)",
                    extra_trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        )
    );

    // IK: docs/school_curriculum_standard/03-archive.md
    tour.register(
        "ssi_school_academic_school_curriculum_standard_archive",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Curriculum Standards menu.
            openStandardList(),
            [
                // Flow 2 -- Select the record to archive.
                {
                    content: "Select the record's checkbox",
                    trigger:
                        ".o_data_row:has(.o_data_cell.o_list_char[title='TOUR Standard Archive']) .o_list_record_selector input",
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
                        ".o_list_view:not(:has(.o_data_cell.o_list_char[title='TOUR Standard Archive']))",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        )
    );
});
