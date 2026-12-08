// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school_academic.school_report_card_line_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

    // IK: docs/school_report_card_line/01-enter-direct-input.md
    tour.register(
        "ssi_school_academic_school_report_card_line_enter_direct_input",
        {
            test: true,
            url: "/web",
        },
        [
            // Flow 1 -- Open the Subject Report Card Entry menu
            // (School > Classroom).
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
                content: "Open the Subject Report Card Entry menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school_academic.school_report_card_line_entry_menu"]',
            },
            {
                // Gate: wait for the TARGET action to be mounted.
                content: "Subject Report Card Entry list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Subject Report Card Entry)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },

            // Flow 2 -- Click the Predicate cell and select the predicate.
            {
                content: "Click the Predicate cell of the line",
                trigger:
                    ".o_data_row:has(.o_data_cell:contains(TOUR Entry Subject)) .o_data_cell:eq(3)",
                extra_trigger: ".o_list_view",
            },
            {
                content: "Select the predicate of the student",
                trigger:
                    ".o_selected_row .o_field_many2one[name='predicate_line_id'] input",
                run: "text TOUR Entry Top",
            },
            {
                content: "Pick the predicate from the dropdown",
                trigger: ".ui-autocomplete .ui-menu-item a:contains(TOUR Entry Top)",
                in_modal: false,
            },

            // Flow 3 -- The description is filled from the template; click Save.
            {
                content: "Save the line",
                trigger: ".o_list_button_save",
            },

            // Post-Condition -- the predicate and the description are saved.
            {
                content: "Line is saved",
                trigger:
                    ".o_data_row:has(.o_data_cell:contains(TOUR Entry Subject)):has(.o_data_cell:contains(TOUR Entry Top)):has(.o_data_cell:contains(TOUR Dodo is very good.))",
                extra_trigger: ".o_list_view:not(:has(.o_selected_row))",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
        ]
    );
});
