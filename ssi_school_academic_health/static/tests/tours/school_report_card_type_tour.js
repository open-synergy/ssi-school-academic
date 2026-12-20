/* Copyright 2026 OpenSynergy Indonesia
 * Copyright 2026 PT. Simetri Sinergi Indonesia
 * License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl). */
odoo.define("ssi_school_academic_health.school_report_card_type_tour", function (
    require
) {
    "use strict";

    var tour = require("web_tour.tour");

    // IK: docs/school_report_card_type/02-edit.md
    // (E1 delta - Additional Fields and Modified Flow)
    tour.register(
        "ssi_school_academic_health_school_report_card_type_edit",
        {
            test: true,
            url: "/web",
        },
        [
            // Base Flow 1 - Open the School > Configuration > Subject &
            // Scoring > Report Card Types menu. "Subject & Scoring" is a
            // level-3 grouping menuitem, so 14.0 renders it as a
            // non-clickable dropdown header: there is no step for it.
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
                content: "Open the Report Card Types menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school_academic.school_report_card_type_menu"]',
            },
            {
                // Gate on the TARGET action title, not on any list view.
                content: "Report Card Types list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Report Card Types)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },

            // Base Flow 2 - Find and open the record to edit.
            {
                content: "Open the record",
                trigger:
                    ".o_data_row:has(.o_data_cell.o_list_char[title='TOUR ARH Type Edit']) .o_data_cell:first",
                extra_trigger: ".o_list_view",
            },
            {
                content: "Click the Edit button",
                trigger: ".o_form_button_edit",
                extra_trigger: ".o_form_view.o_form_readonly",
            },
            {
                content: "Form is now editable",
                trigger: ".o_form_view.o_form_editable",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },

            // Delta Flow 1 - Open the Display tab.
            {
                content: "Open the Display tab",
                trigger: ".o_notebook .nav-link:contains(Display)",
                extra_trigger: ".o_form_view.o_form_editable",
            },
            // Delta Flow 2 - Tick Show Health Data.
            {
                content: "Tick Show Health Data",
                trigger: ".o_field_widget[name='show_health_data'] input",
                run: "click",
            },

            // Base Flow 5 - Click Save.
            {
                content: "Save the record",
                trigger: ".o_form_button_save",
            },

            // Delta Post-Condition - the option is ticked after saving.
            {
                content: "Show Health Data is ticked after saving",
                trigger: ".o_field_widget[name='show_health_data'] input:checked",
                extra_trigger: ".o_form_view.o_form_readonly",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
        ]
    );
});
