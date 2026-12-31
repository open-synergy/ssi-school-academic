// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school_academic.school_subject_outcome_objective_tour", function (
    require
) {
    "use strict";

    var tour = require("web_tour.tour");

    // Shared navigation block -- Flow 1 of every
    // school_subject_outcome_objective IK: "Open the School >
    // Configuration > Subject & Scoring > Learning Objectives menu."
    // "Subject & Scoring" is a level-3 grouping menuitem without
    // action=, so 14.0 renders it as a non-clickable dropdown header
    // and there is no step for it.
    function openObjectiveList() {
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
                content: "Open the Learning Objectives menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school_academic.school_subject_outcome_objective_menu"]',
            },
            {
                // Gate: wait for the TARGET action to be mounted.
                content: "Learning Objectives list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Learning Objectives)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
        ];
    }

    // Flow 2 of the edit and delete IK: find and open the record.
    function openObjective(code) {
        return [
            {
                content: "Open the record",
                // The first cell is the drag handle of the sequence column.
                trigger: ".o_data_row .o_data_cell:contains(" + code + ")",
            },
            {
                content: "Form is open",
                trigger: ".o_form_view",
                extra_trigger: ".o_form_view.o_form_readonly",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
        ];
    }

    // IK: docs/school_subject_outcome_objective/01-create.md
    tour.register(
        "ssi_school_academic_school_subject_outcome_objective_create",
        {test: true, url: "/web"},
        [].concat(
            // Flow 1 -- Open the Learning Objectives menu.
            openObjectiveList(),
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

                // Flow 3 -- Fill in the required fields.
                {
                    content: "Select the Learning Outcome",
                    trigger: ".o_field_many2one[name='outcome_id'] input",
                    run: "text TOUR SSOO Outcome",
                },
                {
                    content: "Pick the Learning Outcome from the dropdown",
                    trigger:
                        ".ui-autocomplete .ui-menu-item a:contains(TOUR SSOO Outcome)",
                    in_modal: false,
                },
                {
                    content: "Fill in the Code",
                    trigger: ".o_field_widget[name='code']",
                    run: "text TOUR SSOO TP NEW",
                },
                {
                    content: "Fill in the Description",
                    trigger: ".o_field_widget[name='description']",
                    run: "text TOUR SSOO new description",
                },

                // Flow 4 -- Subject, Grade and Academic Term are filled in
                // from the Learning Outcome. The gate also waits for the
                // onchange that fills them, so the Sub-Element domain is ready.
                {
                    content: "The Subject is filled in from the Learning Outcome",
                    trigger:
                        ".o_field_widget[name='subject_id']:contains(TOUR SSOO Subject)",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },

                // Flow 5 -- Select the Sub-Element.
                {
                    content: "Select the Sub-Element",
                    trigger: ".o_field_many2one[name='group_id'] input",
                    run: "text TOUR SSOO Sub Element",
                },
                {
                    content: "Pick the Sub-Element from the dropdown",
                    trigger:
                        ".ui-autocomplete .ui-menu-item a:contains(TOUR SSOO Sub Element)",
                    in_modal: false,
                },

                // Flow 6 -- Open the Indicators tab and add a line.
                {
                    content: "Open the Indicators tab",
                    trigger: ".o_notebook .nav-link:contains(Indicators)",
                },
                {
                    content: "Click Add a line",
                    trigger:
                        ".o_field_x2many[name='indicator_ids'] .o_field_x2many_list_row_add a",
                },
                {
                    content: "Fill in the Code of the indicator",
                    trigger: ".o_selected_row .o_field_widget[name='code']",
                    run: "text TOUR IKTP 1",
                },
                {
                    content: "Fill in the Description of the indicator",
                    trigger: ".o_selected_row .o_field_widget[name='description']",
                    run: "text TOUR indicator description",
                },

                // Flow 7 -- Click Save.
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },

                // Post-Condition -- the record is created with its indicator.
                {
                    content: "Record is saved",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(TOUR SSOO TP NEW)",
                    extra_trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
                {
                    content: "The indicator is listed",
                    trigger:
                        ".o_field_one2many[name='indicator_ids'] .o_data_row:contains(TOUR IKTP 1)",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        )
    );

    // IK: docs/school_subject_outcome_objective/02-edit.md
    tour.register(
        "ssi_school_academic_school_subject_outcome_objective_edit",
        {test: true, url: "/web"},
        [].concat(
            // Flow 1 -- Open the Learning Objectives menu.
            openObjectiveList(),
            // Flow 2 -- Find and open the record, then click Edit.
            openObjective("TOUR SSOO TP EDIT"),
            [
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

                // Flow 3 -- Change the Description.
                {
                    content: "Change the Description",
                    trigger: ".o_field_widget[name='description']",
                    run: "text TOUR SSOO changed description",
                },

                // Flow 4 -- Click Save.
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },

                // Post-Condition -- the record has the new description.
                {
                    content: "The description is changed",
                    trigger:
                        ".o_form_view.o_form_readonly .o_field_widget[name='description']:contains(TOUR SSOO changed description)",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        )
    );

    // IK: docs/school_subject_outcome_objective/03-delete.md
    tour.register(
        "ssi_school_academic_school_subject_outcome_objective_delete",
        {test: true, url: "/web"},
        [].concat(
            // Flow 1 -- Open the Learning Objectives menu.
            openObjectiveList(),
            // Flow 2 -- Find and open the record to delete.
            openObjective("TOUR SSOO TP DEL"),
            [
                // Flow 3 -- Click Action and choose Delete.
                {
                    content: "Open the Action menu",
                    trigger: ".o_cp_action_menus button:contains(Action)",
                    run: function () {
                        this.$anchor[0].click();
                    },
                },
                {
                    content: "Click Delete",
                    trigger: ".o_cp_action_menus .o_menu_item a",
                    run: function () {
                        var $item = $(".o_cp_action_menus .o_menu_item a").filter(
                            function () {
                                return $(this).text().trim() === "Delete";
                            }
                        );
                        $item[0].click();
                    },
                },

                // Flow 4 -- Click OK to confirm.
                {
                    content: "Confirm the deletion",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },

                // Post-Condition -- the record is no longer listed. The
                // 14.0 form may show the next record, so go back to the
                // list.
                {
                    content: "Click the list breadcrumb to return to the list",
                    trigger:
                        ".breadcrumb-item.o_back_button a:contains(Learning Objectives)",
                    extra_trigger: "body:not(:has(.modal))",
                },
                {
                    content: "The deleted objective is no longer listed",
                    trigger:
                        ".o_list_view:not(:has(.o_data_row:contains(TOUR SSOO TP DEL)))",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        )
    );
});
