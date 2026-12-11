/* Copyright 2026 OpenSynergy Indonesia
 * Copyright 2026 PT. Simetri Sinergi Indonesia
 * License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl). */
odoo.define(
    "ssi_school_academic_extracurricular.school_extracurricular_letter_grade_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        // IK: docs/school_extracurricular/02-edit.md
        // (E2a delta - Additional Fields and Modified Flow)
        tour.register(
            "ssi_school_academic_extracurricular_school_extracurricular_edit",
            {
                test: true,
                url: "/web",
            },
            [
                // Base Flow 1 - Open the School > Configuration >
                // Extracurricular > Extracurriculars menu. The grouping
                // menu has no action, so there is no step for it.
                tour.stepUtils.showAppsMenuItem(),
                {
                    content: "Open the School app",
                    trigger: '.o_app[data-menu-xmlid="ssi_school.menu_school_root"]',
                },
                {
                    content: "Open the Configuration menu",
                    trigger:
                        ".o_menu_sections " +
                        '[data-menu-xmlid="ssi_school.menu_school_configuration"]',
                },
                {
                    content: "Open the Extracurriculars menu",
                    trigger:
                        ".o_menu_sections " +
                        '[data-menu-xmlid="ssi_school_extracurricular.school_extracurricular_menu"]',
                },
                {
                    content: "Extracurriculars list is displayed",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(Extracurriculars)",
                    extra_trigger: ".o_list_view",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },

                // Base Flow 2 - Open the record and click Edit.
                {
                    content: "Open the record to edit",
                    trigger:
                        ".o_data_row:contains(TOURELG-EDIT-CLUB) .o_data_cell:first",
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
                        // Assertion only; do not trigger the default click action.
                    },
                },

                // Delta - tick Letter Grade and choose the table.
                {
                    content: "Tick Letter Grade",
                    trigger: ".o_field_boolean[name='use_letter_grade'] input",
                    extra_trigger: ".o_form_view.o_form_editable",
                },
                {
                    content: "Type the Letter Grade Table",
                    trigger: ".o_field_many2one[name='predicate_id'] input",
                    run: "text TOURELG-TABLE",
                },
                {
                    content: "Pick the Letter Grade Table",
                    trigger:
                        ".ui-autocomplete:visible .ui-menu-item a:contains(TOURELG-TABLE)",
                    in_modal: false,
                },

                // Delta - the Sub-Criteria tab appears; add one line.
                {
                    content: "Open the Sub-Criteria tab",
                    trigger: ".o_notebook .nav-link:contains(Sub-Criteria)",
                },
                {
                    content: "Click Add a line",
                    trigger:
                        ".o_field_x2many[name='criterion_ids'] .o_field_x2many_list_row_add a",
                },
                {
                    content: "Fill in the Sub-Criterion",
                    trigger: ".o_selected_row .o_field_widget[name='name']",
                    run: "text TOURELG-SPEAKING",
                },

                // Base Flow - Save.
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },
                {
                    content: "Record is saved",
                    trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
                {
                    content: "The Sub-Criteria tab shows the new line",
                    trigger:
                        ".o_field_x2many[name='criterion_ids'] .o_data_row:contains(TOURELG-SPEAKING)",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        );

        // IK: docs/school_extracurricular_offering/15-assess-participants.md
        // (E2a delta - Modified Flow). Entering the grades of the
        // sub-criteria happens on the Participant form, which the IK
        // describes after the table flow; the values are covered by the
        // unit tests, so this tour stays on the table.
        tour.register(
            "ssi_school_academic_extracurricular_school_extracurricular_offering_assess_participants",
            {
                test: true,
                url: "/web",
            },
            [
                // Base Flow 1 - Open the School > Extracurricular >
                // Extracurricular Offerings menu.
                tour.stepUtils.showAppsMenuItem(),
                {
                    content: "Open the School app",
                    trigger: '.o_app[data-menu-xmlid="ssi_school.menu_school_root"]',
                },
                {
                    content: "Open the Extracurricular menu",
                    trigger:
                        ".o_menu_sections " +
                        '[data-menu-xmlid="ssi_school_extracurricular.menu_extracurricular_root"]',
                },
                {
                    content: "Open the Extracurricular Offerings menu",
                    trigger:
                        ".o_menu_sections " +
                        '[data-menu-xmlid="ssi_school_extracurricular.menu_extracurricular_offering"]',
                },
                {
                    content: "Extracurricular Offerings list is displayed",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(Extracurricular Offerings)",
                    extra_trigger: ".o_list_view",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },

                // Base Flow 2 to 4 - Open the Offering, Edit, Participants tab.
                {
                    content: "Open the Offering to assess",
                    trigger:
                        ".o_data_row:contains(TOURELG-ASSESS-CLUB) .o_data_cell:first",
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
                        // Assertion only; do not trigger the default click action.
                    },
                },
                {
                    content: "Open the Participants tab",
                    trigger: ".o_notebook .nav-link:contains(Participants)",
                    extra_trigger: ".o_form_view.o_form_editable",
                },

                // Delta - the Letter Grade column replaces the Predicate
                // column, which is hidden with its header.
                {
                    content: "The Participants table has no Predicate column",
                    trigger:
                        ".o_field_widget[name='participant_ids'] .o_list_table:not(:has(th[data-name='predicate']))",
                    extra_trigger:
                        ".o_field_widget[name='participant_ids'] th[data-name='predicate_line_id']",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
                // A list cell has no name attribute in 14.0, so the cell is
                // anchored on its index. The visible columns of the row are
                // 0 Student Code, 1 Student, 2 Class, 3 Letter Grade; the
                // Predicate column and the invisible helper fields are not
                // rendered for this activity.
                {
                    content: "Click the Letter Grade cell of the Participant row",
                    trigger:
                        ".o_field_widget[name='participant_ids'] .o_data_row:contains(TOURELG-STUDENT) .o_data_cell:eq(3)",
                },
                {
                    content: "Type the Letter Grade",
                    trigger:
                        ".o_field_widget[name='participant_ids'] .o_selected_row .o_field_many2one[name='predicate_line_id'] input",
                    run: "text TOURELG-ALPHA",
                },
                {
                    content: "Pick the Letter Grade",
                    trigger:
                        ".ui-autocomplete:visible .ui-menu-item a:contains(TOURELG-ALPHA)",
                    in_modal: false,
                },

                // Base Flow - Save the Offering.
                {
                    content: "Save the Offering",
                    trigger: ".o_form_button_save",
                },
                {
                    content: "Record is saved",
                    trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
                {
                    content: "The Participant row shows the Letter Grade",
                    trigger:
                        ".o_field_widget[name='participant_ids'] .o_data_row:contains(TOURELG-STUDENT):contains(TOURELG-ALPHA)",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        );
    }
);
