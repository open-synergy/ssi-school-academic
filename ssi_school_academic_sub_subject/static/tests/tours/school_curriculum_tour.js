// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school_academic_sub_subject.school_curriculum_tour", function (
    require
) {
    "use strict";

    var tour = require("web_tour.tour");

    // IK: docs/school_curriculum/16-fill-sub-subjects.md
    tour.register(
        "ssi_school_academic_sub_subject_school_curriculum_fill_sub_subjects",
        {
            test: true,
            url: "/web",
        },
        [
            // Flow 1 -- Open the School > Configuration > Subject &
            // Scoring > Curriculums menu. The level-3 grouping menuitem is
            // a dropdown header, so there is no step for it.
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
                content: "Open the Curriculums menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school_academic.school_curriculum_menu"]',
            },
            {
                content: "Curriculums list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Curriculums)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only.
                },
            },
            // Flow 2 -- Find and open the curriculum.
            {
                content: "Open the curriculum",
                trigger:
                    ".o_data_row:contains(TOUR Sub Subject Curriculum) .o_data_cell:first",
                extra_trigger: ".o_list_view",
            },
            // Flow 3 -- On the Lines tab, click the Sub Subjects button.
            {
                content: "Click the Sub Subjects button of the line",
                trigger:
                    ".o_field_x2many[name='line_ids'] .o_data_row:contains(TOUR Sub Subject Line Subject) button[name='action_open_sub_subject']",
                extra_trigger: ".o_form_view",
            },
            // Flow 4 -- Add a line and fill it in.
            {
                content: "Click Add a line",
                trigger:
                    ".modal .o_field_x2many[name='sub_subject_ids'] .o_field_x2many_list_row_add a",
                in_modal: false,
            },
            {
                content: "Select the Sub Subject",
                trigger:
                    ".modal .o_selected_row .o_field_many2one[name='sub_subject_id'] input",
                run: "text TOUR Sub Subject Conversation",
                in_modal: false,
            },
            {
                content: "Pick the Sub Subject from the dropdown",
                trigger:
                    ".ui-autocomplete .ui-menu-item a:contains(TOUR Sub Subject Conversation)",
                in_modal: false,
            },
            {
                content: "Fill in the Weekly Hours",
                trigger: ".modal .o_selected_row .o_field_widget[name='weekly_hours']",
                run: "text 2",
                in_modal: false,
            },
            // Flow 5 -- Click Save.
            {
                content: "Save the dialog",
                trigger: ".modal .modal-footer button.btn-primary",
                in_modal: false,
            },
            // Post-Condition -- the dialog is closed, the curriculum is
            // still shown.
            {
                content: "Dialog is closed",
                trigger: ".o_form_view .o_field_x2many[name='line_ids']",
                extra_trigger: "body:not(:has(.modal))",
                run: function () {
                    // Assertion only.
                },
            },
        ]
    );
});
