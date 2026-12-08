// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_school_academic.school_subject_outcome_objective_group_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        // Shared navigation block -- Flow 1 of every
        // school_subject_outcome_objective_group IK: "Open the School >
        // Configuration > Subject & Scoring > Sub-Elements menu."
        // "Subject & Scoring" is a level-3 grouping menuitem without
        // action=, so 14.0 renders it as a non-clickable dropdown header
        // and there is no step for it.
        function openGroupList() {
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
                    content: "Open the Sub-Elements menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_school_academic.school_subject_outcome_objective_group_menu"]',
                },
                {
                    // Gate: wait for the TARGET action to be mounted.
                    content: "Sub-Elements list is displayed",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(Sub-Elements)",
                    extra_trigger: ".o_list_view",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ];
        }

        // IK: docs/school_subject_outcome_objective_group/01-create.md
        tour.register(
            "ssi_school_academic_school_subject_outcome_objective_group_create",
            {test: true, url: "/web"},
            [].concat(
                // Flow 1 -- Open the Sub-Elements menu.
                openGroupList(),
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
                        run: "text TOUR SSOG Sub Element Create",
                    },
                    {
                        content: "Fill in the Code",
                        trigger: ".o_field_widget[name='code']",
                        run: "text /",
                    },
                    {
                        content: "Select the Subject",
                        trigger: ".o_field_many2one[name='subject_id'] input",
                        run: "text TOUR SSOG Subject",
                    },
                    {
                        content: "Pick the Subject from the dropdown",
                        trigger:
                            ".ui-autocomplete .ui-menu-item a:contains(TOUR SSOG Subject)",
                        in_modal: false,
                    },

                    // Flow 4 -- Click Save.
                    {
                        content: "Save the record",
                        trigger: ".o_form_button_save",
                    },

                    // Post-Condition -- the record is created.
                    {
                        content: "Record is saved",
                        trigger:
                            ".o_control_panel .breadcrumb-item.active:contains(TOUR SSOG Sub Element Create)",
                        extra_trigger: ".o_form_view.o_form_readonly",
                        run: function () {
                            // Assertion only; do not trigger the default click action.
                        },
                    },
                ]
            )
        );

        // IK: docs/school_subject_outcome_objective_group/02-edit.md
        tour.register(
            "ssi_school_academic_school_subject_outcome_objective_group_edit",
            {test: true, url: "/web"},
            [].concat(
                // Flow 1 -- Open the Sub-Elements menu.
                openGroupList(),
                [
                    // Flow 2 -- Find and open the record, then click Edit.
                    {
                        content: "Open the record",
                        trigger:
                            ".o_data_row:contains(TOUR SSOG Sub Element Edit) .o_data_cell:first",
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
                    {
                        content: "Click Edit",
                        trigger: ".o_form_button_edit",
                    },
                    {
                        content: "Form is in edit mode",
                        trigger: ".o_form_view.o_form_editable",
                        run: function () {
                            // Assertion only; do not trigger the default click action.
                        },
                    },

                    // Flow 3 -- Change the Name.
                    {
                        content: "Change the Name",
                        trigger: ".o_field_widget[name='name']",
                        run: "text TOUR SSOG Sub Element Changed",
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
                            ".o_control_panel .breadcrumb-item.active:contains(TOUR SSOG Sub Element Changed)",
                        extra_trigger: ".o_form_view.o_form_readonly",
                        run: function () {
                            // Assertion only; do not trigger the default click action.
                        },
                    },
                ]
            )
        );
    }
);
