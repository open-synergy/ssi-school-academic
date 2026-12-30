// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_school_academic.school_subject_outcome_objective_sub_subject_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        // IK: docs/school_subject_outcome_objective/
        //     04-create-sub-subject-objective.md
        tour.register(
            "ssi_school_academic_school_subject_outcome_objective_create_sub_subject_objective",
            {test: true, url: "/web"},
            [
                // Flow 1 -- Open the Learning Objectives menu. "Subject &
                // Scoring" is a level-3 header without action, so there is
                // no step for it.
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
                    content: "Open the Learning Objectives menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_school_academic.school_subject_outcome_objective_menu"]',
                },
                {
                    content: "Learning Objectives list is displayed",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(Learning Objectives)",
                    extra_trigger: ".o_list_view",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },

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

                // Flow 3 -- Fill in the required fields.
                {
                    content: "Select the Learning Outcome",
                    trigger: ".o_field_many2one[name='outcome_id'] input",
                    run: "text TOUR SUBTP Outcome",
                },
                {
                    content: "Pick the Learning Outcome from the dropdown",
                    trigger:
                        ".ui-autocomplete .ui-menu-item a:contains(TOUR SUBTP Outcome)",
                    in_modal: false,
                },
                {
                    content: "Fill in the Code",
                    trigger: ".o_field_widget[name='code']",
                    run: "text TOUR SUBTP TP",
                },
                {
                    content: "Fill in the Description",
                    trigger: ".o_field_widget[name='description']",
                    run: "text TOUR SUBTP description",
                },

                // Flow 4 -- The Subject comes from the Learning Outcome. The
                // gate also waits for it, so the Sub Subject domain is ready.
                {
                    content: "The Subject is filled in from the Learning Outcome",
                    trigger:
                        ".o_field_widget[name='subject_id']:contains(TOUR SUBTP Subject)",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },

                // Flow 5 -- Select the Sub Subject.
                {
                    content: "Select the Sub Subject",
                    trigger: ".o_field_many2one[name='sub_subject_id'] input",
                    run: "text TOUR SUBTP Conversation",
                },
                {
                    content: "Pick the Sub Subject from the dropdown",
                    trigger:
                        ".ui-autocomplete .ui-menu-item a:contains(TOUR SUBTP Conversation)",
                    in_modal: false,
                },

                // Flow 6 -- Click Save.
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },

                // Post-Condition -- the objective holds its sub subject.
                {
                    content: "Record is saved",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(TOUR SUBTP TP)",
                    extra_trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
                {
                    content: "The Sub Subject is shown",
                    trigger:
                        ".o_field_widget[name='sub_subject_id']:contains(TOUR SUBTP Conversation)",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        );
    }
);
